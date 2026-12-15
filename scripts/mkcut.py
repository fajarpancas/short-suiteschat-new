"""Cut-outs for the problem opening: slices the real UI stills into pieces that can be thrown off screen."""
import json, os, subprocess
from PIL import Image, ImageDraw

D = os.environ.get('TUTORIAL_WORK', '/tmp/suiteschat-tutorial')
OUT = f'{D}/hf/assets/cut'
os.makedirs(OUT, exist_ok=True)
os.makedirs(f'{D}/cut', exist_ok=True)
tl = json.load(open(f'{D}/timeline.json'))
seg = {s['label']: s for s in tl['segments']}
if 'list' not in seg:
    json.dump({'rows': {}}, open(f'{OUT}/cut.json', 'w'))
    raise SystemExit(0)


def still(t, name):
    p = f'{D}/cut/{name}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', f'{D}/master.mp4', '-frames:v', '1', p], check=True)
    return Image.open(p).convert('RGB')


PAGE = (253, 253, 253)
COMP = (249, 249, 251)

# ---- conversation list ----
t_list = seg['list']['start'] + 0.6
im = still(t_list, 'still_list')
W, H = im.size
ROW0, PITCH = 497, 281
rows = {}
for k in range(0, 6):
    rows[k] = (0, ROW0 + PITCH * k, W, ROW0 + PITCH * (k + 1))
rows[6] = (0, ROW0 + PITCH * 6, W, 2380)
im.save(f'{OUT}/list_full.png')
back = im.copy()
d = ImageDraw.Draw(back)
d.rectangle((0, ROW0, W, 2380), fill=PAGE)
d.rectangle((0, 2380, W, H), fill=PAGE)
pill = im.crop((124, 2380, 1082, 2556))
pm = Image.new('L', pill.size, 0)
ImageDraw.Draw(pm).rounded_rectangle((0, 0, pill.size[0] - 1, pill.size[1] - 1), radius=88, fill=255)
back.paste(pill, (124, 2380), pm)
back.save(f'{OUT}/list_back.png')
for k, box in rows.items():
    im.crop(box).save(f'{OUT}/row{k}.png')
json.dump({'rows': rows, 'W': W, 'H': H}, open(f'{OUT}/cut.json', 'w'))
print('cut ok', t_list)
