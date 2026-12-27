# python -I tools/sounds/cut.py [group ...]  Cuts everything on the list and packs it for the game.
import sys, os, json, subprocess, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from multiprocessing import Pool; from concurrent.futures import ThreadPoolExecutor
import desk, cuts
from scipy.io import wavfile
ROOT = os.path.join(desk.HERE, '..', '..'); OUT = os.path.join(ROOT, 'public', 'sound'); FF = os.path.join(ROOT, 'node_modules', 'ffmpeg-static', 'ffmpeg.exe'); W = os.path.join(ROOT, 'work', 'snd', 'cut')
def run(g):
    desk.USED.clear(); cuts.GROUPS[g](); man = {}; jobs = []
    for f in glob.glob(os.path.join(W, g, '*.wav')): os.remove(f)
    os.makedirs(os.path.join(W, g), exist_ok=True); old = os.path.join(W, g + '.json')
    for f in (json.load(open(old))['man'] if os.path.exists(old) else {}).values():
        for q in f['f']:
            q = os.path.join(OUT, q + '.ogg'); os.path.exists(q) and os.remove(q)
    for name, (P, spl, o) in cuts.C.items():
        fs = []; du = []
        for k, x in enumerate(P):
            if not (o.get('ir') or o.get('keep')): x = desk.level(desk.fade(x, .001, .01) if not o.get('loop') else x, -20 if o.get('loop') else -17)
            f = f'{name}.{k}'; p = os.path.join(W, g, f + '.wav'); pk = np.abs(x).max(); x = x * (.5 / pk) if o.get('ir') else x; wavfile.write(p, desk.SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); fs.append(f); du.append(round(len(x) / desk.SR, 3)); jobs.append((p, os.path.join(OUT, f + '.ogg'), '128k' if o.get('ir') else '72k' if o.get('loop') else '88k'))
        man[name] = dict(f=fs, spl=spl, d=du, **({'loop': 1} if o.get('loop') else {}), **({'ir': 1} if o.get('ir') else {}))
    enc = lambda j: subprocess.run([FF, '-v', 'error', '-y', '-i', j[0], '-c:a', 'libopus', '-b:a', j[2], '-vbr', 'on', '-frame_duration', '20', j[1]], check=True)
    with ThreadPoolExecutor(3) as t: list(t.map(enc, jobs))
    json.dump(dict(man=man, used=sorted(desk.USED)), open(old, 'w')); return g, len(jobs)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); G = sys.argv[1:] or list(cuts.GROUPS)
    with Pool(min(4, len(G))) as p:
        for r in p.imap_unordered(run, G): print(*r, flush=True)
    man = {}; used = set()
    for g in cuts.GROUPS:
        p = os.path.join(W, g + '.json')
        if os.path.exists(p): d = json.load(open(p)); man.update(d['man']); used |= set(d['used'])
    json.dump(man, open(os.path.join(OUT, 'list.json'), 'w'), separators=(',', ':'))
    T = json.load(open(os.path.join(ROOT, 'work', 'snd', 'meta', 'all.json'), encoding='utf8')); L = {'CC0': [], 'BY': []}
    for i in sorted(used, key=int): t = T[i]; L[t['lic']].append(f"| [{t['title'].replace('|', '/')}](https://freesound.org/s/{i}/) | {t['by']} | [{'CC0' if t['lic'] == 'CC0' else 'CC BY'}]({t['url']}) |")
    open(os.path.join(ROOT, 'CREDITS.md'), 'w', encoding='utf8').write('# Sound credits\n\nEvery sound in the game is a real recording made by someone on [Freesound](https://freesound.org), most of them by way of the [FSD50K](https://doi.org/10.5281/zenodo.4060432) collection (Fonseca, Favory, Pons, Font, Serra; CC BY 4.0). All of them have been cut, cleaned, slowed, layered or otherwise changed.\n\n' + '\n\n'.join(f"## {h}\n\n| Recording | By | Licence |\n|---|---|---|\n" + '\n'.join(L[k]) for k, h in (('BY', 'Credit required'), ('CC0', 'Public domain, credited with thanks'))) + '\n')
    n = [f for v in man.values() for f in v['f']]; print(len(man), 'kinds,', len(n), 'files,', len(used), 'recordings,', round(sum(os.path.getsize(os.path.join(OUT, f + '.ogg')) for f in n) / 1e6, 2), 'MB')
