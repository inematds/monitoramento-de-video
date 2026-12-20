#!/usr/bin/env python3
"""vigia: sua câmera avisa em vez de só gravar. Regras em YAML, sem modelo de IA.

  python3 vigia.py rodar --video cena.mp4 --regras regras.yaml --saida saida/
  python3 vigia.py rodar --video 0 --regras regras.yaml --segundos 60      # webcam
  python3 vigia.py rodar --video "rtsp://..." --regras regras.yaml         # câmera IP
  python3 vigia.py quadro --video cena.mp4 --saida quadro.jpg              # para marcar zonas
"""
import argparse
import csv
import html
import json
import os
import shlex
import subprocess
import sys
from collections import Counter
from math import hypot
from pathlib import Path

import cv2
import numpy as np
import yaml

LARGURA = 640  # tudo é analisado nesta largura; as coordenadas das regras são de 0 a 1
TIPOS = ("movimento", "linha", "permanencia", "tampada", "nivel", "cor")
CAMPOS = {"movimento": ["zona"], "linha": ["pontos"], "permanencia": ["zona", "segundos"],
          "tampada": [], "nivel": ["zona", "limite"], "cor": ["zona", "hsv_min", "hsv_max"]}


class ErroRegra(Exception):
    pass


def carregar_regras(caminho):
    cfg = yaml.safe_load(Path(caminho).read_text(encoding="utf-8")) or {}
    regras = cfg.get("regras") or []
    if not regras:
        raise ErroRegra("nenhuma regra no arquivo (chave 'regras')")
    nomes = set()
    for r in regras:
        nome, tipo = r.get("nome"), r.get("tipo")
        if not nome or nome in nomes:
            raise ErroRegra(f"regra sem nome ou com nome repetido: {nome!r}")
        nomes.add(nome)
        if tipo not in TIPOS:
            raise ErroRegra(f"{nome}: tipo {tipo!r} desconhecido; use um de {', '.join(TIPOS)}")
        falta = [c for c in CAMPOS[tipo] if c not in r]
        if falta:
            raise ErroRegra(f"{nome}: falta {', '.join(falta)}")
    cfg["regras"] = regras
    return cfg


def px(pontos, w, h):
    return np.array([[int(x * w), int(y * h)] for x, y in pontos], np.int32)


def mascara_zona(pontos, w, h):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [px(pontos, w, h)], 255)
    return m


