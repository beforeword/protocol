# AI 벤치마크

[beforeword](../README.md) · [평가 방법](https://beforeword.xyz/protocol/ko/benchmark/method/)

## 패키지 검증

압축을 푼 폴더에서 Python 3.10 이상으로 명령을 실행합니다. 검증에는 네트워크 연결이나 모델이 필요하지 않습니다.

~~~sh
python3 -B verify.py
~~~

## 자동 채점 · 응답 180개

로컬 모델 서버를 시작하고 MODEL을 정확한 모델 이름으로 바꿉니다. 실행할 때마다 새 출력 파일을 지정합니다.

~~~sh
python3 -B run.py --track machine --lang ko --model MODEL --out replies.jsonl
python3 -B expanded/score.py ko replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## 사람이 평가하는 항목 · 응답 48개

~~~sh
python3 -B run.py --track manual --lang ko --model MODEL --out manual.jsonl
~~~

두 평가자가 독립적으로 평가합니다. 각자 응답마다 id와 pass 값(0 또는 1)을 기록한 JSONL 파일을 제출합니다. 두 사람 모두 1을 준 응답만 통과합니다.

~~~json
{"id":"ko01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py ko manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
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

이 시험은 명시된 지시 아래 두 꼬리표 가운데 하나를 고르는 선택을 측정한다. 정답표, 검토자의 말, 이 보고서도 같은 규칙의 적용을 받는다. 일치는 모델 내부에서 무엇이 일어났는지를 보여 주지 않는다.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[모든 말 · 짝지은 시험, 정확한 답, 채점 코드](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
