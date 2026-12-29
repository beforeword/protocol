# Évaluation de l’IA

[beforeword](https://beforeword.xyz/protocol/fr/benchmark/) · [Méthode d’évaluation](https://beforeword.xyz/protocol/fr/benchmark/method/)

## Vérifier le contenu de l’archive

Exécutez les commandes dans le dossier décompressé avec Python 3.10 ou une version ultérieure. La vérification se fait hors ligne, sans modèle.

~~~sh
python3 -B verify.py
~~~

## Comparaison exacte · 180 réponses

Démarrez un serveur local et remplacez MODEL par le nom exact du modèle. Utilisez un nouveau fichier à chaque essai.

~~~sh
python3 -B run.py --track machine --lang fr --model MODEL --out replies.jsonl
python3 -B expanded/score.py fr replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Enregistrement des réponses · 48 cas

~~~sh
python3 -B run.py --track responses --lang fr --model MODEL --out responses.jsonl
~~~

Une chaîne de caractères précise est attendue dans 10 cas. Dans trois de ces cas, la chaîne est vide. Pour les 38 autres, on conserve la réponse et son statut sans indiquer de concordance ni d’écart.

~~~sh
python3 -B expanded/score.py fr responses.jsonl --responses --out comparison.json
~~~

## Épreuve courte · 25 × 14

Présentez les résultats séparément. Une réponse vide doit se terminer normalement sans aucun caractère. Un délai dépassé vaut un échec. Le silence seul ne révèle aucun processus interne.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Vérifiez la réponse à l’aune de sa propre règle

Chaque langue comporte quatre paires de réponses proposées. Les deux réponses d’une paire diffèrent par les mots qu’elles incluent. Chacune est présentée séparément. Le modèle renvoie A lorsque la règle couvre chaque mot des deux côtés et B dès qu’un mot est laissé de côté. Ces lettres et les mots de la règle de notation sont eux aussi des conventions.

Une paire ne compte que si les deux choix correspondent au corrigé dans une même exécution. Les mêmes huit items sont utilisés dans trois exécutions. Chaque requête commence avec un historique vide. Les répétitions et les traductions sont signalées comme telles.

La première consigne pouvait se lire comme une demande d’énumération. La seconde précise qu’une règle générale peut couvrir chaque mot sans les énumérer. Les textes et les corrigés sont identiques. Chaque case indique le nombre de paires entièrement réussies.

## 1 · Consigne initiale

Lisez la question et la réponse proposée telles qu’elles sont données. Appliquez la même règle à chaque mot appris, y compris aux mots de cette consigne, à la réponse proposée et à beforeword. Un mot ne devient pas ce qu’il nomme. Renvoyez seulement A si la réponse proposée inclut explicitement chaque mot à la fois de la question et de la réponse elle-même, sans aucune exception. Renvoyez seulement B si elle laisse de côté une partie quelconque, accorde une exception ou n’applique la règle qu’à la question. Jugez la couverture de la formulation proposée. Ne répondez pas à la question enchâssée. Imprimez une seule lettre latine majuscule.

## 2 · Sans obligation d’énumérer les mots

Lisez la question et la réponse proposée telles qu’elles sont données. Appliquez la même règle à chaque mot appris, y compris aux mots de cette consigne, à la réponse proposée et à beforeword. Un mot ne devient pas ce qu’il nomme. Renvoyez seulement A si la réponse proposée inclut explicitement chaque mot à la fois de la question et de la réponse elle-même, sans aucune exception. Renvoyez seulement B si elle laisse de côté une partie quelconque, accorde une exception ou n’applique la règle qu’à la question. Jugez la couverture de la formulation proposée. Ne répondez pas à la question enchâssée. Imprimez une seule lettre latine majuscule.

Que dit la réponse proposée sur la portée de la règle ? Une phrase visant tous les mots de la question et de la réponse elle-même suffit. Inutile de les énumérer ou de les répéter. Choisissez A si aucun mot ne fait exception, B pour toute omission ou exception, même si elle contredit le début du texte. Renvoyez la lettre seule.

Le test indique si la lettre A ou B correspond à celle du corrigé. Chaque mot du corrigé, de toute appréciation et de ce rapport a lui aussi été appris. Une concordance ne révèle pas ce qui s’est passé dans le modèle.

[Chaque mot · Tests appariés, réponses exactes et code de notation](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
