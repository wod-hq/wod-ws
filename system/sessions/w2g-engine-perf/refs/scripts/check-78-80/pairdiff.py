# Mean absolute difference (of 255) between two captures, the share of pixels over 32, and the 64 px blocks that differ most.
import sys
from PIL import Image, ImageChops, ImageStat
def stats(a, b, name):
    A = Image.open(a).convert('RGB'); B = Image.open(b).convert('RGB')
    d = ImageChops.difference(A, B).convert('L')  # luma of the per-channel difference
    mean = ImageStat.Stat(d).mean[0]
    hist = d.histogram(); total = sum(hist)
    over = sum(hist[33:]) / total * 100
    w, h = d.size; bs = 64
    small = d.resize((w // bs, h // bs), Image.BOX)
    sw, sh = small.size
    px = small.load()
    blocks = sorted(((px[x, y], x * bs, y * bs) for y in range(sh) for x in range(sw)), reverse=True)
    print(name, 'mean %.2f' % mean, '>32: %.3f%%' % over, 'top 64px blocks (mean,x,y)', blocks[:4])
args = sys.argv[1:]
for i in range(0, len(args), 3): stats(args[i], args[i+1], args[i+2])
