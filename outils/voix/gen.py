import perth
if perth.PerthImplicitWatermarker is None: perth.PerthImplicitWatermarker = perth.DummyWatermarker
import torch, numpy as np, soundfile as sf, sys, json, re, os, time
from num2words import num2words
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
part, nparts, deadline = int(sys.argv[1]), int(sys.argv[2]), time.time() + float(sys.argv[3])
torch.set_num_threads(int(sys.argv[4]))
L = json.load(open('outils/voix/lines.json'))
CAST = {'directeur': ('1770', .5), 'mercier': ('8128', .5), 'coach': ('6318', .5), 'standardiste': ('7591', .5),
        'recit': ('10087', .45), 'gps': ('10177', .4), 'comm': ('4193', .8)}
def tts(t):
    t = t.replace('…', '.').replace('’', "'")
    t = re.sub(r'(\d) (\d{3})\b', r'\1\2', t)
    t = re.sub(r'(\d+) h (\d+)', r'\1 heures \2', t); t = re.sub(r'(\d+) h\b', r'\1 heures', t)
    t = re.sub(r'\s*€', ' euros', t); t = re.sub(r'\s*%', ' pour cent', t)
    t = re.sub(r'\bM\. ', 'Monsieur ', t); t = t.replace('VIP', 'V.I.P.').replace('SMS', 'S.M.S.').replace('VAR', 'vare')
    t = re.sub(r'\d+', lambda m: num2words(int(m.group()), lang='fr'), t)
    return t
def chunks(t, n=230):
    s = re.split(r'(?<=[.!?])\s+', t); out = ['']
    for x in s:
        if out[-1] and len(out[-1]) + len(x) > n: out.append(x)
        else: out[-1] = (out[-1] + ' ' + x).strip()
    return out
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
keys = sorted(L)[part::nparts]
for k in keys:
    if os.path.exists(f'outils/voix/wav/{k}.wav'): continue
    if time.time() > deadline: print('deadline'); break
    who, txt = L[k]; sp, ex = CAST[who]; pieces = []
    for c in chunks(tts(txt)):
        best = None
        for tr in range(4):
            torch.manual_seed(1000 + tr * 7 + len(c))
            a = m.generate(c, language_id='fr', audio_prompt_path=f'outils/voix/references/{sp}.wav', exaggeration=ex, cfg_weight=.5).squeeze().numpy()
            d, exp = len(a) / m.sr, len(c) / 14
            sc = abs(np.log(d / exp)); best = (sc, a) if best is None or sc < best[0] else best
            if exp * .7 < d < exp * 1.6 + 1: break
            print('retry', k, round(d, 1), round(exp, 1), flush=True)
        a = best[1]
        a = a / (np.abs(a).max() + 1e-9) * .9; pieces += [a, np.zeros(int(m.sr * .25), np.float32)]
    sf.write(f'outils/voix/wav/{k}.wav.tmp.wav', np.concatenate(pieces), m.sr); os.replace(f'outils/voix/wav/{k}.wav.tmp.wav', f'outils/voix/wav/{k}.wav')
    print('ok', k, who, flush=True)
