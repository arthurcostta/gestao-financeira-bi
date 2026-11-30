"""Monta uma folha de contato vertical com recortes de capturas. Uso: python folha.py saida x0 y0 x1 y1 escala nome1 nome2 ..."""
import sys, os
from PIL import Image, ImageDraw
sp = os.path.dirname(os.path.abspath(__file__))
saida = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); esc = float(sys.argv[6]); nomes = sys.argv[7:]
fa = [Image.open(os.path.join(sp, n + ".png")).convert("RGB").crop((x0, y0, x1, y1)) for n in nomes]
w, h = fa[0].size
folha = Image.new("RGB", (w, (h + 18) * len(fa)), "black")
d = ImageDraw.Draw(folha)
for i, f in enumerate(fa):
    d.text((6, i * (h + 18) + 2), nomes[i], fill=(255, 220, 80))
    folha.paste(f, (0, i * (h + 18) + 18))
folha = folha.resize((int(folha.width * esc), int(folha.height * esc)))
folha.save(os.path.join(sp, saida + ".png")); print(folha.size)
