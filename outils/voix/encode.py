import json, os, subprocess, sys, numpy as np, soundfile as sf
sys.argv = ['x', 'voix']
FPS = 25
def lips(a, sr):
    n = int(len(a) / sr * FPS) + 1; hop = sr // FPS; win = hop * 2
    rms, sh = [], []
    fr = np.fft.rfftfreq(win, 1 / sr)
    lo, mid = (fr > 200) & (fr < 1000), (fr >= 1000) & (fr < 4000)
    for i in range(n):
        s = a[max(0, i * hop - hop // 2): i * hop - hop // 2 + win]
        if len(s) < win: s = np.pad(s, (0, win - len(s)))
        rms.append(np.sqrt((s ** 2).mean()))
        sp = np.abs(np.fft.rfft(s * np.hanning(win))) ** 2
        r = sp[lo].sum() / (sp[mid].sum() + 1e-9); sh.append(r)
    rms = np.array(rms); ref = np.percentile(rms[rms > 1e-4], 95) if (rms > 1e-4).any() else 1
    lv = np.clip((rms / ref) ** .7 * 9, 0, 9).round().astype(int)
    lv[rms < ref * .06] = 0
    out = ''.join(str(x) for x in lv)
    sh = np.log(np.array(sh) + 1e-9); vz = sh[lv > 2] if (lv > 2).sum() > 5 else sh
    hi, lo_ = np.percentile(vz, 72), np.percentile(vz, 35)
    shp = ''.join('o' if r > hi else 'e' if r < lo_ else 'a' for r in sh)
    return out, shp
L = json.load(open('outils/voix/lines.json')); OUT = sys.argv[1]; M = {}
for k in L:
    a, sr = sf.read(f'outils/voix/wav/{k}.wav', dtype='float32')
    i = np.where(np.abs(a) > .02)[0]; a = a[max(0, i[0] - int(sr*.05)): i[-1] + int(sr*.15)] if len(i) else a
    pcm = (a * 32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', '-ar', '24000', '-b:a', '48k', '-ac', '1', f'{OUT}/{k}.mp3'], input=pcm, check=True)
    lv, shp = lips(a, sr); M[k] = [round(len(a) / sr, 2), lv, shp]
json.dump(M, open('outils/voix/lips.json', 'w'), separators=(',', ':')); print(len(M), round(sum(v[0] for v in M.values())))
