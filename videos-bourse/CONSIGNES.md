# Fabriquer une série de 10 vidéos
**Depuis le 31/12, TOUTES les nouvelles vidéos sont au format « keynote » (dernière section).** Les formats « histoire » (hologramme) et « documentaire » (personnages) ne servent plus à fabriquer ; leurs règles d'écriture, de voix, de musique et de vérification des faits restent valables. Les étapes 2 à 6 ci-dessous, « Un script » et « Image » décrivent l'ancien format, gardé pour mémoire : ne l'utilise plus. Rythme : une vidéo par jour à 19 h (Paris), séries de 7 épisodes soignés. Restent valables : l'écriture, « Apprendre des résultats » et les règles.
Une nouvelle série se fabrique seulement quand les 10 vidéos précédentes sont toutes publiées. Avant d'écrire, on lit les statistiques et on en tire des leçons (voir « Apprendre des résultats »).
Public : débutants francophones sur TikTok. But : une idée par vidéo, comprise en 40 à 60 secondes. Contenu éducatif, jamais un conseil.

1. `bash videos-bourse/installer.sh` (environ 3 minutes).
2. DATE = date du jour à Paris. Si `scripts/DATE` contient déjà 10 fichiers, ne réécris rien : passe à l'étape 5.
3. Sujets : 6 au moins viennent de `PROGRAMME.md` (première ligne pas encore faite, dans l'ordre), 4 au plus viennent des leçons tirées des statistiques. Aucun sujet déjà traité : regarde `scripts/*/` ET les noms des vidéos dans `index.json`. Relis 2 scripts existants comme modèles. Écris `scripts/DATE/01-<id>.json` … `10-<id>.json`.
4. Relis chaque script comme un prof sévère : calculs refaits un par un, aucune généralité fausse, aucune promesse.
5. `PLANCHES=1 bash videos-bourse/fabriquer.sh videos-bourse/scripts/DATE <dossier>` : regarde les 10 `travail/*/planche.jpg` (texte coupé, chevauchement, élément absent). Corrige. Compte 1 à 2 minutes par vidéo : lance-le en arrière-plan. Lis aussi le bilan de la voix : chaque scène est réécoutée automatiquement, et « scène 3 : 85 % fidèle, entendu … » signale un mot peut-être mal dit. Si l'erreur vient de la voix et pas de l'oreille, reformule la phrase et relance.
6. `bash videos-bourse/fabriquer.sh videos-bourse/scripts/DATE <dossier>` (à lancer en arrière-plan ; le son déjà fait est réutilisé). Résultat : 10 MP4, `LEGENDES.txt`, `FICHE.txt`.
7. `python3 videos-bourse/deposer.py videos-bourse/scripts/DATE <dossier> "<thème>" <dossier>/bilan.txt` : met les vidéos et le bilan dans l'appli, page « Mes vidéos ». L'adresse et la clé (`DEPOT_URL`, `DEPOT_CLE`) sont dans la consigne de la tâche : ne les écris jamais dans ce dépôt.

## Un script
`{"id","titre","objet":"<objet 3D principal>","legende","hashtags":[3 à 5],"fiche":{"retenir","question","reponse"},"scenes":[7 à 11]}`, plus `"chiffres_reels":true,"sources":["Nom — URL"]` dès qu'un chiffre ou un fait réel est cité.

Chaque scène a `type`, `titre` (46 caractères maximum) et `say` : ce qui est dit, une phrase ou une liste de phrases (24 mots maximum chacune). Les éléments d'`items` apparaissent avec les DERNIÈRES phrases de `say`, une par élément ; `"at":[0,1]` choisit les phrases à la main.
- `accroche` : titre, sous (court). TOUJOURS la première. 2 secondes pour intriguer : une question, une erreur courante, un chiffre surprenant. L'objet 3D principal est affiché tout seul, ici et à la fin.
- `texte` : texte (85 caractères maximum), avec soit `objet` (plein écran), soit `icone`   ·   `chiffre` : valeur, de, avant, apres, dec, legende, couleur
- `barres` : items [{n, v, c}] (2 à 4), apres, dec   ·   `parts` (camembert) : items [{n, v, sort}], legende
- `courbe` : points [5 et +], reperes [{i, t, bas}], legende (« Exemple inventé » si c'est le cas), couleur, min, max. Deux courbes comparées : mêmes min et max.
- `duel` : 2 items {icone, n, t, c}   ·   `liste` : 2 à 4 items {icone, t}
- `formule` : a {t, v}, op, b {t, v}, r {t, v}, avec 3 phrases   ·   `quiz` : 3 items, bonne (0 à 2) ; la DERNIÈRE phrase donne la réponse, après 3 secondes de compte à rebours
- `fin` : titre (la phrase à retenir), question (pour les commentaires). TOUJOURS la dernière.

## Image : un rendu professionnel
Nom affiché en haut des vidéos : DÉCLIC BOURSE (compte TikTok). Ne cite pas Khetwa dans les vidéos ni dans les légendes.
Style : studio sombre, texte aligné à gauche, une seule couleur forte (émeraude). Aucun emoji à l'image, aucune mascotte. L'or et le rouge servent seulement quand ils ont un sens (`"c":"or"`, `"c":"rouge"` pour une perte).
- **Objets 3D** (`objet`), filmés à l'avance : `part` (gâteau en parts : action, répartition), `panier` (bol de billes : ETF), `sablier` (temps), `pieces` (piles de pièces), `etiquette` (prix), `balance` (offre et demande, comparer), `oeufs` (diversification), `escalier` (progresser, remonter), `ville` (grandes et petites entreprises), `glace` (pièce dans la glace : inflation, argent bloqué), `courbe` (hausse), `dominos` (krach, contagion), `bulle` (bulle, prix gonflé), `coffre` (épargne, trésorerie), `documents` (comptes, résultats), `loupe` (analyser), `echecs` (stratégie), `cible` (objectif), `cadenas` (sécurité, blocage), `anneaux` (lien, corrélation), `engrenages` (mécanisme). Un objet principal différent pour chaque vidéo de la série, et 1 ou 2 autres objets dans des scènes `texte`.
- **Icônes** (`icone`) : noms anglais de lucide.dev, par exemple `banknote`, `coins`, `piggy-bank`, `landmark`, `building-2`, `factory`, `trending-up`, `trending-down`, `chart-column`, `chart-line`, `triangle-alert`, `shield`, `clock`, `calendar`, `calculator`, `tag`, `globe`, `scale`, `rocket`, `file-text`. Le vérificateur refuse un nom inconnu.
- `courbe` : 8 à 14 points irréguliers font plus vrai que 5. `barres` : toutes négatives, elles pendent sous la ligne.
- Ajouter un objet 3D : le décrire dans `studio.py` (Blender, `pip install bpy`), le rendre, puis poser le MP4 dans `objets/`. Pas pendant la fabrication d’une série.

## Écriture
- 95 à 175 mots dits. Phrases courtes, tutoiement, une image de la vie courante (pizza, boulangerie, glaces). Pas de jargon non expliqué.
- Au moins 6 types de scènes, et des accroches différentes d'une vidéo à l'autre. Pas plus de 5 quiz par série.
- Prononciation : `{S&P 500|esse and pi cinq cents}` affiche la gauche et dit la droite. Utile pour les mots anglais et les sigles. PER, ETF, PEA, CTO, PIB, BCE, AMF, CAC, %, € et tous les nombres sont gérés (dits en toutes lettres). La voix (Pocket TTS, « estelle ») dit toutes les phrases d'une scène d'un seul élan : écris-les pour qu'elles s'enchaînent comme à l'oral (« Et si… », « Mais attention… »), avec une vraie ponctuation.
- Écris « 7 600 € » avec des espaces simples.

## Apprendre des résultats
Mesures disponibles par vidéo : vues, personnes touchées, durée moyenne regardée, likes, commentaires, partages.
- **Rétention** = durée moyenne regardée ÷ durée de la vidéo. C'est la mesure principale, avec les vues. Compare la durée moyenne regardée au script : dans quelle scène les gens partent-ils ?
- Compare aussi likes, commentaires et partages pour 100 vues. Un partage ou un commentaire vaut plus qu'un like.
- Ne compare que des vidéos publiées depuis au moins 48 h, et signale l'effet possible de l'heure, du jour ou de l'ancienneté. Avec peu de vues (moins de 200 environ par vidéo) ou un écart faible, dis « trop tôt pour conclure » : le hasard domine.
- Explique la meilleure et la moins bonne en comparant ce qui change : première phrase, titre de l'accroche, sujet, durée, objet 3D, types de scènes, légende, question finale. C'est une hypothèse, pas une preuve.
- Améliore pour de vrai : choisis 1 ou 2 changements, applique-les à 5 vidéos de la nouvelle série et garde les 5 autres comme avant, pour pouvoir comparer au bilan suivant. Note lesquelles dans le bilan. Un changement confirmé deux fois devient la règle ; un changement qui échoue est abandonné.
- Leviers permis : accroche, rythme, durée (75 à 150 secondes), ordre des scènes, sujets, titres, légendes, hashtags, question finale. Jamais : exagérer, faire peur, promettre un gain, tromper pour obtenir des vues. Exactitude d'abord.
- `bilan.txt` (2 500 caractères maximum, français simple, tutoiement, sans Markdown) : les chiffres de la série, la meilleure et pourquoi, la moins bonne et pourquoi, les leçons confirmées ou abandonnées depuis le début (recopie-les d'un bilan à l'autre), ce qui change et sur quelles vidéos. Ce texte sert de mémoire à la série suivante, et il est lisible publiquement : rien de personnel.

## Règles
- Aucun conseil d'achat ou de vente, aucune promesse, aucun « gains garantis », aucun courtier recommandé, aucun lien commercial. Toujours montrer le risque.
- Les exemples chiffrés sont inventés et présentés ainsi. Tout fait réel (fiscalité, histoire, entreprise, statistique) est vérifié la nuit même sur une source fiable (AMF, service-public.gouv.fr, INSEE, Banque de France, rapport officiel), sinon retiré.
- Pas de logo de marque, pas de photo trouvée sur internet, pas de personne réelle imitée, pas de musique du commerce (la musique est fabriquée par `son.py`).
- Ne mets aucune information personnelle dans les scripts : ce dépôt est public.

## Format « histoire » (mini-documentaire, 75 à 150 secondes)
Remplacé le 31/12 par le format « keynote » (image), l'écriture reste valable. Modèles : `histoires/01-premiere-action.json` à `07-fonds-indiciel.json`. Sujets et ordre : « Histoires » dans `PROGRAMME.md`. Le premier mot de la vidéo doit déjà intriguer : pas d'introduction. Une histoire vraie, un personnage, une seule notion à retenir, un épisode d'une série.
- Fabriquer : `bash installer.sh`, puis `bash fabriquer-histoire.sh histoires/NN-nom.json <dossier> [ouest est sud nord ...]` (rectangles de carte à montrer de très près ; `PLANCHES=1` pour s'arrêter à l'image de contrôle). Compte 10 à 20 minutes par épisode, un seul à la fois, en arrière-plan : programme chaque épisode dès qu'il est prêt.
- Contrôles avant de publier : regarder `planche.jpg` en entier, lire les alertes de fidélité de la voix, `ffprobe` (1080x1920, du son), et regarder 6 images de la vidéo finie.
- Carte : regarde une image de chaque plan rapproché (« carte.py … image T »). Une distance dont log2(d × 1,15) a une partie décimale entre 0,32 et 0,68 tombe entre deux tailles de points et les déforme : décale-la un peu.
- Hologrammes prêts dans `objets/*.points.json` : navire, tulipe, pomme, arbre, billets, dominos, panier. En ajouter dans `dessine()` de `hologramme.py` (quelques lignes et courbes), puis `python3 hologramme.py nom objets/nom.points.json`. Une histoire = un objet qui la résume.
- Un `nombre` posé sur un hologramme prend `"bas": 1`. Un titre de scène tient sur une ligne (22 signes environ) si un panneau s'affiche dessous.
- Habillage « réacteur », propre à la chaîne : bleu nuit et traits lumineux, globe en hologramme, année au centre du réacteur (l'anneau extérieur montre l'avancement), or réservé à ce qui compte. Ne pas revenir aux titres dorés et aux notes manuscrites, trop proches d'une autre chaîne.
- Une scène : `annee` (affichée dans le réacteur), `tension` (0 à 1, force de la musique), `chapitre`, `titre`, `say`, `at`, `items`, et soit `camera` (survol 3D : `p` phrase de départ, `d` durée, `v` = [longitude, latitude, distance, inclinaison, cap] ; distance 2,5 = globe, 0,08 = ville), soit `holo` (objet 3D en hologramme, fait par `hologramme.py`). `lieux` et `routes` se posent sur la carte.
- `items` (`k`) : `lieu`, `nombre`, `alerte` (bandeau court), `jours` et `foule` (1 carré ou 1 point = 1 unité), `partage`, `definition`, `frise`, `registre`, `tampon`, `graphe` (`p` valeurs, `a` et `b` étiquettes, `s` « tracé inventé » ou « tracé simplifié », `m` = [rang, texte] pour un repère), `barres` (`r` = [texte, longueur 0 à 1, couleur]), `suite`. `fin` = numéro de la dernière phrase où l'élément reste affiché. Deux éléments au même endroit ne doivent jamais se suivre sans `fin`.
- Débit : `"debit": 1.12` accélère la voix de 12 % sans la rendre aiguë.
- Voix : `"voix": "voix/conteur"` avec `"stable": true`, `"eclat": true` et `"debit": 1.12` (narrateur classique, posé et régulier, validé : à garder pour toutes les vidéos). `stable` garde un volume constant : jamais de chuchotement. `voix/impact`, `impact2`, `intrigue` ont été refusées par le spectateur test. Toutes inventées avec Qwen3-TTS (Apache 2.0) à partir d'une description, jamais la copie d'une personne. Garder la même pour toute la série. Écrire comme on raconte : phrases courtes, une question, un suspense à la fin de chaque scène.
- Pas de voix jouée : ne mets jamais `"ton"` dans une scène (changements d'émotion et chuchotements, refusés). Pas de points de suspension dans `say` : ils font baisser et traîner la voix. Au plus une exclamation toutes les trois ou quatre phrases. Parler à « tu », poser une question puis y répondre, première phrase choc.
- Musique : `"musique"` = `tension.mp3` ou `revelation.mp3` (vrai rythme, grosse basse, batterie, environ 145 battements par minute), avec `"musique_force": 1.35` et `"musique_retrait": 0.5` pour qu’elle s’entende bien sous la voix. Créées avec ACE-Step 1.5 (MIT). Alterner. `mystere` et `enquete` sont trop calmes.
- Chaque date, nom et chiffre est confirmé par deux sources sérieuses. Ce qui est contesté est retiré ou présenté comme tel. Un tracé inventé est signalé à l'image. Les faits sombres ne sont pas effacés.
- Légende : ajouter « Relief : Terrain Tiles (Mapzen), Natural Earth ».

## Format « documentaire » (motion design illustré, environ 2 minutes)
Demandé le 31/12 : noir, bleu nuit, blanc, touches de vert, personnages illustrés, bougies, 3 à 5 mots de vocabulaire. Modèle : `documentaires/01-lundi-noir.json` (texte, sources, bruitages) et `documentaires/01-lundi-noir.mjs` (une fonction d'animation par scène, même `nom`).
- Fabriquer : `bash installer.sh`, puis `bash fabriquer-documentaire.sh documentaires/NN-nom.json <dossier>`. La voix prend 30 à 40 minutes, l'image quelques minutes.
- Structure : accroche (0-10 s, une question), histoire, fiches de vocabulaire (mot, définition, animation, exemple), explication, résumé et question.
- Les animations se calent sur les mots dits : `mot(S, phrase, 'mot', n)` donne l'instant du n-ième mot de la phrase. Jamais de secondes écrites à la main.
- Boîte à outils (`documentaire-outils.mjs`) : `perso` (personnage articulé : bras, jambes, expression, regard, de dos), `gens(i)` (tenue au hasard), `marche`, `Trois` (boîtes et bougies 3D), `bougie`, `fiche` (mot n sur 4), `etiquette`, `monte` (texte animé), `verre` (panneau), `fond`.
- Bruitages : `"sons": [[nom, phrase, mot ou null, décalage]]`, noms dans `documentaire-son.py`.
- Pas de rouge : la hausse est verte, la baisse blanche. Un chiffre ou un tracé inventé est signalé à l'image.
- Zone utile pour TikTok : entre y = 230 et 1370, sous-titres à 1478.

## Format « keynote » (motion design typographique, environ 70 secondes)
Format unique depuis le 31/12 : validé pour tous les prochains épisodes. Le texte dit apparaît mot à mot en grand, le mot clé est entouré d'un trait néon, les fonds alternent (nuit, clair, vert, bleu), les objets sont des cartes et des appareils inclinés en 3D. Aucun personnage dessiné. Modèle : `keynote/01-lundi-noir.json` (texte, sources, bruitages) et `keynote/01-lundi-noir.js` (une fonction par scène, même `nom`, même ordre).
- Fabriquer : `bash installer.sh`, puis `bash fabriquer-keynote.sh keynote/NN-nom.json <dossier>`. Reprendre le style, jamais le texte, le logo ni les images de la référence.
- `scene(nom, thème, passage, q => { … return (u, t) => { … } })` : thèmes `nuit clair vert bleu`, passages `zoom recul droite haut bas`. Changer de thème à chaque scène. `u` = secondes depuis le début de la scène.
- `texte(q, phrase, premierMot, ['ligne', 'avec [mot clé]'], {y, z, fin})` : les mots doivent être exactement ceux de `say`. `_` = espace insécable (`22,6_%`, `nom_?`). Deux ou trois lignes, 20 signes au plus, un ou deux mots clés.
- `quand(S, phrase, 'mot', n)` donne l'instant où un mot est dit. Jamais de secondes écrites à la main pour un événement.
- `pose(élément, {x, y, z, rx, ry, rz, s, o, b})` place par le centre ; `z` règle aussi l'ordre d'affichage. `res(secondes)` = ressort, `ex` et `io3` = courbes de mouvement, `courbe`, `rouleau` (compteur), `terme` (pastille « Mot à retenir »).
- Tout doit dépendre du temps seulement (pas de transition CSS ni de `Math.random`) : le flou de mouvement calcule jusqu'à 8 vues par image.
- Durée : 60 à 120 secondes, 10 à 14 scènes. Accroche dans les 3 premières secondes, histoire vraie, 3 ou 4 mots de Bourse définis simplement, résumé, question finale, puis la signature Déclic Bourse (reprendre la scène `fin` du modèle).
- Chaque épisode a ses propres images : invente les objets qui racontent son histoire, ne recopie pas les scènes du modèle, sauf la signature. Un exemple ou un tracé inventé est signalé à l'image.
- `fiche` (`retenir`, `question`, `reponse`) est obligatoire : l'appli en a besoin.
- Temps : environ 15 minutes de voix et 20 de rendu par épisode, plus l'écriture. Un seul à la fois. Sans attendre la voix, on règle les images avec un `temps.json` provisoire (mêmes clés : `fin`, `images`, `scenes[].t, fin, phrases[].t, d, mots[[mot, début, fin]]`).
- Contrôles : regarder la planche, puis `node keynote.mjs script.json dossier image T fichier.jpg` en taille réelle pour deux ou trois scènes. Défauts déjà vus : texte trop large (signalé dans le terminal), élément qui dépasse à droite, objet qui cache une courbe, scène vide au début, signature trop courte.
- `"generique": 2.2` allonge la fin pour la signature.
