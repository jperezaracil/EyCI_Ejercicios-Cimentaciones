# Trocea una captura alta en columnas para poder verla entera de un vistazo. Uso: cols.py entrada salida ancho_columna n_columnas [y0 y1]
import sys
from PIL import Image
src, dst, wc, nc = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src).convert('RGB')
if len(sys.argv) > 6: im = im.crop((0, int(sys.argv[5]), im.width, min(int(sys.argv[6]), im.height)))
im = im.resize((wc, round(im.height * wc / im.width)), Image.LANCZOS)
h = -(-im.height // nc)
out = Image.new('RGB', (nc * wc + (nc - 1) * 12, h), '#777')
for i in range(nc): out.paste(im.crop((0, i * h, wc, min((i + 1) * h, im.height))), (i * (wc + 12), 0))
out.save(dst); print(dst, out.size)
