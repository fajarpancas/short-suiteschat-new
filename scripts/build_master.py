import shutil
import json, subprocess, os

D = os.environ.get('TUTORIAL_WORK', '/tmp/suiteschat-tutorial')  # work dir (see scripts/init_workdir.sh)
os.makedirs(f'{D}/clips', exist_ok=True)
# segments.json: [label, src, t0, t1, speed, fixed_pre_hold]; src null = freeze / lavfi card.
# source times are seconds inside each *_cfr.mp4 recording (30 fps, constant frame rate)
SEGS = [tuple(x) for x in json.load(open(f'{D}/segments.json'))]

# ---- voice-over fitting ----
NARR = json.load(open(f'{D}/narration.json'))['lines']
vo_dur = {}
for ln in NARR:
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f"{D}/vo/{ln['id']}.mp3"],
                       capture_output=True, text=True)
    vo_dur[ln['id']] = float(r.stdout.strip())
labels = [s[0] for s in SEGS]
base = [(s[3] - s[2]) / s[4] for s in SEGS]
starts0 = [sum(base[:k]) for k in range(len(SEGS))] + [sum(base)]
extras = [0.0] * len(SEGS)
pre = [float(s[5]) for s in SEGS]


def real_start(k):
    return starts0[k] + sum(extras[:k]) + sum(pre[:k])


vo_lines = [ln for ln in NARR if ln['at'] in labels]
for n, ln in enumerate(vo_lines):
    a = labels.index(ln['at'])
    b = labels.index(vo_lines[n + 1]['at']) if n + 1 < len(vo_lines) else len(SEGS)
    lead, gap = ln.get('lead', 0.15), ln.get('gap', 0.2)
    d = vo_dur[ln['id']]
    if ln.get('mode') == 'pre':
        pre[a] = max(pre[a], lead + d + gap)
    else:
        avail = real_start(b) - (real_start(a) + lead)
        need = d + gap
        if need > avail:
            extras[b - 1] += need - avail

parts, timeline, t = [], [], 0.0
for i, (label, src, t0, t1, sp, _p) in enumerate(SEGS):
    ex, pr = extras[i], pre[i]
    out = f'{D}/clips/s{i:02d}.mp4'
    if src is None and i == 0:
        dur = (t1 - t0) + pr + ex
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x05060A:s=1206x2622:r=30', '-t', f'{dur:.3f}',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], check=True)
    elif src is None:
        prev = f'{D}/clips/s{i-1:02d}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', prev, '-frames:v', '1', f'{D}/clips/freeze.png'], check=True)
        dur = (t1 - t0) + pr + ex
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'{D}/clips/freeze.png', '-t', f'{dur:.3f}',
                        '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', out], check=True)
    else:
        vf = (f'fps=30,setpts=(PTS-STARTPTS)/{sp},fps=30,'
              f'tpad=start_mode=clone:start_duration={pr:.3f}:stop_mode=clone:stop_duration=6,format=yuv420p')
        dur = (t1 - t0) / sp + pr + ex
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-t', f'{t1 - t0:.3f}', '-i', f'{D}/{src}', '-an', '-vf', vf, '-t', f'{dur:.3f}',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', out], check=True)
    timeline.append({'label': label, 'start': round(t, 3), 'dur': round(dur, 3), 'speed': sp, 'src': src, 't0': t0, 't1': t1,
                     'pre': round(pr, 3)})
    parts.append(out)
    t += dur

with open(f'{D}/clips/list.txt', 'w') as f:
    for p in parts:
        f.write(f"file '{p}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{D}/clips/list.txt',
                '-c:v', 'libx264', '-crf', '23', '-preset', 'veryfast', '-g', '10', '-keyint_min', '10', '-sc_threshold', '0', '-bf', '0', '-r', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{D}/master.mp4'], check=True)
# Optional patches.json: freeze a UI region from a still taken just before the app changes it by itself
# (e.g. the recording flips a sender label after sending). Each: {"after":"<segment label>","offset":<s>,"crop":[w,h,x,y]}
_patches = json.load(open(f'{D}/patches.json')) if os.path.exists(f'{D}/patches.json') else []
for _n, _p in enumerate(_patches):
    _seg = [x for x in timeline if x['label'] == _p['after']][0]['start']
    _flip = round(_seg + _p['offset'], 3)
    if _flip + 0.2 >= t:      # the change happens after the cut: nothing to patch
        continue
    _w, _h, _x, _y = _p['crop']
    _raw = f'{D}/master_raw.mp4'
    shutil.move(f'{D}/master.mp4', _raw)
    _patch = f'{D}/clips/patch{_n}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{_flip - 0.1:.3f}', '-i', _raw, '-frames:v', '1',
                    '-vf', f'crop={_w}:{_h}:{_x}:{_y}', _patch], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', _raw, '-i', _patch, '-filter_complex',
                    f"[0:v][1:v]overlay={_x}:{_y}:enable='gte(t,{_flip - 0.07:.3f})'[o]", '-map', '[o]',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-g', '10', '-keyint_min', '10', '-sc_threshold', '0',
                    '-bf', '0', '-r', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{D}/master.mp4'], check=True)

tstart = {s['label']: s['start'] for s in timeline}
vo_out = []
for ln in NARR:
    lead = ln.get('lead', 0.15)
    s = tstart[ln['at']] + lead if ln['at'] in tstart else round(t - 0.2 + 0.5, 3)
    vo_out.append({'id': ln['id'], 'at': ln['at'], 'start': round(s, 3), 'dur': round(vo_dur[ln['id']], 3)})
json.dump({'total': round(t, 3), 'segments': timeline, 'vo': vo_out}, open(f'{D}/timeline.json', 'w'), indent=1)
print(round(t, 2))
for s in timeline:
    print(s['label'], s['start'], s['dur'], 'pre', s['pre'])

os.makedirs(f'{D}/hf/assets', exist_ok=True)
os.makedirs(f'{D}/clips', exist_ok=True)
shutil.copy(f'{D}/master.mp4', f'{D}/hf/assets/master.mp4')
