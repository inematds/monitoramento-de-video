#!/usr/bin/env python3
"""Cena de mentira para experimentar sem câmera: demo/cena.mp4 + demo/regras.yaml.

O que acontece nela (12 s): um bloco cruza a linha (1 a 3 s), outro entra na área
e fica parado (3 a 8 s), o tanque enche (4 a 10 s) e a câmera é tapada (10 a 12 s).
"""
from pathlib import Path

import cv2
import numpy as np

W, H, FPS = 640, 360, 10

REGRAS = """# coordenadas de 0 a 1 (largura, altura)
limiar: 30
regras:
  - {nome: portao, tipo: linha, pontos: [[0.3, 0.05], [0.3, 0.45]]}
  - {nome: area-restrita, tipo: movimento, zona: [[0.45, 0.5], [0.72, 0.5], [0.72, 0.98], [0.45, 0.98]]}
  - {nome: parado-na-area, tipo: permanencia, zona: [[0.45, 0.5], [0.72, 0.5], [0.72, 0.98], [0.45, 0.98]], segundos: 3}
  - {nome: tanque-cheio, tipo: nivel, zona: [[0.82, 0.2], [0.92, 0.2], [0.92, 0.8], [0.82, 0.8]], limite: 0.7,
     hsv_min: [100, 120, 80], hsv_max: [130, 255, 255], segundos: 1}
  - {nome: camera-tampada, tipo: tampada, segundos: 1}
"""


def cena(t):
    q = np.full((H, W, 3), 170, np.uint8)
    cv2.rectangle(q, (0, 180), (W, H), (140, 140, 140), -1)
    x0, x1, y0, y1 = int(.82 * W), int(.92 * W), int(.2 * H), int(.8 * H)
    nivel = 0.15 + 0.75 * min(1.0, max(0.0, (t - 4) / 6))
    cv2.rectangle(q, (x0, y1 - int((y1 - y0) * nivel)), (x1, y1), (200, 90, 20), -1)
    if 1 <= t < 3:
        x = int(60 + (t - 1) * 150)
        cv2.rectangle(q, (x, 50), (x + 40, 110), (30, 30, 30), -1)
    if 3 <= t < 8:
        y = int(min(250, 190 + (t - 3) * 60))
        cv2.rectangle(q, (340, y), (390, y + 80), (40, 60, 90), -1)
    if t >= 10:
        q[:] = 8
    return q


def gerar(pasta="demo", segundos=12):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    v = cv2.VideoWriter(str(pasta / "cena.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for i in range(segundos * FPS):
        v.write(cena(i / FPS))
    v.release()
    (pasta / "regras.yaml").write_text(REGRAS, encoding="utf-8")
    return pasta


if __name__ == "__main__":
    p = gerar()
    print(f"pronto: {p}/cena.mp4 e {p}/regras.yaml\n"
          f"rode: python3 vigia.py rodar --video {p}/cena.mp4 --regras {p}/regras.yaml --marcado")
