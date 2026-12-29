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
