#!/usr/bin/env python3
"""Classifica os vídeos do canal OpenViewer pelo que cada ideia exige para rodar.

  python3 catalogo.py catalogo/canal.txt      -> CATALOGO.md

A entrada é a listagem 'id|data|duração|views|título' (yt-dlp --flat-playlist).
A classificação é pelo título: é um mapa de ideias, não um teste dos vídeos.
"""
import re
import sys
from pathlib import Path

PERFIL = "https://www.tiktok.com/@openviewer"
# a primeira família que casar vence; ordem do mais específico para o mais geral
FAMILIAS = [
    ("fora", "Não é monitoramento por vídeo",
     r"send files|remote desktop|squeal|baby cry|motor faults by sound|xiangqi|hand gesture|calibration|"
     r"build your own|one platform|turn any camera|vision analytics|video analytics ?$|ai box|recovery|"
     r"ai không thông minh"),
    ("especial", "Precisa de modelo especializado (placa, rosto, texto, corpo, fogo)",
     r"plate|alpr|anpr|\blpr|biển số|face|brand|ocr|writing|titles|barcode|number recognition|container code|"
     r"nameplate|water ?meter|stroke|drows|fall|lying|fire|wildfire|smok|crack|drown|depth|3d|thermal|ripeness"),
    ("kit", "Dá para começar com este kit (sem modelo de IA)",
     r"intrusion|climbing|person who stays|water level|color|riverbank|smart alerts|telegram alert|littering|"
     r"parking gate|synopsis|heatmap"),
    ("detector", "Precisa de um detector de objetos (reconhecer o que é cada coisa)",
     r"detect|count|track|classif|monitor|analytics|parking|vehicle|ppe|store|checkout|fish|pig|cow|bird|"
     r"apple|tomato|plant|brick|drone|uav|aircraft|vessel|bus|people|peopel|pallet|theft|traffic|red-light|"
     r"railway|object|rope"),
]
SEM = ("sem", "Título não diz o caso de uso", "")


def limpar(titulo):
    return re.sub(r"\s*#\S+", "", titulo).replace("|", "/").strip(" .")


def classificar(titulo):
    t = limpar(titulo).lower()
    for chave, _, padrao in FAMILIAS:
        if t and re.search(padrao, t):
            return chave
    return "sem"


def ler(caminho):
    itens = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        p = linha.split("|", 4)
        if len(p) == 5 and p[0].isdigit():
            itens.append({"id": p[0], "data": p[1], "titulo": limpar(p[4])})
    return itens


def montar(itens):
    grupos = {}
    for i in itens:
        grupos.setdefault(classificar(i["titulo"]), []).append(i)
    ordem = ["kit", "detector", "especial", "fora", "sem"]
    nomes = {k: n for k, n, _ in FAMILIAS + [SEM]}
    md = ["# Catálogo do canal OpenViewer", "",
          f"{len(itens)} vídeos listados em [{PERFIL}]({PERFIL}), separados pelo que cada ideia pede.",
          "A separação é automática, pelo título: use como mapa, confira no vídeo antes de planejar.", "",
          "| o que a ideia pede | vídeos |", "|---|---|"]
    md += [f"| {nomes[k]} | {len(grupos.get(k, []))} |" for k in ordem]
    for k in ordem:
        if not grupos.get(k):
            continue
        md += ["", f"## {nomes[k]}", "", "| data | ideia | vídeo |", "|---|---|---|"]
        for i in grupos[k]:
            d = i["data"]
            data = f"{d[6:8]}/{d[4:6]}/{d[:4]}" if len(d) == 8 and d.isdigit() else d
            md.append(f"| {data} | {i['titulo'] or '(sem título)'} | [ver]({PERFIL}/video/{i['id']}) |")
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    itens = ler(sys.argv[1] if len(sys.argv) > 1 else "catalogo/canal.txt")
    if not itens:
        sys.exit("erro: nenhuma linha válida na listagem")
    Path("CATALOGO.md").write_text(montar(itens), encoding="utf-8")
    print(f"CATALOGO.md com {len(itens)} vídeos")
