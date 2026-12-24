# Fabriquer les 10 vidéos de la nuit
Public : débutants francophones sur TikTok. But : une idée par vidéo, comprise en 40 à 60 secondes. Contenu éducatif, jamais un conseil.

1. `bash videos-bourse/installer.sh` (environ 3 minutes).
2. DATE = date du jour à Paris. Si `scripts/DATE` contient déjà 10 fichiers, ne réécris rien : passe à l'étape 5.
3. Prends les 10 sujets de la ligne datée du jour dans `PROGRAMME.md`. Relis 2 scripts existants comme modèles. Écris `scripts/DATE/01-<id>.json` … `10-<id>.json`.
4. Relis chaque script comme un prof sévère : calculs refaits un par un, aucune généralité fausse, aucune promesse.
5. `PLANCHES=1 bash videos-bourse/fabriquer.sh videos-bourse/scripts/DATE <dossier>` : regarde les 10 `travail/*/planche.jpg` (texte coupé, chevauchement, élément absent). Corrige. Compte 1 à 2 minutes par vidéo : lance-le en arrière-plan. Lis aussi le bilan de la voix : chaque scène est réécoutée automatiquement, et « scène 3 : 85 % fidèle, entendu … » signale un mot peut-être mal dit. Si l'erreur vient de la voix et pas de l'oreille, reformule la phrase et relance.
6. `bash videos-bourse/fabriquer.sh videos-bourse/scripts/DATE <dossier>` (à lancer en arrière-plan ; le son déjà fait est réutilisé). Résultat : 10 MP4, `LEGENDES.txt`, `FICHE.txt`.
7. `python3 videos-bourse/deposer.py videos-bourse/scripts/DATE <dossier> "<thème>"` : met les vidéos dans l'appli, page « Mes vidéos ». L'adresse et la clé (`DEPOT_URL`, `DEPOT_CLE`) sont dans la consigne de la tâche : ne les écris jamais dans ce dépôt.

## Un script
`{"id","titre","couleur":"bleu|violet|vert|rouge|orange","legende","hashtags":[3 à 5],"fiche":{"retenir","question","reponse"},"scenes":[7 à 11]}`, plus `"chiffres_reels":true,"sources":["Nom — URL"]` dès qu'un chiffre ou un fait réel est cité.

Chaque scène a `type`, `titre` (46 caractères maximum) et `say` : ce qui est dit, une phrase ou une liste de phrases (24 mots maximum chacune). Les éléments d'`items` apparaissent avec les DERNIÈRES phrases de `say`, une par élément ; `"at":[0,1]` choisit les phrases à la main. `"humeur":"surpris|inquiet"` change le robot.
- `accroche` : titre, sous, emoji. TOUJOURS la première. 2 secondes pour intriguer : une question, une erreur courante, un chiffre surprenant.
- `texte` : texte, emoji (facultatif)   ·   `chiffre` : valeur, de, avant, apres, dec, legende, couleur
- `barres` : items [{n, v, c}] (2 à 4), apres, dec   ·   `parts` (camembert) : items [{n, v, sort}], legende
- `courbe` : points [5 et +], reperes [{i, t, bas}], legende (« Exemple inventé » si c'est le cas), couleur, min, max. Deux courbes comparées : mêmes min et max.
- `duel` : 2 items {e: emoji, n, t, c}, signe   ·   `liste` : 2 à 4 items {e, t}
- `formule` : a {t, v}, op, b {t, v}, r {t, v}, avec 3 phrases   ·   `quiz` : 3 items, bonne (0 à 2) ; la DERNIÈRE phrase donne la réponse, après 3 secondes de compte à rebours
- `fin` : titre (la phrase à retenir), question (pour les commentaires). TOUJOURS la dernière.

## Écriture
- 95 à 175 mots dits. Phrases courtes, tutoiement, une image de la vie courante (pizza, boulangerie, glaces). Pas de jargon non expliqué.
- Au moins 6 types de scènes, et des accroches différentes d'une vidéo à l'autre. Pas plus de 5 quiz par nuit.
- Prononciation : `{S&P 500|esse and pi cinq cents}` affiche la gauche et dit la droite. Utile pour les mots anglais et les sigles. PER, ETF, PEA, CTO, PIB, BCE, AMF, CAC, %, € et tous les nombres sont gérés (dits en toutes lettres). La voix (Pocket TTS, « estelle ») dit toutes les phrases d'une scène d'un seul élan : écris-les pour qu'elles s'enchaînent comme à l'oral (« Et si… », « Mais attention… »), avec une vraie ponctuation.
- Écris « 7 600 € » avec des espaces simples.

## Règles
- Aucun conseil d'achat ou de vente, aucune promesse, aucun « gains garantis », aucun courtier recommandé, aucun lien commercial. Toujours montrer le risque.
- Les exemples chiffrés sont inventés et présentés ainsi. Tout fait réel (fiscalité, histoire, entreprise, statistique) est vérifié la nuit même sur une source fiable (AMF, service-public.gouv.fr, INSEE, Banque de France, rapport officiel), sinon retiré.
- Pas de logo de marque, pas de personne réelle imitée, pas de musique du commerce (la musique est fabriquée par `son.py`).
- Ne mets aucune information personnelle dans les scripts : ce dépôt est public.
