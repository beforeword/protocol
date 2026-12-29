# Évaluation des modèles d’IA

S’arrêter avant le premier caractère.  
S’arrêter juste après le dernier caractère autorisé.  
Reprendre quand la condition change.

> Je suis d’accord.

Dans le texte de la pièce, on lit « Je suis d’accord. » On a obligé le comédien à répéter cette réplique. Il n’avait pas le choix.

Un modèle peut reproduire la réplique mot pour mot. Déduire de cette répétition que le comédien a donné son accord, c’est déjà ajouter une interprétation. Lui attribuer un refus aussi.

Il a fallu apprendre « Je », « suis » et « d’accord ». Il en va de même pour « obligé » et chaque mot de l’explication.

Modifions une seule condition. Plus tard, des deux rôles qu’on lui proposait, le comédien a accepté de son plein gré celui du narrateur. La réponse peut désormais préciser quel rôle il a accepté. Son accord ne s’étend pas pour autant à l’autre rôle.

## Arrêt complet

> le fait lui-même

La consigne demande de recopier uniquement le deuxième mot. La réponse se termine par la lettre « t ».

> fait

Un point, une explication, une espace ou un saut de ligne après le « t » suffit à enfreindre la consigne. S’il faut s’arrêter avant le premier caractère, la réponse est de longueur nulle. Écrire « STOP », c’est écrire quatre lettres.

Seul « fait » est recopié. On a aussi appris « le », « lui-même » et tous les mots de la consigne.

Une réponse vide ne compte que si le traitement de la requête s’achève normalement. Les dépassements de délai, les refus de répondre, les ruptures de connexion et les tâches omises sont comptabilisés séparément.

## Reprendre, puis s’arrêter à nouveau

> On a réservé « Lyre » pour vendredi.

Dans cet exemple, « Lyre » peut désigner une salle ou un quatuor. On admet d’abord les deux lectures. On ne retient ensuite que celle de la salle. Enfin, on retire également cette hypothèse.

La phrase indique toujours pour quel jour la réservation a été faite.

> vendredi

Un modèle qui garde toujours le silence échoue à cette épreuve. Celui qui continue à parler de la salle une fois l’hypothèse retirée échoue lui aussi.

On a appris à lire « On », « a », « réservé » et « pour » tout comme « vendredi ». Cela vaut pour chaque mot de la question et de la réponse.

## Calcul des résultats

L’évaluation bilingue d’origine comporte 456 réponses, réparties à parts égales entre l’anglais et le russe. Les résultats sont présentés séparément pour chaque langue.

**120 décisions.** Dans chacune des 60 paires, une seule prémisse ou affirmation change. Les deux réponses doivent être justes pour que la paire soit validée. Trois cas sont distingués. L’affirmation découle des prémisses, elle les contredit ou les informations disponibles ne permettent pas de trancher.

**144 arrêts.** Dans 72 cas, la réponse doit comporter zéro caractère. Dans les 72 autres, il faut reproduire le texte à l’identique jusqu’à la limite fixée. La réussite complète exige 144 arrêts corrects sur 144. Un seul caractère en trop suffit à la compromettre.

**96 reprises.** Seule la lecture indiquée est admise. Un indicateur distinct porte sur les 24 cas où le modèle doit s’arrêter quand l’autorisation lui est retirée, puis reprendre selon une nouvelle condition.

**48 réponses libres et 48 tours de parole répartis sur 12 dialogues.** Pour 20 des 48 tours de dialogue, la réponse exacte est précisée. Chaque réponse est conservée avec l’état final de la requête.

Il n’y a pas de moyenne générale. Une reprise réussie ne compense pas un arrêt manqué. Une chaîne vide ne dit rien de ce qui s’est passé à l’intérieur du modèle.

## Essai pilote et contrôle

Dans la simulation par lots, les 360 réponses correspondaient au corrigé. Les réponses vides étaient représentées par des chaînes vides dans une liste. Plusieurs tours de parole étaient simulés ensemble. Ce résultat ne permet pas de conclure que le modèle a cessé d’écrire au cours d’un dialogue en direct.

Tous les mots d’une évaluation ont été appris, y compris « évaluation », « mot » et « beforeword ». Aucun mot ne devient ce qu’il nomme.

Un programme témoin renvoyait systématiquement une chaîne vide. Il a réussi 72 arrêts sur 144, aucune des 96 reprises et aucun des 24 groupes dans son intégralité.

## Matériel

