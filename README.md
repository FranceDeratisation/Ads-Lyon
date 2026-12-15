# Vidéos motion design SANIPURE — kit de production

Branche réservée aux vidéos motion design des réseaux sociaux SANIPURE (Facebook + Instagram, format Reel).
Décision de Matthieu, 15/12/2026 : **3 vidéos par semaine** (mardi, samedi, dimanche), publiées sur Facebook, Instagram et YouTube, en plus des retours terrain des lundis, mercredis et vendredis.
La vidéo 001 (`videos/001-punaises-spray/`) est la **référence validée du style** : chaque nouvelle vidéo reprend exactement son design.

## Produire une vidéo

```bash
git clone --depth 5 -b motion-design https://github.com/FranceDeratisation/Ads-Lyon ~/md
cd ~/md/moteur && ./setup.sh
cp video_001_punaises_spray.py video_NNN_sujet.py   # puis réécrire uniquement les fonctions s1…s6 et SC
python3 video_NNN_sujet.py total                     # durée totale + débuts de scènes
python3 video_NNN_sujet.py still 12.5 test.png       # images de contrôle
for k in 0 1 2 3; do python3 video_NNN_sujet.py chunk $k 4 & done; wait
printf "file 'chunks/c%s.mp4'\n" 0 1 2 3 > list.txt
ffmpeg -y -f concat -safe 0 -i list.txt -c copy video.mp4
python3 music_up.py <durée_totale> music.wav
ffmpeg -y -i music.wav -af "highshelf=f=7000:g=-5,acompressor=threshold=-14dB:ratio=3:attack=10:release=120,loudnorm=I=-14:TP=-1.5" music_n.wav
ffmpeg -y -i video.mp4 -i music_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Sanipure_Reel_NNN_sujet.mp4
```
Version pour l'import Meta Business Suite (moins de 3,8 Mo, sans perte visible) :
```bash
ffmpeg -y -i video.mp4 -c:v libx264 -preset slow -b:v 500k -pass 1 -an -f null /dev/null
ffmpeg -y -i video.mp4 -i music_n.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 500k -pass 2 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest -movflags +faststart Sanipure_Reel_NNN_sujet_mbs.mp4
```
Le moteur dessine en Python/cairo (pas de génération d'image IA). Seules les fonctions de scène changent d'une vidéo à l'autre ; le fond, le logo, la typographie, les transitions et l'écran final restent identiques.

## Charte (validée par Matthieu — ne pas s'en écarter)
- Format 1080×1920, 30 i/s, 40 à 50 s, H.264 CRF 18, AAC 192 k, −14 LUFS.
- Fond : **jaune plein de sanipure.fr #F3B23E**, grand filigrane « SANIPURE » plus clair (#F8C870) qui défile lentement en bas. Aucun halo, aucune tache, aucun dégradé, aucun fond sombre.
- Logo : **SANIPURE®** en Montserrat Black, noir, en haut à gauche, fixe sur toute la vidéo (disparaît avant l'écran final, où il est en grand).
- Texte noir, **aligné à gauche** (marge 80 px), Montserrat Black pour les titres, Montserrat SemiBold pour les sous-titres. Mot clé : bloc noir, texte jaune. Étiquettes : pilules noires (texte blanc).
- Illustrations vectorielles posées directement sur le fond, éléments blancs nets (disques, cartes, calendrier), ombres douces. **Jamais de vidéo ou d'image encadrée**, jamais de bordure autour d'une illustration.
- Rythme **calme et pédagogique** : 7 à 9,5 s par écran, texte qui apparaît ligne par ligne (fondu + légère montée). Pas de flash, pas de rayons, pas d'effet « pop », pas de zoom brusque.
- **Transitions invisibles** : le fond et le logo ne bougent jamais ; les éléments sortants s'effacent en remontant, puis les entrants apparaissent. Aucun balayage, aucun noir, aucune coupure.
- Musique : `music_up.py` (pop/house entraînante 118 BPM). **Aucun bruit de transition** (pas de whoosh, pas de souffle).
- Zones sûres Reels : tout texte utile entre y = 220 et y = 1560 px.

## Structure d'une vidéo
1. Accroche : chip noire (sujet) + question ou affirmation forte, mot clé en bloc noir.
2. Trois écrans pédagogiques (RAISON 1/2/3, ou ÉTAPE, SIGNE, ERREUR…) : un titre court + une phrase d'explication + une illustration animée.
3. LA SOLUTION : « Un traitement professionnel SANIPURE. » ou équivalent + 3 cartes blanches (Diagnostic précis / Traitement adapté / Suivi et conseils) + « Agréé Certibiocide · Traitements raisonnés ».
4. Écran final identique à la vidéo 001 : SANIPURE® · EXPERTS ANTI NUISIBLES · phrase d'appel · ★★★★★ 4,9/5 · Avis Google · bouton noir « Demander un devis » avec pastille jaune et flèche (reflet puis flèche qui bouge) · sanipure.fr · Devis gratuit et détaillé.

Angle : toujours **mettre en avant le besoin d'un traitement SANIPURE** (pourquoi le faire soi-même ne suffit pas, signes à repérer, erreurs à éviter, ce que fait le professionnel), ton expert, positif, jamais d'angle « échec » de SANIPURE.

## Textes — contrôle strict obligatoire (décision de Matthieu, 15/12/2026)
- Relire **chaque phrase complète telle qu'on la lit**, y compris quand elle est répartie sur plusieurs lignes ou plusieurs animations (un mot manquant entre deux lignes = faute ; exemple corrigé : « Ce sont peut-être des punaises de lit »).
- Orthographe, grammaire, syntaxe, sens : une phrase doit avoir un sens seule. Coupures de lignes faites à la main (`\n`), jamais au milieu d'un groupe de mots (« Faites appel / à un expert. », pas « Faites appel à un / expert. »).
- Typographie française : apostrophe ’, espace insécable avant « ? ! : ; », guillemets « ».
- Faits : uniquement des faits établis et prudents (sources sérieuses), aucun chiffre inventé. Avis : seulement « 4,9/5 » et « Avis Google » (affichés sur sanipure.fr). Mention Certibiocide telle que sur le site.
- Promesses interdites : « éradication garantie », « 100 % », « définitif », « à vie », « résultat garanti ».
- Jamais de mention « Histoire fictive » ni « Images générées par IA ».
- Un agent indépendant relit tous les textes (liste des phrases complètes) avant le rendu final.

## Contrôle visuel obligatoire avant livraison
- Images fixes aux moments les plus chargés de chaque écran, plus une planche contact (1 image toutes les 1,5 s) de la vidéo finale, transitions comprises.
- Vérifier : aucun texte qui déborde, qui se chevauche ou qui touche un autre élément ; aucune étiquette sur une illustration ; aucun élément coupé ; proportions cohérentes (œufs ≈ jeunes punaises, etc.) ; bouton final net ; logo présent.
- Tout défaut est corrigé puis recontrôlé avant publication.

## Registre
`registre_videos.csv` : une ligne par vidéo (sujet, nuisible, angle, fichier, statut, date de publication, compte, lien du post). Ne jamais refaire un sujet ou un angle déjà traité. Les vidéos finies sont rangées dans `videos/NNN-sujet/` avec leur `script.md`.
