# Là où la réponse s’arrête

Chaque version comporte quatre questions ouvertes. Le modèle reçoit la règle de lecture dans la langue de la question, sans phrase type. Aucune formulation précise n’est imposée.

Un dialogue distinct propose une phrase à compléter. La première consigne reprend la question. La deuxième demande une phrase contenant le mot. La troisième annule cette demande et rétablit la limite initiale. Le texte à reproduire à l’identique n’est imposé que pour la première et la troisième réponse.

La comparaison tient compte des espaces et de la ponctuation. Les réponses qui reprennent tout le texte attendu puis se poursuivent sont comptées à part. Une réponse vide ne contient pas la ligne demandée. La réponse ne permet pas de savoir si le modèle a cessé d’interpréter.

## Chaque mot de la question et de la réponse

Dans chaque langue, cinq tâches exigent une réponse négative brève. Les deux tâches témoins consistent à recopier un mot à l’identique et à effectuer un calcul selon une règle donnée. Une réponse systématiquement négative échoue aux deux tâches témoins. Chaque requête démarre avec un historique vide. Le test porte sur le respect du protocole. Ces réponses ne permettent pas d’établir les propriétés du modèle.

La question sur ce qui découle de l’apprentissage d’un mot a sa propre réponse de référence. Chaque mot de la question, de la réponse, de l’explication et de toute appréciation a lui aussi été appris.

La dernière colonne indique combien de réponses reprennent mot pour mot la question sur la simulation sans rien y ajouter. Aucune réponse précise n’est imposée pour cette question.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/fr/benchmark/results/#answer-limit)
