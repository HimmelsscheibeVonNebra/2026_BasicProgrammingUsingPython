# 15주차 1차 실습 — API로 표 만들기

이름 / 학번:

작업 폴더: `15week/examples/api_basics` · 제출: 이 파일, `table.py`, `sec.py`와 `table.py`의 실행 출력 (`.venv`는 내지 않는다)

API는 미국 증권거래위원회(SEC)의 EDGAR(https://www.sec.gov/search-filings/edgar-application-programming-interfaces)를 쓴다. 키는 필요 없지만 지켜야 할 규칙이 두 가지다.

- 모든 요청의 `User-Agent` 헤더에 **자기 이름과 이메일**을 적는다. 적지 않으면 403이 온다. `sec.py`의 `AGENT`에 있는 홍길동은 예시이니 반드시 바꾼다.
- 초당 10번까지만 묻는다. 같은 질문을 반복해서 보내지 않는다.

EDGAR가 버거우면 **더 쉬운 API**인 Frankfurter(환율, 키도 헤더도 필요 없음)로 B를 해도 된다. 아래 "더 쉬운 B"를 본다.

`sec.py`가 어렵게 느껴지면 같은 폴더의 **간단한 예제 3개**를 먼저 실행해 본다. 파일마다 한 가지만 한다.

- `simple1_get.py`: API에 질문 하나 (`params=`, `timeout=`, `.json()`)
- `simple2_headers.py`: `User-Agent`로 내가 누구인지 밝히고, JSON에서 2024년 매출 하나 찾기 (이름과 이메일을 바꾼 뒤 실행)
- `simple3_errors.py`: 호출이 실패해도 프로그램이 멈추지 않게 (`try`/`except`)

## A. 실행해 보기 (5분)

`sec.py`의 `AGENT`를 자기 이름과 이메일로 바꾼 뒤:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 sec.py
```

기대 출력:

```text
KT 2024 revenue: 26,379,644,000,000 KRW
= 26.4 trillion won
```

- 내 출력이 다르다면, 다른 부분과 이유:

## B. 표 만들기 (12분)

`table.py`를 새로 만든다. `sec.py`의 `URL`, `AGENT`, `check_revenue`, `SecError`를 가져다 쓰고, 세 회사의 2022~2024년 매출을 조 원 단위로 출력한다.

| 회사 | CIK |
|---|---|
| KT | 892450 |
| SK Telecom | 1015650 |
| POSCO Holdings | 889132 |

- 회사마다 **한 번만** 호출한다. 답 하나에 모든 해가 들어 있다. 표 하나에 호출 세 번, 아홉 번이 아니다.
- `timeout=10`을 주고, 본문을 읽기 전에 `raise_for_status()`를 부른다.
- 해마다 `check_revenue(data, year)`로 칸 하나를 만든다. 값이 없으면(`SecError`) `-`를 찍는다.
- 서식: `f"{name:<16}"`은 왼쪽 정렬, `f"{won / 10**12:>7.1f}"`는 오른쪽 정렬과 소수 한 자리.

목표 출력:

```text
company            2022   2023   2024
KT                 25.6   26.3   26.4
SK Telecom         17.3   17.6   17.9
POSCO Holdings     85.0   77.1   73.5
(trillion won)
```

- 2024년 매출이 가장 큰 회사와, 2022년보다 2024년 매출이 줄어든 회사는?

### 더 쉬운 B: 환율 표 (Frankfurter)

`python3 rates.py`를 먼저 실행한다(`2026-11-05: 1 USD = 1,343.09 KRW`). 그다음 `rates_table.py`를 새로 만들어, 한 번의 호출로 2026-11-05의 USD를 KRW·JPY·EUR로 받아 행마다 date, quote, rate를 출력한다. `params`에 `"quotes": "KRW,JPY,EUR"`를 넣는다.

```text
date        quote       rate
2026-11-05  EUR         0.89
2026-11-05  JPY       158.28
2026-11-05  KRW     1,343.09
```

## C. 네 가지로 깨뜨리기 (8분)

`sec.py`를 한 군데씩 바꿔 실행하고, 출력된 내용을 그대로 적는다. 끝나면 원래대로 되돌린다.

| 바꾼 것 | 상태 코드 (있으면) | 예외 이름 | 출력된 메시지 | 실패한 곳 (호출 / 답) |
|---|---|---|---|---|
| `requests.get`에서 `headers=AGENT`를 뺀다 | | | | |
| `URL`의 `Revenue.json`을 `Revenues.json`으로 | | | | |
| 호스트를 `data.sec.invalid`로 (`.invalid`는 절대 없는 이름. 진짜 오타 도메인은 남의 서버일 수 있으니 쓰지 않는다) | | | | |
| `YEAR`를 `2030`으로 | | | | |

- 이 중 `raise_for_status()`가 예외를 낸 경우는?
- 상태 코드가 200인데도 실패한 경우는?

## D. 내 프로젝트의 API 카드 (5분)

내 프로젝트에 붙일 외부 데이터 하나를 골라 문서를 읽고 채운다. 2차 실습에서 이 카드대로 연동한다. 키가 필요하면 오늘 신청한다(승인과 키 사용 가능까지 시간이 걸릴 수 있다).

| 항목 | 내용 |
|---|---|
| API 이름과 문서 주소 | |
| 엔드포인트 (URL) | |
| 보낼 매개변수와 형식 (경로, 쿼리, 헤더) | |
| 응답에서 꺼낼 값과 경로 (예: `data["units"]["KRW"]`) | |
| 키 필요 여부, 발급 방법 (또는 User-Agent 같은 다른 요구) | |
| 호출 한도, 이용 조건, 출처 표시 | |
| 같은 질문의 답이 바뀌는가? (캐시해도 되는가) | |
| 실패하면 화면에 무엇을 보여 줄 것인가 | |

## 확인 (끝나면)

- [ ] 모든 `requests.get`에 `timeout=`이 있다.
- [ ] EDGAR 호출에는 내 이름과 이메일이 든 `User-Agent`가 있다.
- [ ] 쿼리가 있는 API라면 f-string으로 이어 붙이지 않고 `params=`를 썼다.
- [ ] 본문을 인덱스하기 전에 상태와 모양을 확인한다.
- [ ] 키가 필요한 API라면, 키를 코드에 적지 않았다.

## 한 문장 답

`r.status_code == 200`인데도 2030년 매출을 꺼내는 코드가 실패할 수 있는 이유는?
