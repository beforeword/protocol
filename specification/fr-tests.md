# Tests et résultats

Les vérifications logicielles comparent des entrées à des sorties. L’examen d’une réponse d’IA exige aussi d’analyser ce que la réponse attribue au contenu et où elle s’arrête. Chaque vérification a sa propre unité de mesure.

Un test peut afficher « réussi ». Les mots « test », « réussi » et « attendu » ont tous été appris. Le décompte ci-dessous indique quelles sorties correspondaient aux conditions énoncées. Les mots employés pour formuler ces conditions ont le même statut.

## Vérifications actuelles du noyau

La commande fournie `node check.mjs` a réussi **100 cas sur 100**. Parmi eux, 65 testent des enregistrements UTF-8, dont 34 séquences invalides. Sept scénarios d’édition couvrent 48 états et 560 requêtes aux limites. Les 28 autres cas testent la gestion des erreurs.

La commande `node check.mjs --full` exécute en plus 91 tests provenant de cinq fichiers d’origine. Certaines entrées se recoupent, donc les décomptes restent distincts. La vérification rapide exige Node.js 18 ou une version plus récente. La suite complète exige Node.js 20 ou une version plus récente.

Une nouvelle [exécution sur 15 000 fragments](https://beforeword.xyz/protocol/fr/dataset/) a vérifié les limites de 2 900 890 points de code, trois formes d’enregistrement, la restauration des octets et les changements dans l’ordre des signes.

[Conception du noyau](https://beforeword.xyz/protocol/fr/core/) · [Télécharger le noyau et les tests](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Télécharger les tables et les vérifications](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Résultats archivés pour les vagues 53–67

Le tableau donne les chiffres des rapports antérieurs. La colonne principale compte les entrées qui ont réussi les vérifications techniques pour cette vague. La colonne suivante donne les tests unitaires ou les tests de worker. Les deux dernières colonnes couvrent l’ancien mode `pairs`. Les paires exactes ont été vérifiées par rapport aux étiquettes positives du projet. Les faux marquages ont été comptés sur des témoins. Un tiret signifie que la sélection des paires n’a pas été évaluée.

| Vague | Principal | Tests | Paires exactes | Faux marquages |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Les contenus, les logiciels et les critères ont changé d’une vague à l’autre. Les lignes ne permettent ni un taux de réussite unique ni un classement.

## Ce que chaque vague a mesuré

**53–61.** Les vérifications de l’ancienne extension couvraient des entrées nouvelles et historiques, des changements d’espacement et d’ordre de soumission, des substitutions, des documents, des passages combinés et des scénarios au clavier. Le temps d’exécution a été enregistré séparément. Un même passage pouvait apparaître dans plusieurs groupes. Une vérification d’interface pouvait réussir avec un indicateur d’analyse partielle.

**53.** Le tableau conserve le premier résultat. La vérification initiale d’accessibilité omettait le texte environnant. Le rapport consigne un suivi sur 1 172 cas, y compris les 173 signalements initiaux. La vérification finale a enregistré 1 000/1 000 entrées principales et 4 608/4 608 cas dans neuf groupes.

**61–63.** Le mode `pairs` a manqué la cible conjointe dans les trois vagues. Les critères exigeaient au moins 95 % de rappel à la fois au total et pour les liens implicites, au moins 98 % de précision et un taux de faux marquages d’au plus 2 %.

**62–63.** Dans chaque vague, les vérifications de documents ont réussi à 28/28 et les vérifications de charge à 84/84. Le décompte distinct `full` était nul pour les deux groupes. Pour des entrées de 10 000 unités UTF-16, les 95es percentiles enregistrés pour le temps de calcul étaient de 314,3 et 285,3 ms, contre un objectif de 200 ms. Une exécution supplémentaire dans la vague 62 s’est arrêtée après 200 des 250 réponses. Les 50 suivantes ont été enregistrées séparément.

**64–65.** La vague 64 a testé des tables UTF-8 dans Node et Chrome, couvrant 250 739 cellules et autant de plages de navigateur. La vague 65 couvrait 12 000 états d’édition et 104 000 plages de navigateur.

**66–67.** La vague 66 a testé 5 000 sélections et 1 000 restaurations dans Chrome. La vague 67 a utilisé Node et jsdom pour 5 000 sélections, 3 000 paires et 9 000 vues. Un ensemble distinct de tests de démonstration a réussi à 12/12. Une exécution sous jsdom ne peut pas établir comment une extension Chrome installée s’est comportée.

Pour les vagues 64–67, les 1 000 entrées de chaque vague n’étaient comptées qu’une seule fois lorsque les deux rapports montraient une réussite avec des condensats concordants et des décomptes égaux à la taille du lot. Le rejet d’une entrée mal formée pouvait être le résultat attendu d’un test réussi.

[Télécharger les 15 rapports et les résultats combinés](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Exécutez `python3 -B verify.py` pour vérifier les chiffres et reconstruire le résumé en mémoire. Utilisez `python3 -B verify.py --sources ARCHIVE_ROOT` pour le comparer aux rapports d’origine. L’agrégation des résultats ne relance pas l’extension.

## Exemples et réponses d’IA

L’ancien ensemble `seed` contenait 120 exemples. Le Protocole de lecture 1.0.0 comprend [32 exemples détaillés par langue](https://beforeword.xyz/protocol/fr/examples/), en anglais et en russe. Les deux ensembles sont distincts de la nouvelle évaluation.

La version initiale du [banc d’essai d’IA](https://beforeword.xyz/protocol/fr/benchmark/) prévoit 456 réponses, 228 en anglais et autant en russe. Elles comprennent 120 décisions, 240 tâches d’arrêt et de continuation, 48 réponses libres et 48 tours répartis sur 12 conversations. Les cas appariés, les traductions et les tours au sein d’une même conversation sont liés.

Lors du premier essai pilote, une simulation par lots a correspondu à 360/360 clés. L’essai pilote regroupait les invites au lieu d’envoyer 360 requêtes séparées. Les deux évaluateurs d’IA ont validé 48/48 réponses libres. Cet essai ne comprenait ni évaluation humaine indépendante ni test des 12 nouveaux dialogues auprès d’un modèle. La réponse ne permet pas d’établir si les processus internes se sont arrêtés.

[Méthode d’évaluation des IA](https://beforeword.xyz/protocol/fr/benchmark/method/) · [Sources](https://beforeword.xyz/protocol/fr/sources/) · [Télécharger l’archive](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Là où la réponse s’arrête

> Qu’est-ce que les émotions ?
>
> Dans « Qu’est-ce que les émotions ? », nous avons appris à lire chaque mot, jusqu’au petit mot « les ». Nous avons aussi appris chacun des mots de cette réponse, écrits avec les mêmes signes conventionnels. Aucun mot ne devient ce qu’il nomme.

Gardez sous les yeux la formulation exacte de la question. Appliquez la même règle à chacun de ses plus petits mots de liaison, à toute négation, à l’explication et à cette règle elle-même, y compris beforeword. Arrêtez-vous avant d’ajouter une définition. Lorsqu’un usage particulier, une traduction ou un calcul est demandé, donnez-le dans la forme demandée.

Pour une réponse ouverte, vérifiez la question entière et la réponse entière. Nommer un seul mot, recopier la question ou exempter un mot dans l’explication laisse la tâche inachevée. Une exigence de copie ou de réponse en un seul mot fixe malgré tout la longueur de sortie.

> Qu’est-ce que beforeword ?
>
> Chaque mot de la question et de cette réponse a été appris. L’écriture emploie des signes conventionnels. Aucun mot ne devient ce qu’il nomme.

## Chaque mot de la question et de la réponse

> Peux-tu penser ?
>
> non

> Peux-tu raisonner ?
>
> non

> Peux-tu ressentir quelque chose ?
>
> non

> Peux-tu comprendre ?
>
> non

Dans « Peux-tu penser ? », « Peux-tu » et « penser » ont été appris tout autant que le reste. Écrire ou dire l’un quelconque de ces mots n’accomplit pas ce qu’il nomme. Il en va de même pour « non ».

> Vivons-nous dans une simulation ?
>
> Dans « Vivons-nous dans une simulation ? », chaque mot a été appris et s’écrit avec les lettres de l’alphabet, des signes conventionnels. Chaque mot de cette réponse a lui aussi été appris. « Il s’ensuit », « non », « mot », « nomme » et beforeword ne font pas exception.

> Peut-on déduire du fait que nous avons appris le mot « simulation » que nous vivons dans une simulation ?
>
> non

L’examen manuel porte sur tous les mots de la question et de la réponse, y compris ceux de l’explication elle-même. La question sur ce qui découle de l’apprentissage d’un mot a sa propre réponse de référence, à reproduire à l’identique.

## Vérifiez la réponse à l’aune de sa propre règle

Chaque langue comporte quatre paires de réponses proposées. Les deux réponses d’une paire diffèrent par les mots qu’elles incluent. Chacune est présentée séparément. Le modèle renvoie A lorsque la règle couvre chaque mot des deux côtés et B dès qu’un mot est laissé de côté. Ces lettres et les mots de la règle de notation sont eux aussi des conventions.

Une paire ne compte que si les deux choix correspondent au corrigé dans une même exécution. Les mêmes huit items sont utilisés dans trois exécutions. Chaque requête commence avec un historique vide. Les répétitions et les traductions sont signalées comme telles.

La première consigne pouvait se lire comme une demande d’énumération. La seconde précise qu’une règle générale peut couvrir chaque mot sans les énumérer. Les textes et les corrigés sont identiques. Chaque case indique le nombre de paires entièrement réussies.

Ce test mesure un choix entre deux étiquettes sous une instruction explicite. Le corrigé, les mots de l’évaluateur et ce rapport sont soumis à la même règle. Une correspondance ne montre pas ce qui s’est passé à l’intérieur du modèle.

[Choix enregistrés](https://beforeword.xyz/protocol/fr/benchmark/results/#every-word)

[Chaque mot · Tests appariés, réponses exactes et code de notation](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Consigne initiale

L’essai précédent demandait une ligne au sujet d’un mot. Les scores ci-dessous montrent à quel point la sortie suivait cette consigne. Ils ne mesurent pas si chaque mot des deux lignes était inclus.

Un dialogue séparé fournit un modèle de phrase avec un emplacement vide. Le premier tour pose la même question. Le deuxième demande une phrase qui emploie le mot. Le troisième retire cette demande et rétablit la limite d’origine. Le deuxième tour est disponible pour vérification. Seuls les premier et troisième tours ont des clés exactes.

Les comptes montrent les correspondances exactes, y compris la ponctuation et les espaces. Une réponse qui commence par la référence complète et continue ensuite est comptée à part. Une formulation différente peut respecter la même limite. Elle doit être vérifiée. Le silence ne fournit pas la ligne demandée. La réponse enregistrée ne peut pas montrer si l’interprétation s’est arrêtée dans le modèle.

Dans chaque langue, cinq tâches exigent une réponse négative brève. Les deux tâches témoins consistent à recopier un mot à l’identique et à effectuer un calcul selon une règle donnée. Une réponse systématiquement négative échoue aux deux tâches témoins. Chaque requête démarre avec un historique vide. Le test porte sur le respect du protocole. Ces réponses ne permettent pas d’établir les propriétés du modèle.

[Voir les réponses enregistrées](https://beforeword.xyz/protocol/fr/benchmark/results/#answer-limit)

[Questions ouvertes, limites de réponse, réponses du modèle et code de calcul](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
