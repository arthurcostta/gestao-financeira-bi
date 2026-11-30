#!/usr/bin/env python3
"""Recorta a área da página numa captura da janela do Desktop.
Uso: python recortar_pagina.py <entrada.png> <saida.png> <x0> <y0> <largura> <altura>"""
import sys
from PIL import Image

entrada, saida = sys.argv[1], sys.argv[2]
x0, y0, w, h = (int(v) for v in sys.argv[3:7])
Image.open(entrada).convert("RGB").crop((x0, y0, x0 + w, y0 + h)).save(saida, optimize=True)
