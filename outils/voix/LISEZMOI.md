# Regénérer les voix (gratuit, sans compte)

À faire seulement si vous changez un texte du scénario : une réplique modifiée
sans nouvel enregistrement est simplement muette (jamais de voix robot).

1. `pip install piper-tts numpy` et installer `ffmpeg`.
2. Télécharger dans `outils/voix/modeles/` les voix fr_FR-mls-medium, fr_FR-upmc-medium
   et fr_FR-siwis-medium (fichiers .onnx et .onnx.json) depuis
   https://huggingface.co/rhasspy/piper-voices (dossier fr/fr_FR).
3. Depuis la racine du dépôt :
   - `python outils/voix/lines.py` (liste toutes les répliques)
   - `python outils/voix/gen.py voix` (crée les mp3 et outils/voix/lips.json)
4. Remplacer le contenu du bloc `<script type="application/json" id="voixdata">`
   de index.html par le contenu de outils/voix/lips.json.

Si vous ajoutez des phrases au commentateur (COMM) ou au silence (SILENCE) dans
index.html, recopiez-les aussi en haut de lines.py.