def lado(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def cruzou(a, b, p0, p1):
    """+1 ou -1 quando o caminho p0->p1 corta o segmento a-b; 0 caso contrário."""
    l0, l1 = lado(a, b, p0), lado(a, b, p1)
    if (l0 < 0) == (l1 < 0) or (lado(p0, p1, a) < 0) == (lado(p0, p1, b) < 0):
        return 0
    return 1 if l1 >= 0 else -1


class Rastreio:
    """liga cada mancha à mancha mais próxima do quadro anterior; número anônimo."""

    def __init__(self, alcance=80, paciencia=15):
        self.alvos, self.prox, self.alcance, self.paciencia = {}, 1, alcance, paciencia

    def passo(self, centros):
        livres = list(range(len(centros)))
        pares = sorted((hypot(c[0] - a["c"][0], c[1] - a["c"][1]), i, j)
                       for i, a in self.alvos.items() for j, c in enumerate(centros))
        usados = set()
        for d, i, j in pares:
            if d <= self.alcance and i not in usados and j in livres:
                a = self.alvos[i]
                a["antes"], a["c"], a["sumido"] = a["c"], centros[j], 0
                usados.add(i)
                livres.remove(j)
        for i in list(self.alvos):
            if i not in usados:
                self.alvos[i]["sumido"] += 1
                self.alvos[i]["antes"] = self.alvos[i]["c"]
                if self.alvos[i]["sumido"] > self.paciencia:
                    del self.alvos[i]
        for j in livres:
            self.alvos[self.prox] = {"c": centros[j], "antes": centros[j], "sumido": 0}
            self.prox += 1
        return self.alvos


class Motor:
    def __init__(self, cfg, fundo):
        self.regras = cfg["regras"]
        self.limiar = int(cfg.get("limiar", 30))
        self.area_min = float(cfg.get("area_min", 0.004))
        self.intervalo = float(cfg.get("intervalo_alerta", 10))
        self.h, self.w = fundo.shape[:2]
        self.fundo = self._cinza(fundo)
        self.rastreio = Rastreio()
        self.eventos, self.contagem = [], Counter()
        self.estado = {r["nome"]: {"desde": None, "ultimo": -1e9, "alvos": {}, "ativo": False}
                       for r in self.regras}
        self.zonas = {r["nome"]: mascara_zona(r["zona"], self.w, self.h)
                      for r in self.regras if "zona" in r}

    def _cinza(self, q):
        return cv2.GaussianBlur(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (5, 5), 0)

    def _emitir(self, t, r, texto, repetir=True):
        e = self.estado[r["nome"]]
        if repetir and t - e["ultimo"] < float(r.get("intervalo_alerta", self.intervalo)):
            return None
        e["ultimo"] = t
        ev = {"tempo": round(t, 2), "regra": r["nome"], "tipo": r["tipo"], "detalhe": texto}
        self.eventos.append(ev)
        self.contagem[r["nome"]] += 1
        return ev

    def passo(self, quadro, t):
        cinza = self._cinza(quadro)
        dif = cv2.threshold(cv2.absdiff(cinza, self.fundo), self.limiar, 255, cv2.THRESH_BINARY)[1]
        dif = cv2.morphologyEx(dif, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        dif = cv2.dilate(dif, np.ones((7, 7), np.uint8), iterations=2)
        conts = cv2.findContours(dif, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        minimo = self.area_min * self.w * self.h
        caixas = [cv2.boundingRect(c) for c in conts if cv2.contourArea(c) >= minimo]
        alvos = self.rastreio.passo([(x + bw // 2, y + bh // 2) for x, y, bw, bh in caixas])
        novos = []
        for r in self.regras:
            ev = getattr(self, "_" + r["tipo"])(r, quadro, cinza, dif, alvos, t)
            novos += [ev] if isinstance(ev, dict) else (ev or [])
        return novos, caixas

    def _movimento(self, r, quadro, cinza, dif, alvos, t):
        z = self.zonas[r["nome"]]
        frac = cv2.countNonZero(cv2.bitwise_and(dif, z)) / max(1, cv2.countNonZero(z))
        if frac >= float(r.get("fracao", 0.05)):
            return self._emitir(t, r, f"movimento em {frac:.0%} da zona")

    def _linha(self, r, quadro, cinza, dif, alvos, t):
        a, b = px(r["pontos"], self.w, self.h)
        saida = []
        for i, alvo in alvos.items():
            s = cruzou(a, b, alvo["antes"], alvo["c"])
            if s and not alvo["sumido"]:
                sentido = "a favor" if s > 0 else "contra"
                if r.get("so_sentido") and sentido != r["so_sentido"]:
                    continue
                saida.append(self._emitir(t, r, f"alvo {i} cruzou ({sentido})", repetir=False))
        return saida

    def _permanencia(self, r, quadro, cinza, dif, alvos, t):
        z, e = self.zonas[r["nome"]], self.estado[r["nome"]]
        saida, vivos = [], set()
        for i, alvo in alvos.items():
            x, y = alvo["c"]
            if not z[min(y, self.h - 1), min(x, self.w - 1)]:
                continue
            vivos.add(i)
            inicio, avisado = e["alvos"].get(i, (t, False))
            if not avisado and t - inicio >= float(r["segundos"]):
                saida.append(self._emitir(t, r, f"alvo {i} está há {t - inicio:.0f} s na zona", repetir=False))
                avisado = True
            e["alvos"][i] = (inicio, avisado)
        e["alvos"] = {i: v for i, v in e["alvos"].items() if i in vivos}
        return saida

    def _sustentado(self, r, condicao, t):
        """True uma vez, quando a condição dura 'segundos' seguidos; rearma quando ela passa."""
        e = self.estado[r["nome"]]
        if not condicao:
            e["desde"], e["ativo"] = None, False
            return False
        e["desde"] = t if e["desde"] is None else e["desde"]
        if not e["ativo"] and t - e["desde"] >= float(r.get("segundos", 2)):
            e["ativo"] = True
            return True
        return False

    def _tampada(self, r, quadro, cinza, dif, alvos, t):
        escura = cinza.mean() < float(r.get("brilho_min", 25))
        lisa = cinza.std() < float(r.get("contraste_min", 8))
        mudou = cv2.countNonZero(dif) / dif.size > float(r.get("fracao_mudou", 0.7))
        if self._sustentado(r, escura or lisa or mudou, t):
            motivo = "escura" if escura else "coberta ou sem foco" if lisa else "virada do lugar"
            return self._emitir(t, r, f"câmera {motivo}", repetir=False)

    def _cheio(self, r, quadro):
        """fração da altura da zona ocupada pela cor/escuro do líquido ou material."""
        pts = px(r["zona"], self.w, self.h)
        x, y, bw, bh = cv2.boundingRect(pts)
        rec = quadro[y:y + bh, x:x + bw]
        if "hsv_min" in r:
            m = cv2.inRange(cv2.cvtColor(rec, cv2.COLOR_BGR2HSV), np.array(r["hsv_min"]), np.array(r["hsv_max"]))
        else:
            m = cv2.inRange(cv2.cvtColor(rec, cv2.COLOR_BGR2GRAY), 0, int(r.get("escuro_ate", 100)))
        linhas = np.where((m > 0).mean(axis=1) > 0.5)[0]
        return 0.0 if not len(linhas) else (m.shape[0] - linhas[0]) / m.shape[0]

    def _nivel(self, r, quadro, cinza, dif, alvos, t):
        v = self._cheio(r, quadro)
        acima = r.get("quando", "acima") == "acima"
        if self._sustentado(r, v >= float(r["limite"]) if acima else v <= float(r["limite"]), t):
            return self._emitir(t, r, f"nível em {v:.0%}", repetir=False)

    def _cor(self, r, quadro, cinza, dif, alvos, t):
        z = self.zonas[r["nome"]]
        m = cv2.inRange(cv2.cvtColor(quadro, cv2.COLOR_BGR2HSV), np.array(r["hsv_min"]), np.array(r["hsv_max"]))
        frac = cv2.countNonZero(cv2.bitwise_and(m, z)) / max(1, cv2.countNonZero(z))
        if self._sustentado(r, frac >= float(r.get("fracao", 0.05)), t):
            return self._emitir(t, r, f"cor marcada em {frac:.0%} da zona", repetir=False)

    def desenhar(self, quadro, caixas, avisos):
        for r in self.regras:
            if "zona" in r:
                cv2.polylines(quadro, [px(r["zona"], self.w, self.h)], True, (60, 190, 250), 2)
            if r["tipo"] == "linha":
                a, b = px(r["pontos"], self.w, self.h)
                cv2.line(quadro, tuple(map(int, a)), tuple(map(int, b)), (60, 80, 255), 2)
        for x, y, bw, bh in caixas:
            cv2.rectangle(quadro, (x, y), (x + bw, y + bh), (80, 220, 120), 2)
        for k, txt in enumerate(avisos[-3:]):
            cv2.putText(quadro, txt, (10, 24 + 22 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
            cv2.putText(quadro, txt, (10, 24 + 22 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        return quadro


def abrir(video):
    cap = cv2.VideoCapture(int(video) if str(video).isdigit() else video)
    if not cap.isOpened():
        raise ErroRegra(f"não abri o vídeo: {video}")
    return cap


def reduzir(q):
    h, w = q.shape[:2]
    return q if w == LARGURA else cv2.resize(q, (LARGURA, int(h * LARGURA / w) // 2 * 2))


def relatorio(saida, motor, duracao, video):
    with open(saida / "eventos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tempo", "regra", "tipo", "detalhe"])
        w.writeheader()
        w.writerows(motor.eventos)
    resumo = {"duracao_s": round(duracao, 1), "eventos": len(motor.eventos), "por_regra": dict(motor.contagem)}
    (saida / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=1), encoding="utf-8")
    e = html.escape
    linhas = "".join(f"<tr><td>{v['tempo']:.1f} s</td><td>{e(v['regra'])}</td><td>{e(v['detalhe'])}</td></tr>"
                     for v in motor.eventos) or "<tr><td colspan=3>nenhum aviso</td></tr>"
    (saida / "relatorio.html").write_text(
        "<!doctype html><meta charset=utf-8><title>vigia</title><style>body{font:16px sans-serif;max-width:760px;"
        "margin:2em auto;padding:0 1em}td,th{border-bottom:1px solid #ddd;padding:6px 10px;text-align:left}</style>"
        f"<h1>Avisos</h1><p>{e(Path(str(video)).name)} · {duracao:.1f} s · {len(motor.eventos)} aviso(s)</p>"
        f"<table><tr><th>quando</th><th>regra</th><th>o que houve</th></tr>{linhas}</table>", encoding="utf-8")


def rodar(a):
    cfg = carregar_regras(a.regras)
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    cap = abrir(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    ok, q = cap.read()
    if not ok:
        raise ErroRegra("vídeo sem quadros")
    q = reduzir(q)
    fundo = q
    if cfg.get("fundo"):
        fundo = cv2.imread(str(Path(a.regras).parent / cfg["fundo"]))
        if fundo is None:
            raise ErroRegra(f"não li o fundo {cfg['fundo']}")
        fundo = cv2.resize(fundo, (q.shape[1], q.shape[0]))
    motor = Motor(cfg, fundo)
    grava = None
    if a.marcado:
        grava = cv2.VideoWriter(str(saida / "marcado.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps,
                                (q.shape[1], q.shape[0]))
    n, avisos = 0, []
    while ok:
        t = n / fps
        if a.segundos and t >= a.segundos:
            break
        novos, caixas = motor.passo(q, t)
        for ev in (x for x in novos if x):
            avisos.append(f"{ev['tempo']:.1f}s {ev['regra']}")
            print(f"[{ev['tempo']:7.1f} s] {ev['regra']}: {ev['detalhe']}", flush=True)
            if a.ao_avisar:  # o comando é seu; os dados vão por variável de ambiente
                env = dict(os.environ, VIGIA_REGRA=ev["regra"], VIGIA_DETALHE=ev["detalhe"],
                           VIGIA_TEMPO=str(ev["tempo"]))
                subprocess.Popen(shlex.split(a.ao_avisar), env=env)
        if grava:
            grava.write(motor.desenhar(q.copy(), caixas, avisos))
        ok, q = cap.read()
        q = reduzir(q) if ok else q
        n += 1
    cap.release()
    if grava:
        grava.release()
    relatorio(saida, motor, n / fps, a.video)
    print(f"{len(motor.eventos)} aviso(s) em {n / fps:.1f} s · {saida / 'relatorio.html'}")
    return motor


def main(argv=None):
    p = argparse.ArgumentParser(description="Sua câmera avisa em vez de só gravar.")
    s = p.add_subparsers(dest="cmd", required=True)
    r = s.add_parser("rodar")
    r.add_argument("--video", required=True)
    r.add_argument("--regras", required=True)
    r.add_argument("--saida", default="saida")
    r.add_argument("--segundos", type=float, default=0)
    r.add_argument("--marcado", action="store_true", help="grava marcado.mp4 com zonas e caixas")
    r.add_argument("--ao-avisar", default="", help="comando a rodar em cada aviso")
    q = s.add_parser("quadro")
    q.add_argument("--video", required=True)
    q.add_argument("--saida", default="quadro.jpg")
    a = p.parse_args(argv)
    try:
        if a.cmd == "rodar":
            rodar(a)
        else:
            ok, fr = abrir(a.video).read()
            if not ok:
                raise ErroRegra("vídeo sem quadros")
            fr = reduzir(fr)
            h, w = fr.shape[:2]
            for i in range(1, 10):
                for p1, p2, rot, pos in (((w * i // 10, 0), (w * i // 10, h), f".{i}", (w * i // 10 + 2, 12)),
                                         ((0, h * i // 10), (w, h * i // 10), f".{i}", (2, h * i // 10 - 2))):
                    cv2.line(fr, p1, p2, (120, 120, 120), 1)
                    cv2.putText(fr, rot, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            cv2.imwrite(a.saida, fr)
            print(a.saida, "· as coordenadas das regras são as frações da grade (0 a 1)")
    except (ErroRegra, OSError, yaml.YAMLError) as e:
        sys.exit(f"erro: {e}")


if __name__ == "__main__":
    main()
