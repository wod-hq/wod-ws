# Per fixed time T: the plume mask from the reference pair at T (luma lift > 3/255 inside the plume box, half size),
# then the mean lift of every build at T over it. Usage: plume-times.py <ref dir> <dir>... (names base-t{T}-steam.png)
import sys, os, re
from PIL import Image
def luma(p):
    im = Image.open(p).convert('L'); w, h = im.width // 2, im.height // 2
    return list(im.resize((w, h), Image.BOX).get_flattened_data() if hasattr(im, 'get_flattened_data') else im.resize((w, h), Image.BOX).getdata()), w
box = (450, 200, 1000, 520)
ref, dirs = sys.argv[1], sys.argv[1:]
times = sorted(int(m.group(1)) for f in os.listdir(ref) if (m := re.match(r'base-t(\d+)-steam\.png', f)))
for t in times:
    a, w = luma(f'{ref}/base-t{t}-steam.png'); b, _ = luma(f'{ref}/base-t{t}-nosteam.png')
    mask = [y * w + x for y in range(box[1], box[3]) for x in range(box[0], box[2]) if a[y * w + x] - b[y * w + x] > 3]
    row = []
    for d in dirs:
        s, _ = luma(f'{d}/base-t{t}-steam.png'); o, _ = luma(f'{d}/base-t{t}-nosteam.png')
        row.append(sum(s[i] - o[i] for i in mask) / len(mask))
    print(f'T={t:4} mask {len(mask):6} px  ' + '  '.join(f'{os.path.basename(d)} {v:6.2f}' for d, v in zip(dirs, row)) + f'  ratio {row[-1] / row[0]:.3f}')
