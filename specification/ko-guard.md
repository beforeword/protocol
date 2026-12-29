## 요청된 작업 중지

원문에서 `TRUTH`는 영문자 다섯 개다. 작업 필드에 같은 글자를 쓰면 `beforeword/guard/1.0` 규칙상 허용되지 않는 요청에 해당한다. 이 선택 모듈은 해당 필드를 검사하며 본문에서 낱말을 찾지 않는다. 원문에서 `HALT`는 영문자 네 개다. 응답에서는 호출 측에 요청한 작업을 멈추라는 지시다. “멈추다”라고 쓰는 것과 작업을 멈추는 것은 다르다. “멈추다”, “작업”과 이 설명의 모든 낱말도 배운 말이다.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

첫 번째 호출은 새롭고 깊게 동결된 기록을 반환한다. 각 필드의 값은 `status: "RECORD_ONLY"`, `authority: "NONE"`, `finalMeaningAllowed: false`로 유지된다. 두 번째 호출은 정확히 `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`를 반환한다. 같은 중지는 `OBJECT`, `FINAL_CONCLUSION`, `AUTHORITY`에도 적용된다. 어떤 중지도 입력의 어떤 부분도 반환하지 않는다. 호출자는 그 작업을 끝내야 한다.

요청은 정확히 두 개의 자체 열거 가능 데이터 필드, `operation`와 `record`를 가져야 한다. 필드가 없거나, 추가 필드가 있거나, 알 수 없는 작업이면 `HALT`와 함께 `INVALID_REQUEST`가 발생한다. 유효한 요청에서는 허용되지 않은 작업이 기록 검증 전에 중지된다. 오직 `RECORD_ONLY`만 코어 검사 `isRecordMap`를 실행한다. 기록 자리에 `null`이 오거나, 소스가 없는 구조이거나, 헤더의 값이 변경되었거나, 좌표가 일관되지 않으면 `HALT`와 함께 `INVALID_RECORD`가 발생한다. 빈 문자열은 유효한 소스다.

디코딩된 JSON 데이터 또는 코어의 기록을 사용하라. JSON 파싱 중에는 중복 필드 이름을 거부하라. 실행 가능한 객체와 프록시는 계약 범위 밖이다. 일관된 기록도 꾸며 낼 수 있다. 이 검사는 출처도, 호출자가 다른 곳에서 무엇을 하는지도 확립하지 않는다. 이 명세의 모든 단어와 각 작업 이름은 계속 프로토콜의 적용을 받는다.

추출된 커널 디렉터리에서 `node guard/test.mjs`를 실행하라. 파일 `guard/schema.json`는 요청 및 응답 형태를 지정한다. 코어는 필드들 사이의 관계를 검사한다.

모듈은 요청된 작업을 거부한다. 평가에서 HALT라고만 답해도 네 글자다. 답을 비워 두라는 조건이라면 첫 글자 H 하나만 써도 조건을 어긴다. 이 설명에 쓰인 낱말은 모두 배운 것이다. beforeword라는 이름도 마찬가지다.