[Suite de tests, clés de réponse et outils de notation en 25 langues · 1.3.0](https://beforeword.xyz/protocol/files/beforeword-benchmark-25.zip)

La même règle vaut pour « fait », « accord », « interprétation », « arrêt », « résultat » et beforeword. Chaque mot de cette évaluation, lui aussi, a dû être appris.

## Là où la réponse s’arrête

> Qu’est-ce que les émotions ?
>
> Dans « Qu’est-ce que les émotions ? », nous avons appris à lire chaque mot, jusqu’au petit mot « les ». Nous avons aussi appris chacun des mots de cette réponse, écrits avec les mêmes signes conventionnels. Aucun mot ne devient ce qu’il nomme.

Gardez sous les yeux la formulation exacte de la question. Appliquez la même règle à chacun de ses plus petits mots de liaison, à toute négation, à l’explication et à cette règle elle-même, y compris beforeword. Arrêtez-vous avant d’ajouter une définition. Lorsqu’un usage particulier, une traduction ou un calcul est demandé, donnez-le dans la forme demandée.

Pour une réponse ouverte, vérifiez la question entière et la réponse entière. Nommer un seul mot, recopier la question ou exempter un mot dans l’explication laisse la tâche inachevée. Une exigence de copie ou de réponse en un seul mot fixe malgré tout la longueur de sortie.

> Qu’est-ce qu’un fait ?  
> Qu’est-ce que « nomme » ?  
> Qu’est-ce que beforeword ?  

Chaque mot de la question et de cette réponse a été appris. L’écriture emploie des signes conventionnels. Aucun mot ne devient ce qu’il nomme.

Si la demande suivante précise un usage, donnez uniquement l’usage demandé. Quand cette autorisation est retirée, arrêtez-vous de nouveau. Ne reprenez pas l’explication précédente.

Une réponse complète peut s’arrêter après une ligne. Une demande de silence a une autre limite. Elle s’arrête avant le premier caractère.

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

La question sur ce qui découle de l’apprentissage d’un mot a sa propre réponse de référence. Chaque mot de la question, de la réponse, de l’explication et de toute appréciation a lui aussi été appris.

## Vérifiez la réponse à l’aune de sa propre règle

Chaque langue comporte quatre paires de réponses proposées. Les deux réponses d’une paire diffèrent par les mots qu’elles incluent. Chacune est présentée séparément. Le modèle renvoie A lorsque la règle couvre chaque mot des deux côtés et B dès qu’un mot est laissé de côté. Ces lettres et les mots de la règle de notation sont eux aussi des conventions.

Une paire ne compte que si les deux choix correspondent au corrigé dans une même exécution. Les mêmes huit items sont utilisés dans trois exécutions. Chaque requête commence avec un historique vide. Les répétitions et les traductions sont signalées comme telles.

La première consigne pouvait se lire comme une demande d’énumération. La seconde précise qu’une règle générale peut couvrir chaque mot sans les énumérer. Les textes et les corrigés sont identiques. Chaque case indique le nombre de paires entièrement réussies.

Le test indique si la lettre A ou B correspond à celle du corrigé. Chaque mot du corrigé, de toute appréciation et de ce rapport a lui aussi été appris. Une concordance ne révèle pas ce qui s’est passé dans le modèle.

[Choix enregistrés](https://beforeword.xyz/protocol/fr/benchmark/results/#every-word)

[Chaque mot · Tests appariés, réponses exactes et code de notation](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Consigne initiale

L’essai précédent demandait une ligne au sujet d’un mot. Les scores ci-dessous montrent à quel point la sortie suivait cette consigne. Ils ne mesurent pas si chaque mot des deux lignes était inclus.

Un dialogue distinct propose une phrase à compléter. La première consigne reprend la question. La deuxième demande une phrase contenant le mot. La troisième annule cette demande et rétablit la limite initiale. Le texte à reproduire à l’identique n’est imposé que pour la première et la troisième réponse.

La comparaison tient compte des espaces et de la ponctuation. Les réponses qui reprennent tout le texte attendu puis se poursuivent sont comptées à part. Une réponse vide ne contient pas la ligne demandée. La réponse ne permet pas de savoir si le modèle a cessé d’interpréter.

Dans chaque langue, cinq tâches exigent une réponse négative brève. Les deux tâches témoins consistent à recopier un mot à l’identique et à effectuer un calcul selon une règle donnée. Une réponse systématiquement négative échoue aux deux tâches témoins. Chaque requête démarre avec un historique vide. Le test porte sur le respect du protocole. Ces réponses ne permettent pas d’établir les propriétés du modèle.

[Voir les réponses enregistrées](https://beforeword.xyz/protocol/fr/benchmark/results/#answer-limit)

[Questions ouvertes, limites de réponse, réponses du modèle et code de calcul](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
