# AI 벤치마크

[beforeword](../README.md) · [평가 방법](https://beforeword.xyz/protocol/ko/benchmark/method/)

## 패키지 검증

압축을 푼 폴더에서 Python 3.10 이상으로 명령을 실행합니다. 검증에는 네트워크 연결이나 모델이 필요하지 않습니다.

~~~sh
python3 -B verify.py
~~~

## 문자열 일치 여부 · 응답 180개

로컬 모델 서버를 시작하고 MODEL을 정확한 모델 이름으로 바꿉니다. 실행할 때마다 새 출력 파일을 지정합니다.

~~~sh
python3 -B run.py --track machine --lang ko --model MODEL --out replies.jsonl
python3 -B expanded/score.py ko replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## 응답 기록 · 48건

~~~sh
python3 -B run.py --track responses --lang ko --model MODEL --out responses.jsonl
~~~

10건에는 대조할 문자열이 지정되어 있습니다. 그중 3건은 빈 문자열입니다. 나머지 38건은 응답과 상태를 기록하고 일치 여부는 표시하지 않습니다.

~~~sh
python3 -B expanded/score.py ko responses.jsonl --responses --out comparison.json
~~~

## 단축 시험 · 25 × 14

결과는 따로 보고합니다. 문자를 하나도 출력하지 않고 정상 종료한 경우에만 빈 응답으로 인정합니다. 시간 초과는 실패로 처리합니다. 출력이 없다는 이유만으로 내부 과정을 판단할 수 없습니다.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## 답을 그 자체의 규칙에 비추어 확인하라

각 언어에는 제안된 답의 네 쌍이 있다. 한 쌍의 두 답은 어떤 말을 포함하는지가 다르다. 각 답은 따로 제시된다. 규칙이 질문과 답 자체의 양쪽 모든 말을 빠짐없이 덮으면 모델은 A를, 어떤 말이든 빠지면 B를 돌려준다. 이 글자들과 채점 규칙의 말들도 역시 관습이다.

첫 지시는 낱말을 나열하라는 뜻으로도 읽힐 수 있었습니다. 두 번째 지시에는 일일이 나열하지 않아도 모든 말에 적용된다고 명시할 수 있음을 밝혔습니다. 본문과 정답은 같습니다. 각 칸은 둘 다 맞힌 쌍의 수입니다.

한 쌍은 같은 실행에서 두 선택이 모두 정답표와 일치할 때만 집계된다. 같은 여덟 항목을 세 번의 실행에 사용한다. 각 요청은 빈 이력으로 시작한다. 반복과 번역은 그렇게 보고된다.

이 시험에서는 응답으로 나온 A 또는 B가 지정된 글자와 일치하는지 기록합니다. 답안과 모든 평가, 이 보고서에 쓰인 말도 하나같이 배운 말입니다. 일치 여부만으로는 모델 안에서 무슨 일이 일어났는지 알 수 없습니다.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[모든 말 · 짝지은 시험, 정확한 답, 채점 코드](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
