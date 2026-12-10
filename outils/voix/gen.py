import json, re, os, subprocess, sys, warnings, numpy as np, wave, io
warnings.filterwarnings('ignore')
from piper_tts import PiperVoice
from piper_tts.config import SynthesisConfig
L = json.load(open('outils/voix/lines.json'))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CAST = {  # personnage : (modèle, locuteur, vitesse)
  'directeur': ('fr_FR-mls-medium', 27, 1.05),
  'mercier': ('fr_FR-upmc-medium', 1, 1.0),
  'coach': ('fr_FR-mls-medium', 10, .92),
  'standardiste': ('fr_FR-siwis-medium', None, .95),
  'recit': ('fr_FR-upmc-medium', 0, .95),
  'gps': ('fr_FR-mls-medium', 4, 1.0),
  'comm': ('fr_FR-mls-medium', 32, .85),
}
V = {}
def voice(m):
    if m not in V: V[m] = PiperVoice.load(f'outils/voix/modeles/{m}.onnx')
    return V[m]
def tts(t):
    t = t.replace('…', '.').replace('’', "'")
    t = re.sub(r'(\d) (\d{3})\b', r'\1\2', t)
    t = re.sub(r'(\d+) h (\d+)', r'\1 heures \2', t); t = re.sub(r'(\d+) h\b', r'\1 heures', t)
    t = re.sub(r'\s*€', ' euros', t); t = re.sub(r'\s*%', ' pour cent', t)
    t = re.sub(r'\bM\. ', 'Monsieur ', t); t = t.replace('VIP', 'V.I.P.').replace('SMS', 'S.M.S.')
    return t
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
M = {}
for k, (who, t) in L.items():
    m, sid, ls = CAST[who]
    ch = list(voice(m).synthesize(tts(t), SynthesisConfig(speaker_id=sid, length_scale=ls)))
    a = np.concatenate([c.audio_float_array for c in ch]); sr = ch[0].sample_rate
    a = np.concatenate([a, np.zeros(int(sr * .12), np.float32)])
    pk = np.abs(a).max(); a = a / pk * .89 if pk > 0 else a
    pcm = (a * 32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-',
                    '-ar', '22050', '-b:a', '40k', '-ac', '1', f'{OUT}/{k}.mp3'], input=pcm, check=True)
    lv, shp = lips(a, sr)
    M[k] = [round(len(a) / sr, 2), lv, shp]
json.dump(M, open('outils/voix/lips.json', 'w'), separators=(',', ':'))
print(len(M), sum(v[0] for v in M.values()))
