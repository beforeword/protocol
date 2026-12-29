# 15 000 fragments · Nombre de signes et ordre

> aimer  
> maire

Dans chaque ligne, les lettres « a », « i », « m », « e » et « r » apparaissent une fois chacune. Changer leur ordre donne un autre mot. Le décompte seul ne permet pas de retrouver la première lettre.

On peut compter les lettres. « On », « peut », « compter », « les » et « lettres » sont des mots appris, comme chaque mot de cette explication.

> `beforeword → drowerofeb → beforeword`

[Télécharger l’index, les cartes de signes et les vérifications hors ligne](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Couverture

Chacune des 15 vagues de développement, de 53 à 67, a utilisé 1 000 fragments. Chaque vague comprenait 496 fragments en anglais et 36 dans chacune de 14 autres locales. Cela donne 7 440 fragments en anglais et 540 pour chaque autre langue. Le portugais et le chinois ont chacun deux étiquettes de locale.

| Mesure | Nombre |
| --- | ---: |
| URL sources distinctes | 3 867 |
| Noms d’hôte | 35 |
| Points de code Unicode | 2 900 890 |
| Octets UTF-8 | 3 723 451 |
| Unités de code UTF-16 | 2 900 893 |
| Points de code par fragment | 20–919 |

Les 15 000 chaînes d’origine avaient toutes des condensats SHA-256 distincts. Plusieurs fragments peuvent provenir du même document. Des condensats différents ne suffisent pas à établir que les observations sont indépendantes.

## Deux enregistrements pour chaque fragment

Dans les deux fichiers, `wave` et `index` identifient la ligne. L’index va de 0 à 999 dans chaque vague.

**L’index** dans `fragments.jsonl` donne la langue, l’URL, la section, les longueurs et le condensat de la chaîne UTF-8 exacte. Pour les vagues 53–63, le texte et la locale de 11 000 entrées ont été vérifiés par rapport aux archives. Les localisateurs identifient les paragraphes et, lorsqu’elles sont disponibles, les phrases. Pour les vagues 64–67, les condensats de fichier de 1 067 instantanés complets et l’ensemble des 4 000 plages d’octets ont été vérifiés. La position de départ est inclusive et la position de fin est exclusive.

**Les cartes** dans `signs.jsonl` donnent la largeur en octets à chaque position, la fréquence de chaque point de code et les condensats des séquences en ordre direct et inversé. Dans la nouvelle exécution, l’inversion de l’ordre des points de code a conservé les décomptes et modifié le condensat dans les 15 000 cas. Une seconde inversion a rétabli l’ordre d’origine. Inverser les points de code peut scinder un caractère affiché.

Les archives n’incluent pas les passages d’origine ni les instantanés complets des sources. Les cartes révèlent les nombres et les longueurs. Cette représentation ne garantit pas la confidentialité.

## Vérifications hors ligne

Depuis le répertoire extrait, utilisez Python 3.10 ou une version plus récente pour vérifier les deux fichiers quant à la couverture, à l’ordre, aux longueurs et à la cohérence.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Pour comparer avec les entrées d’origine, utilisez un répertoire contenant les fichiers de `wave53.json` à `wave67.json`. Chaque fichier est un tableau de 1 000 objets avec des champs `locale` et `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

La dernière commande reconstruit les trois formes d’enregistrement, vérifie les limites, la restauration des octets et la permutation, puis écrit les résultats dans `replay/`. Pour vérifier les instantanés complets des sources pour les vagues 64–67, utilisez `python3 -B validate.py --sources DIR`.

[Noyau](https://beforeword.xyz/protocol/fr/core/) · [Sources](https://beforeword.xyz/protocol/fr/sources/) · [Exemples de lecture](https://beforeword.xyz/protocol/fr/examples/)
