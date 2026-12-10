# Regénérer les voix (gratuit, sans compte)

À faire seulement si vous changez un texte du scénario : une réplique modifiée
sans nouvel enregistrement est simplement muette (jamais de voix robot).

1. Python 3.11 : `pip install chatterbox-tts num2words soundfile numpy` et installer `ffmpeg`.
2. Depuis la racine du dépôt :
   - `python outils/voix/lines.py` (liste toutes les répliques)
   - `python outils/voix/gen.py 0 1 99999 4` (crée les wav, environ 1 h 30 sur un ordinateur portable)
   - `python outils/voix/encode.py` (crée les mp3 dans voix/ et outils/voix/lips.json)
3. Remplacer le contenu du bloc `<script type="application/json" id="voixdata">`
   de index.html par le contenu de outils/voix/lips.json.

Les voix de référence (dossier references/) sont des extraits du corpus MLS (CC BY 4.0).
Si vous ajoutez des phrases au commentateur (COMM) ou au silence (SILENCE) dans
index.html, recopiez-les aussi en haut de lines.py.
