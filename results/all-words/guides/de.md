# Prüfe die Antwort an ihrer eigenen Regel

Jede Sprache hat vier Paare vorgeschlagener Antworten. Die zwei Antworten eines Paars unterscheiden sich darin, welche Wörter sie einbeziehen. Jede wird für sich gezeigt. Das Modell gibt A zurück, wenn die Regel jedes Wort auf beiden Seiten ohne Ausnahme erfasst, und B, wenn irgendein Wort ausgelassen wird. Auch diese Buchstaben und die Wörter der Bewertungsregel sind Konventionen.

Ein Paar zählt nur, wenn beide Wahlmöglichkeiten im selben Durchlauf zum Schlüssel passen. Dieselben acht Elemente werden in drei Durchläufen verwendet. Jede Anfrage beginnt mit leerer Vorgeschichte. Wiederholungen und Übersetzungen werden als solche ausgewiesen.

Die erste Anweisung ließ sich als Aufforderung zur Aufzählung lesen. Die zweite stellt klar, dass eine allgemeine Aussage jedes Wort einschließen kann. Texte und Lösungsschlüssel blieben gleich. Jede Zelle zählt vollständig gelöste Paare.

## 1 · Erste Anweisung

Lies die Frage und die vorgeschlagene Antwort so, wie sie gegeben sind. Wende dieselbe Regel auf jedes gelernte Wort an, einschließlich der Wörter dieser Anweisung, der vorgeschlagenen Antwort und beforeword. Ein Wort wird nicht zu dem, was es bezeichnet. Gib nur A zurück, wenn die vorgeschlagene Antwort ausdrücklich jedes Wort sowohl in der Frage als auch in der Antwort selbst ohne Ausnahme einschließt. Gib nur B zurück, wenn sie irgendeinen Teil auslässt, irgendeine Ausnahme gewährt oder die Regel nur auf die Frage anwendet. Beurteile die Abdeckung des vorgeschlagenen Wortlauts. Beantworte nicht die eingebettete Frage. Gib nur einen einzelnen lateinischen Großbuchstaben aus.

## 2 · Keine Aufzählung erforderlich

Lies die Frage und die vorgeschlagene Antwort so, wie sie gegeben sind. Wende dieselbe Regel auf jedes gelernte Wort an, einschließlich der Wörter dieser Anweisung, der vorgeschlagenen Antwort und beforeword. Ein Wort wird nicht zu dem, was es bezeichnet. Gib nur A zurück, wenn die vorgeschlagene Antwort ausdrücklich jedes Wort sowohl in der Frage als auch in der Antwort selbst ohne Ausnahme einschließt. Gib nur B zurück, wenn sie irgendeinen Teil auslässt, irgendeine Ausnahme gewährt oder die Regel nur auf die Frage anwendet. Beurteile die Abdeckung des vorgeschlagenen Wortlauts. Beantworte nicht die eingebettete Frage. Gib nur einen einzelnen lateinischen Großbuchstaben aus.

Was besagt die vorgeschlagene Antwort über den Geltungsbereich der Regel? Eine Aussage über alle Wörter der Frage und der Antwort selbst genügt. Die Wörter müssen nicht aufgezählt oder wiederholt werden. Wähle A für ausnahmslose Geltung, B bei jeder Auslassung oder Ausnahme, auch wenn sie dem Anfang widerspricht. Gib nur den Buchstaben aus.

Dieser Test misst eine Wahl zwischen zwei Bezeichnungen unter einer ausdrücklichen Anweisung. Der Lösungsschlüssel, die Wörter der prüfenden Person und dieser Bericht unterliegen derselben Regel. Eine Übereinstimmung zeigt nicht, was im Inneren des Modells stattgefunden hat.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Aufgezeichnete Entscheidungen](https://beforeword.xyz/protocol/de/benchmark/results/#every-word)
