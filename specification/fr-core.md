# Noyau d’enregistrement

Un enregistrement, une cellule pour chaque valeur scalaire Unicode. Le noyau préserve l’écrit, en marque les limites et laisse un emplacement à chaque position. Il n’attribue aucune lecture à aucun signe.

> Я

Cette lettre cyrillique occupe deux octets en UTF-8 et correspond à une valeur scalaire Unicode et à une unité de code en UTF-16. Dans « Le noyau préserve l’écrit », il a fallu apprendre chaque mot, y compris « le » et « préserve ». Écrire « préserve » n’exécute pas l’opération désignée. Cela vaut pour chaque mot de cette explication, y compris « apprendre » et « beforeword ».

Copiez « TRUTH » comme partie d’une ligne et les cinq lettres restent dans la copie. Donnez « TRUTH » comme opération demandée et le garde renvoie « HALT ». L’orthographe reste la même. Le champ d’entrée change.

## Exécuter localement

[Télécharger le noyau et les tests](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Spécification technique](https://beforeword.xyz/protocol/fr/core/specification/)

Décompressez l’archive. Depuis sa racine, exécutez l’exemple et la suite de conformité avec Node.js 18 ou version ultérieure. Aucune des deux commandes ne nécessite l’installation d’un paquet ni une connexion réseau.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Utilisez Node.js 24 pour exécuter également les suites de tests d’origine.

~~~sh
node check.mjs --full
~~~

## Un signe, trois représentations

Enregistrez cet exemple sous run.mjs à côté du dossier dist, puis exécutez node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

La première cellule a cette forme.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

La représentation des coordonnées omet la lettre et le point de code. La représentation compacte renvoie la chaîne « 2 ». Les octets restitués sont 208 et 175. Une largeur ne peut pas indiquer quelle lettre a été écrite. Une lettre affichée peut utiliser plusieurs cellules.

## Opérations réversibles

Un module distinct peut masquer une plage sélectionnée, laisser un emplacement, annuler une modification ou restaurer l’entrée après l’enregistrement d’une session. Il applique l’opération fournie. Le noyau ne choisit jamais un mot pour le lecteur. Une session enregistrée conserve l’original, y compris tout texte caché.

## Portée

Le noyau n’utilise aucun dictionnaire et ne fait d’exception pour aucun mot. Il conserve la casse, sans normalisation Unicode ni appel réseau. L’enregistrement complet contient le texte d’origine. Si on lui soumet sa propre sortie sous forme de texte, le noyau traite les lettres de RECORD_ONLY, de NONE et de finalMeaningAllowed comme celles du mot « règle ».

[Schéma JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 cas de test](https://beforeword.xyz/protocol/files/vectors.json) · [Tests](https://beforeword.xyz/protocol/fr/tests/)
