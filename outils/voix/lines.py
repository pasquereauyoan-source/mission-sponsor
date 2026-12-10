import re, json, sys
H = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
S = json.loads(re.search(r'<script[^>]*id="scenario"[^>]*>(.*?)</script>', H, re.S).group(1))
SILENCE = {'mercier':'Allô ? Vous êtes toujours là ?', 'standardiste':'Allô ? … Allô ?', 'directeur':'Alors ? J’attends toujours votre réponse.', 'coach':'Le temps est passé : sur le terrain, il faut trancher.'}
COMM = {
  'but': ['Buuut ! Quelle action !', 'Et c’est au fond des filets !', 'Magnifique ! Le stade est debout !', 'Quelle maîtrise ! C’est le but parfait !'],
  'bien': ['Belle action, ça passe tout près !', 'Bien joué, il manquait juste la finition !'],
  'poteau': ['Sur le poteau ! Il fallait mieux viser.', 'Ohhh, ça touche le poteau !'],
  'jaune': ['Carton jaune ! L’arbitre sanctionne.', 'Avertissement ! Ça ne passe pas.'],
  'rouge': ['Carton rouge ! Expulsion directe !', 'Rouge ! L’arbitre n’a pas hésité !'],
  'temps': ['Le temps est écoulé ! Personne n’a tiré !'],
  'var': ['L’arbitre consulte la VAR…', 'Vérification VAR en cours…'],
}
def norm(t): return re.sub(r'[«»"]', '', str(t)).strip()
def fnv(s):
    h = 0x811c9dc5
    b = s.encode('utf-16-le')
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i+1] << 8); h = (h * 0x01000193) & 0xffffffff
    return format(h, '08x')
def key(who, t): return fnv(who + '|' + norm(t))
out = {}
def add(t, who):
    t = norm(t)
    if t: out[key(who, t)] = (who, t)
def scene(txt, who):
    parts = re.split(r'«\s*([^»]+?)\s*»', str(txt))
    if len(parts) == 1: return add(txt, who)
    for i, p in enumerate(parts):
        p = re.sub(r'^[\s:,.]+|[\s:]+$', '', p)
        if p: add(p, who if i % 2 else 'recit')
scene(S['accueil']['texte'], S['accueil']['perso'])
levels = [i for i, e in enumerate(S['etapes']) if not i or e['lieu'] != S['etapes'][i-1]['lieu']]
for n, i in enumerate(levels, 1): add('Niveau %d : %s' % (n, S['etapes'][i]['lieu']), 'comm')
for e in S['etapes']:
    scene(e['situation'], e['perso'])
    rk = e.get('repPerso') or e['perso']
    for c in e['choix']:
        if c.get('rep'): add(c['rep'], rk)
    if SILENCE.get(rk): add(SILENCE[rk], rk)
for k, v in COMM.items():
    for t in v: add(t, 'comm')
for n in range(2, len(S['etapes']) + 1): add('Série de %d ! Ils sont intenables !' % n, 'comm')
for eq in S['equipes']: add('Coup de sifflet final ! Bravo à l’%s, le match est terminé !' % eq['nom'], 'comm')
if __name__ == '__main__':
    from collections import Counter
    print(len(out), Counter(w for w, _ in out.values()), sum(len(t) for _, t in out.values()))
    json.dump(out, open('outils/voix/lines.json', 'w'), ensure_ascii=False, indent=0)
