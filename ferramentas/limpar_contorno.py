#!/usr/bin/env python3
"""Remove o contorno de seleção e os ícones de edição que o Desktop desenha no visual sob o mouse.
Só mexe FORA do visual (fora de uma margem de 3 px para dentro da borda): lá copia a captura em repouso nos pontos que mudaram.
O conteúdo do visual (inclusive o pop-up) não é alterado.
Uso: python limpar_contorno.py <com_mouse.png> <repouso.png> <x> <y> <largura> <altura> <saida.png> [escala]
x, y, largura e altura são do visual no canvas 1920x1080 (escala padrão 0.565, a da captura recortada)."""
import sys
import numpy as np
from PIL import Image

hover, repouso = sys.argv[1], sys.argv[2]
x, y, w, h = (float(v) for v in sys.argv[3:7])
saida = sys.argv[7]
e = float(sys.argv[8]) if len(sys.argv) > 8 else 0.565

H = np.array(Image.open(hover).convert("RGB")).astype(int)
R = np.array(Image.open(repouso).convert("RGB")).astype(int)
assert H.shape == R.shape, (H.shape, R.shape)
altura, largura = H.shape[:2]

x0, y0 = int(round(x * e)) + 3, int(round(y * e)) + 3                       # interior: borda do visual + 3 px
x1, y1 = int(round((x + w) * e)) - 3, int(round((y + h) * e)) - 3
dentro = np.zeros((altura, largura), bool)
dentro[max(y0, 0):min(y1, altura), max(x0, 0):min(x1, largura)] = True
mudou = (np.abs(H - R).max(axis=2) > 6)
alvo = mudou & ~dentro
H[alvo] = R[alvo]
Image.fromarray(H.astype("uint8")).save(saida, optimize=True)
print(f"pixels restaurados fora do visual: {int(alvo.sum())}")
