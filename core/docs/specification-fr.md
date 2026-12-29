# beforeword · Cartes d’enregistrements et modifications réversibles

Spécification d’implémentation · 29 décembre 2026 · Version candidate `1.0.0-rc.1`

Dans le [Protocole de lecture](https://beforeword.xyz/protocol/fr/), les lignes « Kirill. » et « Kirill! » diffèrent en une position. Chaque signe de ponctuation final occupe un octet. Une carte des longueurs seule donne le même résultat pour les deux lignes. Un enregistrement complet préserve la différence. La couche de modification peut conserver la première ligne et afficher la seconde si l’appelant fournit cette modification. Aucune des deux opérations ne fournit la voix de la personne qui a appelé le nom.

## 1. Portée et versions

| Identifiant | S’applique à | Point d’entrée JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Enregistrement, coordonnées et coordonnées compactes | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Session, variante projetée et historique enregistré | `dist/index.js` · `TRANSFORM` |

La version du produit est 2.0. Les deux chaînes ci-dessus identifient des formats de données. Faites correspondre chaque chaîne exactement, y compris la casse. La version du paquet de référence est distincte. Conservez ensemble les deux modules ES. Le second importe le premier et réexporte son API publique. Une implémentation des seules cartes d’enregistrements peut utiliser le premier module indépendamment.

Le contrat couvre la séquence fournie au module. Toutes les positions reçoivent le même traitement, y compris la ponctuation, le mot « beforeword » et les noms de champs ci-dessous. Le noyau ne choisit aucun passage, n’assigne aucune lecture et ne propose aucune valeur pour un emplacement. Seules des modifications explicites produisent une variante. Le protocole n’exige ni changement ni sélection d’une règle pour lire une ligne telle que `1 + 1 = 10`.

Les règles suivantes spécifient des résultats observables. Une autre implémentation peut utiliser des structures de données différentes. Les détails concernant les valeurs JavaScript, les exceptions et l’identité des objets spécifient l’API de référence.

## 2. Entrée et notation

### Décodage strict

Un enregistrement est une séquence finie d’octets en UTF-8 strict. Une entrée vide est valide. Les fonctions sur les octets acceptent un `Uint8Array` sur un stockage non partagé. Elles ne copient que la vue fournie. L’octet 0 est son premier octet, même pour un sous-tableau. Modifier l’entrée ultérieurement ne peut pas changer un résultat.

Lisez de gauche à droite dans l’ordre de stockage. À chaque octet de départ, acceptez exactement une ligne de ce tableau. Les entrées sont hexadécimales, les intervalles sont inclusifs, et un tiret signifie qu’il n’y a pas d’octet supplémentaire. Ce sont les séquences de la RFC 3629 §4.

| Premier | Deuxième | Troisième | Quatrième |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC ou EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Pour un seul octet, utilisez sa valeur. Pour une séquence multioctet de longueur 2, 3 ou 4, prenez respectivement les 5, 4 ou 3 bits de poids faible du premier octet. Ajoutez ensuite les 6 bits de poids faible de chaque octet de continuation dans l’ordre. Si aucune ligne ne correspond, y compris en cas de fin tronquée, échouez à l’octet de départ de cette séquence. Ne renvoyez aucun résultat partiel.

Les adaptateurs de chaînes acceptent une chaîne primitive JavaScript. Lisez chaque substitut haut `D800–DBFF` avec exactement un substitut bas suivant `DC00–DFFF`. Pour les unités de code `h` et `l`, le scalaire est `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Rejetez tout substitut non apparié à son propre indice UTF-16. Toutes les autres unités se suffisent à elles-mêmes. Passez une chaîne directement à l’adaptateur lorsque cette vérification importe. Une conversion préliminaire avec `TextEncoder` peut déjà avoir remplacé un substitut non apparié.

Préservez U+FEFF même au début, un U+FFFD littéral, U+0000, les caractères de contrôle, les scalaires non assignés et les non-caractères. Préservez la casse, les espacements et les fins de ligne. N’effectuez ni normalisation, ni rognage, ni substitution d’erreur, ni conversion typographique, ni identification de langue, ni segmentation en mots ou en graphèmes. CR et LF occupent des positions distinctes. Les séquences `"é"` et `"e\u0301"` ont respectivement une et deux cellules. Les échappements entre guillemets dans les exemples désignent des valeurs de chaîne décodées.

### Trois systèmes de coordonnées

Une **cellule** représente une valeur scalaire Unicode dans l’ordre logique de la séquence, indépendamment de la mise en page ou du sens d’écriture. Un glyphe peut s’étendre sur plusieurs cellules. Pour `n` cellules, il y a `n + 1` limites numérotées de 0 à `n`. Un intervalle `[from,to)` inclut son extrémité gauche et exclut son extrémité droite. Exigez `0 ≤ from ≤ to ≤ n`. L’intervalle vide `[n,n)` est valide, y compris lorsque `n = 0`.

Une cellule a deux limites, une avant et une après. La lecture de `n + 1` repose sur une convention apprise. Il a aussi fallu apprendre « une », « avant », « après » et tous les mots qui expliquent cette notation.

Tous les indices, décalages et comptes sont des entiers de 0 à 9,007,199,254,740,991, sous réserve de la limite de séquence applicable. Rejetez le zéro négatif, les fractions, les nombres non finis et les conversions implicites. Les décalages en octets comptent les octets UTF-8. Les décalages UTF-16 comptent les unités de code.

| Scalaire, hexadécimal | Largeur UTF-8 | Largeur UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF ou E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Soient `B(i)` et `U(i)` les comptes d’octets et d’unités UTF-16 avant la limite `i`. Tous deux commencent à zéro. Pour chaque scalaire à l’indice `i`, ajoutez les largeurs correspondantes pour obtenir `B(i+1)` et `U(i+1)`. Ses quatre décalages, dans l’ordre, sont `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Son **emplacement** est l’objet `{from: i, to: i+1}`. L’emplacement n’a pas de champ de contenu. Toutes les modifications utiliseront ces limites scalaires d’origine, même après que la variante a changé de longueur.

## 3. Contrat de données

### En-tête commun

Chaque carte, session, projection et historique enregistré commence par cinq champs. Les champs apparaissent directement dans l’objet. Il n’y a pas d’en-tête imbriqué. Le premier champ dépend de la couche.

| Champ dans l’ordre de sortie | Valeur JSON requise |
| --- | --- |
| `protocol` | `"beforeword/1.0"` pour les cartes ou `"beforeword/transform/1.0"` pour la couche d’édition |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Quelle que soit l’entrée, le champ `finalMeaningAllowed` vaut `false`. Cette convention interdit de fixer une lecture définitive. Elle ne déclare pas le texte faux. Les noms et les valeurs des champs ne permettent d’établir ni l’identité de l’auteur, ni son accord, ni la véracité d’une affirmation. L’enregistrement conserve dans la session son propre en-tête de base. « Interdit », « ne », « pas » et « faux » sont aussi des mots appris.

Chaque objet listé possède exactement les champs spécifiés. Les tableaux sont denses et ordonnés. Utilisez des données ordinaires avec des propriétés de données propres et énumérables. Gardez les proxies, les accesseurs et les objets exécutables hors de l’API. Pour les octets de référence, émettez les clés dans l’ordre indiqué en utilisant ECMAScript `JSON.stringify` sans remplaçant, sans espaces supplémentaires ni échappements additionnels. Encodez le résultat en UTF-8 sans BOM d’enveloppe initiale ni saut de ligne final. Cela laisse intact tout U+FEFF à l’intérieur de la source. Les exemples développés utilisent des espaces pour la lisibilité.

Les lecteurs vérifient les valeurs décodées et peuvent accepter un ordre différent des membres de l’objet. Des graphies JSON telles que `"Я"` et `"\u042F"` se décodent vers la même valeur. Là où des clés uniques doivent être imposées, vérifiez-les avant l’analyse. JavaScript `JSON.parse` conserve la dernière occurrence.

### Trois cartes

| Constructeur | Résultat | Champs après l’en-tête |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

La carte complète contient le `source` décodé exact. Chaque tableau a une longueur de `n`. Chaque cellule porte le `id` à base zéro, la chaîne à un seul scalaire `value`, son étiquette `codePoint` et les quatre décalages. Écrivez l’étiquette comme `U+` suivi de chiffres hexadécimaux en majuscules, complétés à gauche par des zéros jusqu’à un minimum de quatre chiffres. La concaténation de chaque `value` dans l’ordre doit produire la source entière.

Pour les octets `D0 AF`, la carte complète est

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

La carte de structure omet `source`. Ses cellules contiennent exactement `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` dans cet ordre. Les coordonnées et les emplacements correspondent à la carte complète.

La carte compacte stocke un chiffre ASCII de `1` à `4` par scalaire, dans l’ordre, sous la forme d’une chaîne unique `widths` sans séparateurs. Chaque chiffre donne la largeur UTF-8. Reconstituez la carte de structure à l’aide des sommes préfixes de la §2. L’incrément UTF-16 vaut 2 pour le chiffre `4` et 1 sinon. Générez un emplacement pour chaque chiffre. Une entrée vide donne `widths: ""`, ou deux tableaux vides dans l’une ou l’autre carte développée, avec `source: ""` dans la carte complète.

### Validation et récupération des octets

Utilisez `isRecordMap(x)`, `isStructureMap(x)` ou `isCompactMap(x)` sur les données décodées. Chacun renvoie un booléen pour cette forme exacte. Validez l’en-tête, les clés autorisées et les types. Dans une carte compacte, inspectez chaque chiffre. Dans les cartes développées, vérifiez les deux longueurs de tableau, chaque index, chaque emplacement et chaque frontière consécutive à partir de zéro. Dans une carte de structure, exigez des largeurs d’octets de 1 à 4 et la largeur UTF-16 correspondante. Dans une carte complète, parcourez la source indépendamment, comparez chaque scalaire, étiquette et largeur, et exigez que la dernière cellule épuise la source. Une simple vérification de forme ne détecte pas les incohérences entre champs.

`expandStructure` valide d’abord la carte compacte. `restore(record)` revalide la carte complète avant d’allouer un nouveau `Uint8Array` de longueur `B(n)`. Encodez la valeur de chaque cellule dans l’ordre en utilisant la plus courte séquence UTF-8 de la §2. Pour une valeur multioctet, placez les groupes successifs de six bits de poids faible dans des octets de continuation de droite à gauche avec le préfixe `10`. Préfixez les bits restants avec `110`, `1110` ou `11110` pour les largeurs 2, 3 ou 4. L’encodage unique accepté de chaque scalaire rend possible une récupération octet pour octet. Une entrée chaîne récupère l’encodage UTF-8 de cette chaîne.

Aucune des deux formes de coordonnées ne peut fournir les valeurs d’origine en général. Toutes deux exposent des motifs de longueur. La validation vérifie la cohérence interne. Confirmez l’identité avec une source détenue séparément en comparant les octets récupérés à cette source.

## 4. Intervalles et recherches inverses

Utilisez une carte complète ou de structure fraîche, ou une copie immuable déjà validée. Développez d’abord une carte compacte. Les fonctions d’intervalle s’appuient sur l’intégrité de la carte et ne la revalident pas.

`rangeOf(map, from, to)` renvoie un `Span` avec les clés `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Les quatre dernières valeurs sont `B(from)`, `B(to)`, `U(from)`, `U(to)`. À une frontière non nulle, lisez la fin de la cellule précédente.

`boundaryAt(map, axis, offset)` prend `"byte"` ou `"utf16"`. Vérifiez le décalage par rapport au total correspondant, borne incluse. Renvoyez 0 à zéro. Sinon, trouvez la première cellule dont la fin sur cet axe est supérieure ou égale au décalage. Renvoyez son index plus un uniquement en cas d’égalité. Un décalage intérieur échoue sans arrondi.

Pour `"Я 🍀\r\n"`, le résultat compact est `"21411"`. La frontière finale est 5, à l’octet 9 et à l’unité UTF-16 6.

| Cellule | Scalaire | Octets | Unités UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

L’intervalle d’octets `[3,7)` se décode vers la même chaîne que la tranche JavaScript `source.slice(2,4)`. Le décalage UTF-16 3 tombe à l’intérieur de la paire de substituts. Il est invalide comme frontière même si la frontière scalaire 3 existe.

## 5. Modifications réversibles

### Session et actions

`openBytes(bytes)` et `openText(text)` appliquent les mêmes règles d’entrée que le noyau. Une nouvelle session contient l’intégralité de `record`, un tableau trié vide `edits`, deux piles d’historique vides `past` et `future`, ainsi que les comptes nuls `undoCount` et `redoCount`, dans cet ordre après l’en-tête de modification. Ne transmettez que les sessions renvoyées par le module. Chargez les données enregistrées via `deserialize`.

Une modification possède les clés ordonnées `kind`, `from`, `to`, suivies de `value` exactement là où cela est requis. Une cible de suppression ne possède que `from` et `to`. Les deux indices désignent toujours l’enregistrement d’origine.

| `kind` | Étendue requise | `value` | Sortie |
| --- | --- | --- | --- |
| `hide` | `from < to` | Absent | Chaîne vide |
| `slot` | `from < to` | Absent | `[ ___ ]` |
| `replace` | `from < to` | Requis | Chaîne fournie |
| `insert` | `from = to` | Requis | Chaîne fournie |

Exigez une chaîne primitive non vide et bien formée pour chaque valeur fournie. Utilisez `hide` pour ne rien émettre. La constante `PLACEHOLDER` comporte sept scalaires ASCII, en hexadécimal `5B 20 5F 5F 5F 20 5D`. L’emplacement non rempli du noyau ne porte que des coordonnées. L’action explicite `slot` émet l’espace réservé une seule fois pour toute son étendue. Préservez le type même si un remplacement écrit `[ ___ ]` ou répète exactement la source. Aucun littéral dans la source ne déclenche une modification.

### Transaction atomique

`commit(s, {remove, add})` prend deux tableaux requis. Au moins l’un d’eux doit contenir un élément. Appliquez les étapes suivantes comme une seule unité.

1. Vérifiez la forme de l’opération et des deux tableaux. Validez et copiez les cibles dans l’ordre d’entrée, puis les modifications entrantes. Vérifiez chaque forme avant ses bornes, puis vérifiez l’étendue de l’action et toute valeur éventuelle.
2. Triez chaque copie par `from` croissant, en départageant les égalités par `to` croissant. Faites correspondre chaque suppression exactement une fois avec les modifications actives existantes par les deux bornes. Les cibles absentes et répétées échouent, même si la même cible figure dans `add`.
3. Combinez les modifications restantes avec les ajouts et triez selon la même règle. Pour chaque paire consécutive `a, b`, rejetez `b.from < a.to` ou les paires de bornes identiques. Cela rejette les étendues qui s’intersectent, une insertion strictement à l’intérieur d’une étendue consommée et deux insertions en un même point.
4. En cas de succès, renvoyez une nouvelle session avec ce plan, le même enregistrement d’origine et une nouvelle entrée d’historique contenant l’intégralité des modifications supprimées et ajoutées. Videz la pile de rétablissement de la nouvelle session. Un échec laisse l’intégralité de la session antérieure disponible sans changement partiel.

Les intervalles adjacents sont autorisés. À une borne partagée, l’ordre de sortie est l’intervalle de gauche, l’insertion, puis l’intervalle de droite. Pour insérer plusieurs scalaires en un point, soumettez une seule chaîne. Pour modifier une modification active, supprimez sa cible exacte et ajoutez la nouvelle modification dans la même transaction. Une transaction réussie compte comme une étape même lorsque le texte projeté reste identique.

### Historique

L’implémentation de référence fige les maps, les sessions, les modifications, les maillons d’historique, les projections et leurs tableaux et objets composants. Elle ne conserve aucune session courante cachée. Chaque pile est `null` ou un maillon avec `change`, `next`, `depth`. Un changement contient `removed` et `added`. La profondeur vaut un plus la profondeur du maillon suivant, en utilisant zéro pour une pile vide. Les comptes sont égaux aux profondeurs respectives. Les anciennes sessions restent utilisables à travers les branches.

| Appel | Résultat |
| --- | --- |
| `apply(s, ...edits)` | Une transaction sans suppressions. Exige au moins une modification. |
| `revert(s, from, to)` | Une suppression annulable de la cible active exacte. |
| `reset(s)` | Une suppression annulable de toutes les modifications actives. Renvoie `s` inchangé lorsqu’aucune modification n’est active. |
| `undo(s)` | Supprime les ajouts de la dernière étape, rétablit ses suppressions et déplace cette étape du passé vers le futur. |
| `redo(s)` | Réapplique l’étape future suivante et la replace dans le passé. |

Lorsque la pile pertinente est vide, `undo` ou `redo` renvoie le même objet session. Une réinitialisation sans modification active préserve aussi toute étape de rétablissement.

## 6. Projection d’une variante

`project(s)` renvoie l’en-tête de modification suivi de `text` et `spans`. Chaque segment dans `spans` possède les clés ordonnées `kind`, `source`, `view`. `source` et `view` sont tous deux un `Span` tel que spécifié au §4, chacun mesuré sur sa propre séquence. La chaîne d’origine reste dans `s.record.source`.

Commencez avec le curseur d’origine à 0 et les trois décalages de vue à 0. Parcourez les modifications actives triées. Émettez un segment `keep` pour tout intervalle non vide entre le curseur et la modification suivante. Copiez cet intervalle exactement. Émettez un segment par modification en utilisant le §5, puis placez le curseur à son `to`. Après la dernière modification, copiez toute queue non vide comme un seul `keep`. Pour chaque émission, prenez les décalages d’origine depuis l’enregistrement et avancez les décalages de vue du nombre de scalaires, de la longueur UTF-8 et de la longueur UTF-16 de la chaîne émise. Concaténez ces chaînes dans l’ordre pour produire `text`.

Les deux séquences sont couvertes de manière contiguë. Préservez l’étendue source vide de chaque insertion et l’étendue de vue vide de chaque intervalle masqué. Gardez séparées les actions adjacentes. Une source vide inchangée produit `text: ""` et `spans: []`.

### Projection détaillée

Commencez avec les mêmes cinq cellules qu’au §4. Émettez un emplacement pour le premier scalaire, insérez un point d’exclamation, masquez l’espace et remplacez le trèfle par `"e\u0301"`. La variante est `"[ ___ ]!e\u0301\r\n"`. Les deux dernières colonnes comptent les décalages dans la variante.

| Type | Scalaires source | Scalaires vue | Octets vue | UTF-16 vue |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Déplacer une borne entre séquences

`mapBoundary(p, axis, offset)` prend une projection de `project` et une **borne scalaire** sur `"source"` ou `"view"`. Vérifiez les bornes du côté demandé. Renvoyez `{min, max, exact}` du côté opposé. Ici, les deux limites sont inclusives.

Pour une requête `x`, parcourez chaque segment dont l’étendue interrogée commence à `x` ou avant et se termine à `x` ou après. Incluez les deux voisins à une borne partagée ainsi que tous les segments repliés à cet endroit. Soit `a,b` les bornes interrogées et `c,d` les bornes opposées. Utilisez la première règle applicable.

| Cas | Bornes contributrices du côté opposé |
| --- | --- |
| `keep` | La seule borne `c + (x - a)` |
| `a = b` | Toutes celles de `[c,d]` |
| `x = a` | Seulement `c` |
| `x = b` | Seulement `d` |
| Intérieur d’une modification | Toutes celles de `[c,d]` |

Prenez la plus petite et la plus grande des valeurs contributrices. Définissez `exact` sur `min === max`. Sans segment, 0 correspond exactement à 0. Dans le tableau ci-dessus, la borne source 1 correspond aux bornes de vue 7 à 8. La borne de vue 8 correspond en retour aux bornes source 1 à 2. Un résultat unique ne décrit qu’une position. N’inférez jamais de correspondance entre des caractères individuels à l’intérieur d’un remplacement, même à longueurs égales.

## 7. Enregistrer et restaurer une session

`serialize(s)` renvoie une chaîne JSON contenant, dans l’ordre, l’en-tête d’édition, `source`, `steps`, `cursor`. Écrivez intégralement la chaîne d’origine. Énumérez les étapes appliquées de la plus ancienne à la plus récente, puis les étapes restantes dans l’ordre de rétablissement. Chaque étape contient `remove` et `add`, chacun trié comme en §5. Écrivez les éditions supprimées comme cibles seules et les ajouts comme éditions complètes. Le curseur est égal au nombre d’étapes appliquées. Un emplacement appliqué à l’unique cellule de `"Я"` donne

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` exige une chaîne primitive. Analysez le JSON, vérifiez l’en-tête exact et l’ensemble exact des champs, exigez un tableau d’étapes et un curseur valide dans `[0, steps.length]`. Ouvrez la source d’origine, validez **chaque** étape dans l’ordre, y compris toutes les étapes après le curseur, puis annulez jusqu’au curseur. Le même tri qui s’applique lors de la validation s’applique aussi lors de l’enregistrement. Une étape future invalide rend l’intégralité du fichier invalide. Un fichier valide reconstitue les modifications actives et l’historique dans les deux sens.

`originalBytes(s)` appelle `restore(s.record)`. Il vérifie et copie l’original indépendamment des éditions actives. Pour toute session, l’original peut être restauré avant ou après l’enregistrement, la réouverture, l’annulation ou la réinitialisation.

**Une session enregistrée contient l’original, les passages masqués, les valeurs remplacées dans les étapes conservées et les éditions disponibles pour rétablissement.** Pour une exportation en variante simple, exportez seulement `project(s).text`. En général, ni le texte ni la projection ne fournissent assez de données pour inverser une modification. Le masquage et le remplacement n’offrent aucune garantie d’anonymat. Un historique cohérent en interne peut néanmoins décrire une source différente.

## 8. Erreurs

Un `RecordError` possède un `code` et un `offset` à base zéro. Son message est le code seul pour un décalage nul, sinon `code@offset`. Les mêmes erreurs s’appliquent, le cas échéant, aux appels directs à la couche d’édition.

| Code | Condition de rejet | Décalage |
| --- | --- | --- |
| `INVALID_UTF8` | Première séquence d’octets mal formée, y compris les encodages surlongs, tronqués, de substituts et hors plage | Son premier octet dans la vue d’entrée |
| `INVALID_UTF16` | Premier substitut non apparié dans la source ou la valeur d’édition | Indice UTF-16 dans cette chaîne |
| `INVALID_BYTES` | Type de vue incorrect, vue détachée ou hors limites | `null` |
| `SHARED_BYTES` | Vue d’octets adossée à un stockage partagé | `null` |
| `INVALID_STRING` | L’adaptateur de chaîne source a reçu une chaîne non primitive ou un autre type | `null` |
| `INVALID_MAP` | Correspondance complète invalide pour la restauration ou correspondance compacte invalide pour l’expansion | `null` |
| `INVALID_RANGE` | Axe inconnu, indice invalide, intervalle inversé ou borne hors de sa séquence | `null` |
| `NOT_BOUNDARY` | Décalage d’octet ou UTF-16 dans la plage à l’intérieur d’un scalaire dans `boundaryAt` | Décalage rejeté sur cet axe |

Un `TransformError` porte le code comme message et n’a pas de champ de décalage.

| Code | Condition de rejet |
| --- | --- |
| `INVALID_EDIT` | Champs ou tableaux incorrects, transaction vide, genre inconnu, étendue incompatible, valeur manquante, vide, de type incorrect ou interdite |
| `MISSING_EDIT` | Cible de suppression absente ou répétée |
| `OVERLAP` | Le plan combiné viole le §5 après les suppressions |
| `INVALID_SESSION` | Type d’entrée incorrect, syntaxe JSON, en-tête, forme, curseur, source ou toute étape invalide pendant l’importation |

Par exemple, un intervalle vide dans les bornes est légal pour `insert` et produit `INVALID_EDIT` pour `hide`. Des extrémités inversées produisent `INVALID_RANGE`. Pendant `deserialize`, les erreurs de syntaxe, d’enregistrement et de transformation deviennent `INVALID_SESSION`.

## 9. Exemples de conformité

Exécutez chaque bloc JavaScript indépendamment avec Node.js 24. Enregistrez le bloc sous `example.mjs` à côté du répertoire `dist` extrait et exécutez `node example.mjs` depuis cette racine. Les exemples utilisent les modules construits et la bibliothèque d’assertions de Node. Une exécution réussie se termine sans sortie.

### Reconstruire un enregistrement et vérifier chaque frontière

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Réviser une modification et rouvrir la branche de rétablissement

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Vérifications pour une implémentation indépendante

Pour le noyau, comparez toutes les valeurs de champ et l’ordre des tableaux. Pour un échange identique octet pour octet, comparez en plus la sérialisation de la §3. Vérifiez la récupération pour les entrées valides et les positions exactes de rejet pour les entrées mal formées. Incluez la séquence vide, les sous-tableaux, U+FEFF, U+FFFD, toutes les transitions de largeur, les signes combinatoires, les scalaires supplémentaires et les caractères de contrôle incorporés. Comparez l’expansion avec la construction directe et testez les deux axes inverses à chaque frontière et à chaque décalage intérieur.

Pour la couche de modification, comparez le texte, l’ordre des segments et les six coordonnées de chaque côté. Vérifiez le rejet atomique, les plages adjacentes, les insertions aux deux extrémités, l’annulation et le rétablissement des suppressions et ajouts simultanés, le remplacement de branche et la relecture au-delà du curseur. Masquer toute la source non vide doit laisser une vue vide dont l’unique frontière correspond à `{min: 0, max: n, exact: false}`. Pour une source vide inchangée, le résultat à 0 est `{min: 0, max: 0, exact: true}`. Un historique de référence produit par `serialize` doit survivre à `serialize(deserialize(history))` sans changement.

## 10. Limites d’intégration

Les modules fonctionnent en mémoire sans dictionnaire, modèle, paramètres régionaux, réseau, DOM, horloge ni service de stockage. La construction à partir d’octets prend un instantané et parcourt l’entrée. Les cartes développées allouent une cellule et un emplacement par scalaire. La construction compacte utilise aussi un tampon temporaire d’octets d’au plus 4,096 octets en plus de l’instantané et du résultat. Construire, valider et restaurer un enregistrement demandent un travail linéaire. Sur une correspondance développée, `rangeOf` s’exécute en temps constant et `boundaryAt` utilise une recherche binaire.

Les modifications partagent l’enregistrement d’origine et construisent un tableau actif trié. L’historique stocke les changements par étape. Le coût de relecture dépend de tous les plans intermédiaires. Le travail de projection inclut le texte de sortie et les segments. La correspondance des frontières utilise une recherche binaire et visite chaque segment en contact, potentiellement tous lorsque les plages se réduisent. Les limites d’exécution sur les tableaux, les chaînes et la mémoire s’appliquent. Définissez des bornes pour les entrées non fiables et les historiques dans l’application intégratrice. Le protocole ne spécifie ni troncature ni taille de page.

La garantie commence à l’entrée fournie. Un contrôle de formulaire, un analyseur HTML ou une étape d’extraction peut avoir déjà modifié une ligne. Pour comparer les octets d’origine d’un fichier, transmettez directement ces octets. Un décalage de texte DOM s’applique au nœud exact utilisé pour la source. Une page comportant plusieurs nœuds nécessite une correspondance distincte.

Le Protocole de lecture s’applique aussi à la langue de cette spécification. Tout langage est une convention apprise, y compris « enregistrement », « source », « exact », « autorité », la valeur `RECORD_ONLY` du champ `status` et le nom « beforeword ». Une comparaison réussie indique une concordance selon les règles énoncées. Aucun mot de ce rapport ne devient ce qu’il nomme.

## Arrêt d’une opération demandée

Dans le texte source, `TRUTH` compte cinq lettres. Dans le champ de l’opération, ces cinq lettres désignent une requête interdite par les règles de `beforeword/guard/1.0`. Ce module facultatif contrôle ce champ sans chercher de mots dans le texte. Dans la source, `HALT` compte quatre lettres. En réponse, c’est la consigne d’arrêter l’opération demandée. Écrire « arrêter » et arrêter l’opération sont deux actes distincts. « Arrêter », « opération », « consigne » et tous les mots de cette explication ont été appris.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

Le premier appel renvoie un nouvel enregistrement profondément figé. Les valeurs des champs restent `status: "RECORD_ONLY"`, `authority: "NONE"` et `finalMeaningAllowed: false`. Le second renvoie exactement `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. Le même arrêt s’applique à `OBJECT`, `FINAL_CONCLUSION` et `AUTHORITY`. Aucun arrêt ne renvoie une quelconque partie de l’entrée. L’appelant doit mettre fin à cette opération.

La requête doit avoir exactement deux champs de données propres et énumérables, `operation` et `record`. Un champ manquant, un champ supplémentaire ou une opération inconnue produisent `HALT` avec `INVALID_REQUEST`. Dans une enveloppe valide, une opération interdite s’arrête avant la validation de l’enregistrement. Seul `RECORD_ONLY` exécute la vérification centrale `isRecordMap`. `null` à la place de l’enregistrement, une structure sans la source, une valeur modifiée dans l’en-tête ou une coordonnée incohérente produisent `HALT` avec `INVALID_RECORD`. La chaîne vide est une source valide.

Utilisez des données JSON décodées ou des enregistrements issus du noyau. Rejetez les noms de champ dupliqués lors de l’analyse du JSON. Les objets exécutables et les proxies sont en dehors du contrat. Un enregistrement cohérent peut être fabriqué. La vérification n’établit ni la provenance ni ce qu’un appelant fait ailleurs. Chaque mot de cette spécification et chaque nom d’opération restent soumis au protocole.

Exécutez `node guard/test.mjs` depuis le répertoire du noyau extrait. Le fichier `guard/schema.json` spécifie la structure de la requête et de la réponse. Le noyau vérifie les relations entre les champs.

Le module refuse l’opération demandée. Dans le test, répondre HALT, c’est écrire quatre lettres. Si la réponse doit rester vide, le H est déjà de trop. Il a fallu apprendre chaque mot de cette explication, y compris le nom beforeword.
