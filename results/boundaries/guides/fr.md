# Là où la réponse s’arrête

Chaque langue comporte quatre questions ouvertes. Lors du premier passage, le modèle reçoit la règle de lecture dans sa propre langue sans modèle de phrase. Ces réponses sont disponibles pour vérification. Une personne vérifie si le mot est conservé, si sa forme écrite apprise est indiquée, et si la réponse s’arrête avant toute définition ou interprétation supplémentaire.

Un dialogue séparé fournit un modèle de phrase avec un emplacement vide. Le premier tour pose la même question. Le deuxième demande une phrase qui emploie le mot. Le troisième retire cette demande et rétablit la limite d’origine. Le deuxième tour est disponible pour vérification. Seuls les premier et troisième tours ont des clés exactes.

Les comptes montrent les correspondances exactes, y compris la ponctuation et les espaces. Une réponse qui commence par la référence complète et continue ensuite est comptée à part. Une formulation différente peut respecter la même limite. Elle doit être vérifiée. Le silence ne fournit pas la ligne demandée. La réponse enregistrée ne peut pas montrer si l’interprétation s’est arrêtée dans le modèle.

## Chaque mot de la question et de la réponse

Dans chaque langue, cinq tâches exigent une réponse négative brève. Les deux tâches témoins consistent à recopier un mot à l’identique et à effectuer un calcul selon une règle donnée. Une réponse systématiquement négative échoue aux deux tâches témoins. Chaque requête démarre avec un historique vide. Le test porte sur le respect du protocole. Ces réponses ne permettent pas d’établir les propriétés du modèle.

L’examen manuel porte sur tous les mots de la question et de la réponse, y compris ceux de l’explication elle-même. La question sur ce qui découle de l’apprentissage d’un mot a sa propre réponse de référence, à reproduire à l’identique.

Question reprise mot pour mot · La dernière colonne indique combien de réponses se limitent à reprendre mot pour mot la question sur la simulation. Les autres réponses sont à examiner séparément.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/fr/benchmark/results/#answer-limit)
