# Essais de styles (1er janvier 2027)
Le même passage (krach de 1929, 12,6 s) en 9 styles : 1 motion design premium, 2 flat design, 3 isométrique 3D, 4 documentaire cinématique, 5 tableau blanc, 6 typographie cinétique, 7 rétro, 8 personnages 3D, 9 mélange 60/30/10. Le style de la série n'est pas encore choisi.

`npm install`, puis `node rendre.mjs <1-9> planche [t1,t2…]` (images de contrôle) ou `SON=<wav> node rendre.mjs <1-9> video [sous-images] [pages]`. L'étiquette en haut (page.html, `eti`) ne sert qu'à la comparaison.

Photo `photos/foule.jpg` : Wall Street, 29 octobre 1929, domaine public (œuvre du gouvernement fédéral des États-Unis, Wikimedia Commons « Crowd outside nyse.jpg »). Indice Dow Jones : clôtures réelles aux points clés, tracé interpolé entre eux. Le journal et le ruban du téléscripteur sont imaginés.

## Style retenu (1er janvier 2027)

Le mélange (n° 9) avec les maquettes isométriques de nuit pour expliquer les mots difficiles : `s/s10.js`.
Extrait de 34,5 s sur le krach de 1929 :

    DUREE=34.5 SON=chemin/vers/son.wav node rendre.mjs 10 video 2 4

- Histoire : photo d'archive libre de droits, datée et légendée.
- Chiffres : graphiques et objets 3D sombres, vert de la marque.
- Mot fort : un seul mot en très grand, une ou deux fois par épisode.
- Mot à retenir : maquette isométrique, pastille « LE MOT À RETENIR », une seule idée par plan.
- Exemple inventé ou simplifié : le signaler à l'écran.
