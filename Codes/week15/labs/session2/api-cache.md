# 15주차 2차 실습 — 내 앱에 API 하나

이름 / 학번:

작업 폴더: 내 프로젝트, 또는 `15week/examples/korea_market_api` · 제출: 이 파일, `api_client.py`, 바뀐 저장·화면 코드, 테스트 2개, 화면 캡처 2장 (`.venv`, `.db`, `.env`는 내지 않는다)

예제 폴더는 14주차 2차 예제에 14주차 2차 실습 정답(삭제 버튼)을 반영하고, SEC EDGAR의 연간 매출(`api_client.py`), `revenues` 테이블, 종목 페이지의 매출 한 줄을 더한 것이다. `data/prices.csv`에서는 SEC에 보고하는 KT(030200)가 NAVER 자리에 들어갔다.

## A. 예제 실행과 장애 흉내 (5분)

```bash
cd 15week/examples/korea_market_api
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m unittest                # 51개 OK
python3 main.py --import-csv data/prices.csv
cp .env.example .env               # .env의 SEC_USER_AGENT=에 내 이름과 이메일
flask --app app run --debug        # 포트가 쓰이고 있으면 --port 5001
```

브라우저에서 http://127.0.0.1:5000/stock/030200 을 연다.

| 확인 | 결과 |
|---|---|
| 처음 KT 페이지를 열었을 때 매출 줄 | |
| `revenues` 테이블의 행 (`python3 -c "import sqlite3; print(sqlite3.connect('data/market.db').execute('SELECT * FROM revenues').fetchall())"`) | |
| 삼성전자 페이지(`/stock/005930`)에 매출 줄이 없는 이유 | |
| Wi-Fi를 끄고 KT 페이지를 새로 고쳤을 때 화면 | |
| Wi-Fi를 끈 채로 `revenues` 행을 지우고 새로 고쳤을 때 화면과 서버 로그 | |
| `.env`의 `SEC_USER_AGENT`를 비우고 서버를 다시 시작한 뒤 KT 페이지를 새로 고쳤을 때 서버 로그 | |

## B. 내 프로젝트에 연동 (15분)

1차의 API 카드대로 연동한다.

- [ ] `api_client.py`: `requests`를 import하는 유일한 파일. 가져오기 함수는 `timeout=`을 주고, 모든 실패를 예외 하나로 바꾼다.
- [ ] 검사 함수: 네트워크 없이 답의 모양을 검사한다(1차 `check_revenue`처럼).
- [ ] 저장: 테이블 하나와 저장·읽기 함수(`?` 자리표시자). 가져온 시각을 함께 저장한다.
- [ ] 화면: 값이 있으면 보여 주고, 없으면 이유를 말한다. 오류 화면(500)은 없다.
- [ ] 키나 연락처가 필요하면 `os.environ`에서 읽고, `.env`는 `.gitignore`에 있다. `.env.example`을 커밋한다.
- [ ] 화면에 출처를 밝힌다.

**프로젝트에 붙일 API가 없으면 더 쉬운 쪽**: 예제의 종목 페이지(`/stock/<code>`)에 종가를 달러로 보여 준다. 1차 `rates.py`의 Frankfurter(키도 User-Agent도 필요 없음)를 쓴다.

1. `rates.py`의 `RateError`, `check_rate`, `fetch_rate`를 `api_client.py`로 옮긴다(`URL`은 `RATE_URL`로 이름을 바꾼다).
2. `schema.sql`에 `rates` 테이블(`date` 키, `usd_krw`, `fetched`), `storage.py`에 `save_rate`, `load_rate`.
3. `app.py`에 `revenue_for`와 같은 모양의 `rate_for(con, day)`. `stock()`에서 `quote["date"]`로 부른다.
4. `stock.html`: 환율이 있으면 `종가 $53.16`처럼, 없으면 "환율을 가져오지 못해 원화만 표시합니다."

| 항목 | 내 프로젝트 |
|---|---|
| API와 엔드포인트 | |
| 저장하는 테이블과 키 | |
| 다시 묻는 조건 (예: 그 값이 없을 때, 10분이 지났을 때) | |
| API가 멈췄을 때 화면에 보이는 것 | |

## C. 네트워크 없는 테스트 두 개 (10분)

| 테스트 이름 | 가짜로 바꾼 것 | 확인하는 것 |
|---|---|---|
| | 없음 (지어낸 답) | 잘못된 답이 예외가 된다 |
| | `patch('app.가져오기_함수', side_effect=...)` | 상태 200, 이유 문구, 오류 없음 |

더 쉬운 쪽(Frankfurter)을 했다면 `test_app.py`의 `setUp`에서 `app.fetch_rate`도 가짜로 바꾼다. 그러지 않으면 종목 페이지 테스트가 진짜 API를 부른다.

`python3 -m unittest` 결과의 마지막 세 줄 (Wi-Fi를 끈 채로):

```text

```

## 확인 (끝나면)

- [ ] `git grep -n "KEY="`, `git grep -n "SEC_USER_AGENT="`와 `git status`에 키, 내 이메일, `.env`가 보이지 않는다(`.env.example`의 빈 값은 괜찮다).
- [ ] 모든 `requests.get`에 `timeout=`이 있다.
- [ ] 테스트는 진짜 API를 부르지 않는다(Wi-Fi를 꺼도 통과한다).
- [ ] 저장된 값이 있으면 API를 다시 부르지 않는다.

## 한 문장 답

"지금"의 값을 주는 API(날씨, 최신 가격)의 답을 저장할 때, 지난해 매출과 다르게 해야 하는 것은?
