# 기록 커널

기록 하나에 유니코드 스칼라값마다 칸이 하나씩 있다. 커널은 적힌 것을 보존하고, 그 경계를 표시하며, 각 위치에 슬롯 하나를 남긴다. 어떤 기호에도 읽는 법을 부여하지 않는다.

> Я

이 키릴 문자는 UTF-8에서 2바이트이며 유니코드 스칼라값 한 개, UTF-16 코드 단위 한 개에 해당한다. “커널은 적힌 것을 보존하고”에서 “커널”과 “보존”은 물론 조사 “은”과 “을”도 배워서 읽는다. “보존”이라고 쓰는 것만으로 해당 작업이 실행되지는 않는다. 이 설명의 모든 낱말과 beforeword도 마찬가지다.

한 줄의 일부로 TRUTH를 베끼면 그 다섯 글자는 복사본 안에 그대로 남는다. 요청된 작업으로 TRUTH를 넘기면 감시 장치는 HALT를 돌려준다. 철자는 그대로다. 입력 칸이 바뀐다.

## 로컬에서 실행하기

[커널과 테스트 다운로드](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [기술 명세](https://beforeword.xyz/protocol/ko/core/specification/)

키트를 압축 해제한다. 루트에서 예제와 적합성 스위트를 Node.js 18 이상으로 실행한다. 어느 명령도 패키지 설치나 네트워크 연결이 필요하지 않다.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

원래 테스트 스위트도 실행하려면 역시 Node.js 24를 사용한다.

~~~sh
node check.mjs --full
~~~

## 기호 하나, 맵 셋

이 예제를 dist 폴더 옆에 run.mjs로 저장하고 node run.mjs를 실행한다.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

첫 번째 칸은 이런 형태다.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

좌표 맵에는 문자와 코드 포인트가 빠져 있다. 압축 맵은 문자열 “2”를 돌려준다. 복원된 바이트는 208과 175다. 너비만으로는 어떤 문자가 적혔는지 알 수 없다. 화면에 보이는 문자 하나가 여러 칸을 쓸 수도 있다.

## 되돌릴 수 있는 연산

별도 모듈은 선택한 범위를 숨기거나, 슬롯을 남기거나, 편집을 되돌리거나, 세션을 저장한 뒤 입력을 복원할 수 있다. 이 모듈은 주어진 연산을 적용한다. 커널은 독자를 위해 어떤 말도 고르지 않는다. 저장된 세션은 숨겨진 텍스트를 포함해 원본을 유지한다.

## 범위

커널은 사전을 쓰지 않으며 어떤 낱말도 예외로 두지 않는다. 대소문자를 유지하고 유니코드 정규화나 네트워크 호출을 하지 않는다. 전체 기록에는 원문이 포함된다. 출력 결과를 글로 다시 입력하면 RECORD_ONLY, NONE, finalMeaningAllowed의 각 글자도 “규칙”의 각 글자와 같은 방식으로 처리된다.

[JSON 스키마](https://beforeword.xyz/protocol/files/schema.json) · [테스트 케이스 100개](https://beforeword.xyz/protocol/files/vectors.json) · [테스트](https://beforeword.xyz/protocol/ko/tests/)
