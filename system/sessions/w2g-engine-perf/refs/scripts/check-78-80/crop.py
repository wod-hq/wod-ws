# Side-by-side crop of the same box from two captures: crop.py <a> <b> <x0> <y0> <x1> <y1> <out>
import sys
from PIL import Image
a, b, x0, y0, x1, y1, out = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]), sys.argv[7]
A = Image.open(a).convert('RGB').crop((x0, y0, x1, y1)); B = Image.open(b).convert('RGB').crop((x0, y0, x1, y1))
w, h = A.size
o = Image.new('RGB', (w * 2 + 8, h), (255, 0, 255)); o.paste(A, (0, 0)); o.paste(B, (w + 8, 0)); o.save(out)
