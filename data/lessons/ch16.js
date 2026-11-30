// 16장 「날짜와 시계열」 (설계 §6: date()·strftime(), 월별 묶기, 지난달 대비 / 장터 예: 월별 매출과 증감률).
// 쓰기 안내: docs/lesson-writing-guide.md · 점검: node tests/content.js --chapter 16
// 16장 낱말은 15장까지에 DATE·STRFTIME과 날짜 차이 JULIANDAY(판정 R23)를 더한 것이다. JULIANDAY는 16-1 둘째 카드에서 처음 보여 주고 쓴다.
// - 이 장터의 날짜는 '2026-03-14' 같은 글자 값이다(3장). date()·strftime()·JULIANDAY()가 그 글자를 날짜로 읽는다(판정 R36: 「이 장터에서는」).
//   MySQL·PostgreSQL은 보통 DATE 형 열에 날짜를 둔다 → 16-4의 보기 전용 비교 카드(판정 R30, { say, show, dialect }).
//   date(x, '+7 days')·'-1 month'·'start of month', strftime('%Y-%m'·'%m'·'%d'·'%w'(0 일요일 … 6 토요일)), JULIANDAY(a) - JULIANDAY(b) = 사이 날 수.
//   strftime 결과는 글자라서 이 장터에서는 strftime('%m', ordered_on) = 12(숫자)가 한 행도 맞지 않는다(0건), '12'면 124건.
//   날짜 글자를 그냥 빼면('2026-02-09' - '2026-02-04') 이 장터는 앞의 숫자 2026까지만 읽어 0, 더하면('2026-02-04' + 7) 2033.
// - 확인한 값(data/market.sql, openEngine, SQLite 3.54.0): 주문 591건, 2026-01-14 ~ 2026-12-28, 12달 모두 주문이 있다(빠진 달 없음 → LAG의 앞 행 = 지난달).
//   달마다 주문 수 29·23·30·48·39·45·59·47·39·47·61·124(12월에 몰림), 완료 주문 28·21·24·44·35·42·56·41·36·41·58·116.
//   주문 수 증감률 ROUND((n - prev) * 100.0 / prev, 1): 빈칸·-20.7·30.4·60·-18.8·15.4·31.1·-20.3·-17·20.5·29.8·103.3,
//   100(정수)을 곱하면 빈칸·-20·30·60·-18·15·31·-20·-17·20·29·103(소수점 아래를 버림, 9장).
//   요일마다 주문 수(0~6): 78·82·84·98·96·77·76(수요일 98건이 가장 많음). 12월만: 17·17·17·17·22·12·22. 날짜 254가지.
//   무쇠(7번 손님) 완료 주문 32번 2/4(수, 3)·39번 2/9(월, 1)·43번 2/12(목, 4)·48번 2/23(월, 1) → 7일 뒤 2/11·2/16·2/19·3/2, 그달 1일 모두 2026-02-01,
//   앞 주문과의 날 수 빈칸·5·3·11. 한가람(6번 손님) 19·20·21번 1/26, 29번 1/28 → 빈칸·0·0·2.
//   가게 문 연 날(1/1~1/5)부터 연말(12/31)까지: 방망이 대장간 364, 국밥집·떡방 363, 약방·약초방 362, 잡화점·보따리 361, 뚝딱 공방 360.
//   date('2026-02-23', '+7 days') = 2026-03-02, JULIANDAY('2026-03-01') - JULIANDAY('2026-02-01') = 28, strftime('%w', '2026-12-25') = 5(금).
// - 장터 예 「월별 매출과 증감률」(16-3 첫 카드·16-5 카드, 객관식): 중간 표 m에 완료 주문 금액(qty × price)을 달마다 더하고(10장 매출),
//   중간 표 p에서 LAG(sales) OVER (ORDER BY month) AS prev, 바깥에서 ROUND((sales - prev) * 100.0 / prev, 1) AS pct.
//   sales 3571·3017·1888·3825·3347·5173·6334·2833·3214·4567·5682·14036 → pct 빈칸·-15.5·-37.4·102.6·-12.5·54.6·22.4·-55.3·13.4·42.1·24.4·147.
//   세 표 JOIN + GROUP BY + 중간 표 둘이라 카드 30칸·더미 12장에 들어가지 않는다(R47). 같은 모양(달마다 셈 → LAG로 지난달 → × 100.0 ÷ 지난달)의 조립을
//   orders 한 표의 「달마다 주문 수와 증감률」로 둔다(16-3-b2·16-5-b1, 카드 10장 + 헷갈림 2장 = 12장).
//   헷갈림 「* 100 / prev, 1) AS pct」는 9장 정수 나눗셈(이 장터에서는 소수점 아래를 버림)을 다시 짚는다.
// - 보기 전용 비교 카드(16-4, 판정 R30): show는 실행하지 않고 점검기도 grammar·engine-guard를 건너뛴다(38칸 폭·readonly만 봄).
//   문법은 공식 문서로 확인했다(2026-11-05):
//   MySQL 8.4 Reference Manual §14.7 Date and Time Functions — DATE_FORMAT(date, format)는 글자를 냄(%Y 네 자리 연도, %m 01..12 달),
//     DATEDIFF(expr1, expr2) = expr1 − expr2 날 수(앞이 늦으면 양수). §11.5 Expressions 「Temporal Intervals」 — date + INTERVAL expr unit(unit DAY 등).
//     https://dev.mysql.com/doc/refman/8.4/en/date-and-time-functions.html · https://dev.mysql.com/doc/refman/8.4/en/expressions.html
//   PostgreSQL 18 문서 §9.8 to_char(timestamp, text) → text(YYYY 연도, MM 01–12 달), §9.9 date - date → integer(지난 날 수),
//     date + interval → timestamp(날짜와 시각), date_trunc('month', …) → 그달 첫 시각.
//     date를 넣으면 timestamp와 timestamptz 두 판 중 날짜·시각 무리의 「먼저 고르는 형」(preferred type)인 timestamptz 판이 골라져
//     결과가 timestamp with time zone이다. §9.9.2의 괄호 「date는 timestamp로 바뀐다」는 이 점에서 부정확하다고 Tom Lane이 답했다
//     (pgsql-bugs BUG #7886 「date_trunc(date) returning timestamptz instead of timestamp」, https://www.postgresql.org/message-id/18305.1360966493%40sss.pgh.pa.us, 2026-11-05 확인).
//     카드·문제는 결과 형을 말하지 않고 「그달 첫날로 자른다」로만 쓴다.
//     https://www.postgresql.org/docs/current/functions-formatting.html · https://www.postgresql.org/docs/current/functions-datetime.html
//   PostgreSQL의 날짜 + INTERVAL '7 days'는 날짜가 아니라 시각까지 붙은 값(timestamp)이 된다. 날짜만 원하면 + 7(date + integer → date)이지만,
//   MySQL 카드와 짝을 맞추려고 INTERVAL 모양을 보이고 말풍선에서는 「7일 뒤」로만 말한다.
// - 덩어리 카드(R47): 「strftime('%Y-%m', ordered_on)」(29칸)은 한 장. 중간 표는 「WITH m AS (SELECT」 … 「FROM orders GROUP BY month),」로 열고 닫는다.
//   LAG로 지난달을 붙이는 조립은 OVER 안에 「(ORDER BY month)」만 둔다 — 달(month)은 묶은 뒤 한 행씩이라 고유하다.
//   16-3-b2·16-5-b1의 「SELECT month, ROUND((n - prev)」 카드는 식 가운데(ROUND 괄호 안)에서 다음 카드 「* 100.0 / prev, 1) AS pct」로 나뉜다.
//   한 장 30칸·더미 12장(R47) 안에 넣으려고 받아들인 나눔이다(검토 2026-11-05). 헷갈림 「* 100 / prev, 1) AS pct」가 바로 이 뒤 반쪽이라 나눔이 연습거리이기도 하다.
// - v0.5.1 보강 「날짜를 적는 차례」(updated): 16-1 셋째 카드. 연-월-일 글자는 글자 차례 = 날짜 차례라 ORDER BY·비교가 맞고,
//   일/월/연 글자('02/01/2026' = 1월 2일, '01/12/2026' = 12월 1일)는 글자 차례로 01/12가 앞에 와서 틀어진다.
//   UNION ALL(13장)로 글자 넷을 한 열(day)에 쌓아 ORDER BY day → 01/12/2026, 02/01/2026, 2026-01-02, 2026-12-01(openEngine으로 확인).
export const CHAPTER = { id: 16, title: "날짜와 시계열" };

// 장터 예 「월별 매출과 증감률」 (16-3 첫 카드·16-5 카드)
const MARKET = "WITH m AS (\n  SELECT strftime('%Y-%m',\n      o.ordered_on) AS month,\n    SUM(oi.qty * i.price) AS sales\n  FROM orders o\n  JOIN order_items oi\n    ON oi.order_id = o.order_id\n  JOIN items i\n    ON i.item_id = oi.item_id\n  WHERE o.status = '완료'\n  GROUP BY month),\np AS (\n  SELECT month, sales,\n    LAG(sales) OVER (\n      ORDER BY month) AS prev\n  FROM m)\nSELECT month, sales, prev,\n  ROUND((sales - prev) * 100.0\n    / prev, 1) AS pct\nFROM p\nORDER BY month";
// 달마다 주문 수와 증감률(정수 나눗셈과 나란히) — 16-3 둘째 카드
const COUNT_PCT = "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month),\np AS (\n  SELECT month, n,\n    LAG(n) OVER (\n      ORDER BY month) AS prev\n  FROM m)\nSELECT month, n,\n  (n - prev) * 100 / prev\n    AS pct_int,\n  ROUND((n - prev) * 100.0\n    / prev, 1) AS pct\nFROM p\nORDER BY month";
// 16-1 카드
const WEEK_LATER = "SELECT order_id, ordered_on,\n  date(ordered_on, '+7 days')\n    AS week_later,\n  date(ordered_on, 'start of month')\n    AS month_start\nFROM orders\nWHERE customer_id = 7\nORDER BY ordered_on, order_id";
const GAP_DAYS = "SELECT order_id, ordered_on,\n  JULIANDAY(ordered_on)\n  - JULIANDAY(LAG(ordered_on)\n    OVER (ORDER BY ordered_on,\n      order_id)) AS gap_days\nFROM orders\nWHERE customer_id = 7\nORDER BY ordered_on, order_id";
// 16-2 카드
const PIECES = "SELECT ordered_on,\n  strftime('%Y-%m', ordered_on)\n    AS month,\n  strftime('%d', ordered_on) AS day,\n  strftime('%w', ordered_on) AS wd\nFROM orders\nWHERE customer_id = 7\nORDER BY ordered_on, order_id";
const MONTHLY = "SELECT strftime('%Y-%m', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nGROUP BY month\nORDER BY month";

export const LESSONS = [
  {
    id: "16-1", chapter: 16, title: "날짜 셈하기", updated: "v0.5.1",
    goal: "date()로 며칠 뒤를 내고 JULIANDAY로 사이 날 수를 센다",
    summary: [
      "date(날짜, '+7 days')는 7일 뒤",
      "'start of month'는 그달 1일",
      "JULIANDAY끼리 빼면 사이 날 수",
    ],
    cards: [
      {
        say: "이 장터의 날짜는 '2026-02-04' 같은 글자 값이에요(3장). date()는 그 글자를 날짜로 읽고 날을 더하거나 빼요. 2월 23일의 7일 뒤는 3월 2일, 달이 넘어가도 알아서! 'start of month'는 그달 1일이에요.",
        sql: WEEK_LATER,
      },
      {
        say: "15장에서 미뤄 둔 날 수 세기! JULIANDAY(줄리안데이)는 날짜를 아주 먼 옛날부터 센 날 번호로 바꿔요. 그래서 둘을 빼면 사이 날 수예요. 무쇠는 2월 4일에 사고 5일 뒤에 또 왔네요.",
        sql: GAP_DAYS,
      },
      {
        say: "이 장터의 날짜는 '2026-01-02'처럼 연-월-일 차례 글자라서 글자 차례가 곧 날짜 차례예요. 줄 세우기·비교가 맞는 까닭! 일/월/연으로 적으면 아래처럼 01/12(12월 1일)가 02/01(1월 2일)보다 앞에 와 버려요.",
        sql: "SELECT '2026-01-02' AS day\nUNION ALL SELECT '2026-12-01'\nUNION ALL SELECT '02/01/2026'\nUNION ALL SELECT '01/12/2026'\nORDER BY day",
      },
    ],
    items: [
      {
        type: "choice", concept: "datefunc",
        q: "이 장터에서 ordered_on 같은 날짜 칸에는 어떤 값이 들어 있을까요?",
        options: ["'2026-02-04'처럼 따옴표로 감싼 글자 값", "2026년 1월 1일부터 센 날 수", "따옴표 없는 숫자 20260204"],
        answer: 0,
        explain: "이 장터에서는 날짜가 글자 값이라 date()·JULIANDAY() 같은 함수로 날짜처럼 읽어요. MySQL·PostgreSQL은 보통 DATE라는 날짜 형으로 저장해요(16-4).",
      },
      {
        type: "choice", concept: "datefunc",
        q: "첫 카드의 결과에서 48번 주문의 week_later 값은?",
        code: WEEK_LATER,
        options: ["2026-03-02", "2026-02-30", "2026-03-23"],
        answer: 0,
        explain: "2월 23일에 7일을 더하면 2월은 28일까지라 3월 2일이에요. date()가 달 넘김을 셈해 줘요. 2월 30일은 없는 날짜예요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "같은 결과에서 month_start 값이 네 행 모두 2026-02-01인 까닭은?",
        code: WEEK_LATER,
        options: ["네 주문이 모두 2월이라 그달 1일이 같아서", "'start of month'가 장터의 첫날을 내서", "date()가 주문 날짜를 무시해서"],
        answer: 0,
        explain: "'start of month'는 그 날짜가 든 달의 1일로 바꿔요. 무쇠의 주문은 2월 4일~23일이라 모두 2026-02-01이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "date(ordered_on, '-1 month')가 내는 값은?",
        options: ["한 달 앞의 같은 날짜", "한 달 뒤의 같은 날짜", "그달 1일"],
        answer: 0,
        explain: "'+'는 뒤로, '-'는 앞으로 가요. days 대신 months를 쓰면 달 단위로 움직여요. 그달 1일은 'start of month'예요.",
      },
      {
        type: "blank", concept: "datefunc",
        q: "무쇠(7번 손님)의 주문마다 사흘 뒤 날짜가 나오게 빈자리를 채워 보세요.",
        code: "SELECT order_id,\n  date(ordered_on, ___)\n    AS later\nFROM orders\nWHERE customer_id = 7",
        chips: ["'+3 days'", "'-3 days'", "'+3 months'"],
        answer: 0,
        explain: "사흘 뒤는 3일을 더하는 '+3 days'예요. '-3 days'는 사흘 전, '+3 months'는 석 달 뒤예요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "둘째 카드의 결과에서 48번 주문의 gap_days 값은?",
        code: GAP_DAYS,
        options: ["11", "23", "2026-02-23"],
        answer: 0,
        explain: "바로 앞 43번 주문이 2월 12일이라 23일까지 11일이에요. 23은 그날의 일, 2026-02-23은 주문 날짜예요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "같은 결과에서 32번 주문의 gap_days가 빈칸(NULL)인 까닭은?",
        options: ["앞 주문이 없어 LAG가 빈칸이고, 빈칸과의 셈도 빈칸이라서", "2월 4일이 그달 첫날이 아니라서", "JULIANDAY가 2월 날짜를 못 읽어서"],
        answer: 0,
        explain: "15장 LAG처럼 첫 행은 앞 행이 없어 빈칸이에요. JULIANDAY(빈칸)도 빈칸이라 빼기 결과도 빈칸이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "날짜 글자를 JULIANDAY 없이 그냥 빼면 어떻게 될까요?",
        code: "SELECT '2026-02-09' - '2026-02-04'\n  AS gap",
        options: ["0", "5", "오류가 난다"],
        answer: 0,
        explain: "이 장터에서는 글자를 숫자로 셀 때 앞의 2026까지만 읽어서 2026 − 2026 = 0이에요. 날 수는 JULIANDAY끼리 빼요.",
      },
      {
        type: "order", concept: "datefunc",
        q: "뚝딱 공방(8번 가게)이 문을 연 날부터 연말까지 며칠인지 보게 줄을 놓아 보세요.",
        lines: ["SELECT name,", "JULIANDAY('2026-12-31')", "- JULIANDAY(opened_on) AS days", "FROM shops", "WHERE shop_id = 8"],
        expect: "name | days\n뚝딱 공방 | 360",
        explain: "늦은 날짜(연말)에서 이른 날짜(문 연 날)를 빼면 양수 날 수예요. 1월 5일에 문을 열어 12월 31일까지 360일이에요.",
      },
      {
        id: "16-1-b1", type: "build", concept: "datefunc",
        q: "무쇠(7번 손님)의 주문마다 7일 뒤 날짜를 보여 줘",
        cards: ["SELECT", "order_id, ordered_on,", "date(ordered_on, '+7 days')", "AS week_later", "FROM", "orders", "WHERE", "customer_id = 7"],
        extra: ["date(ordered_on, '-7 days')", "date(ordered_on, '+7 months')"],
        tables: ["orders"],
        hints: [
          "7번 손님의 주문만 고르고, 주문 날짜에 7일을 더한 날짜를 옆에 붙여요.",
          "date(ordered_on, '+7 days') 카드 다음에 AS week_later예요.",
        ],
        explain: "2월 11일, 16일, 19일, 3월 2일이에요. '-7 days'는 일주일 전, '+7 months'는 일곱 달 뒤예요.",
      },
      {
        id: "16-1-b2", type: "build", concept: "datefunc",
        q: "가게마다 문을 연 날부터 연말(12월 31일)까지 며칠인지 보여 줘",
        cards: ["SELECT", "name,", "JULIANDAY('2026-12-31')", "- JULIANDAY(opened_on)", "AS days", "FROM", "shops"],
        extra: ["- opened_on", "+ JULIANDAY(opened_on)"],
        tables: ["shops"],
        hints: [
          "연말 날짜와 문 연 날짜를 날 번호로 바꿔 빼요. 가게 8곳이 모두 나와요.",
          "JULIANDAY('2026-12-31') 다음에 - JULIANDAY(opened_on), 그리고 AS days예요.",
        ],
        explain: "방망이 대장간 364일부터 뚝딱 공방 360일까지예요. opened_on 글자를 그냥 빼면 2026만 빠져 엉뚱한 큰 수, 더하면 날 번호 둘의 합이 나와요.",
      },
      {
        type: "check", concept: "datefunc",
        q: "16-1에서 배운 것으로 맞는 말은?",
        options: [
          "date(날짜, '+7 days')로 날을 더하고, JULIANDAY끼리 빼서 사이 날 수를 센다",
          "날짜 글자끼리 그냥 빼도 사이 날 수가 나온다",
          "date()는 달이 넘어가는 날짜를 셈하지 못한다",
        ],
        answer: 0,
        explain: "이 장터의 날짜는 글자라서 날짜 함수로 읽어야 해요. 그냥 빼면 앞의 연도만 읽혀요.",
      },
    ],
  },
  {
    id: "16-2", chapter: 16, title: "달마다 묶기",
    goal: "strftime으로 날짜에서 달·요일을 뽑아 묶는다",
    summary: [
      "strftime('%Y-%m', 날짜)는 연-월",
      "'%d'는 일, '%w'는 요일(0 일요일)",
      "달 조각으로 GROUP BY = 월별",
    ],
    cards: [
      {
        say: "strftime은 날짜에서 원하는 조각만 글자로 뽑아요. '%Y-%m'은 연-월, '%d'는 일, '%w'는 요일 번호예요. 0이 일요일, 6이 토요일! 무쇠의 2월 9일 주문은 월요일이라 1이에요.",
        sql: PIECES,
      },
      {
        say: "연-월 조각으로 GROUP BY 하면 달마다 묶여요. 이 장터에서는 GROUP BY에서 별칭 month를 불러도 돼요. 12월은 124건, 주문이 확 몰렸네요!",
        sql: MONTHLY,
      },
    ],
    items: [
      {
        type: "choice", concept: "datefunc",
        q: "strftime('%Y-%m', '2026-03-14')가 내는 값은?",
        options: ["2026-03", "03-14", "2026"],
        answer: 0,
        explain: "'%Y'는 네 자리 연도, '%m'은 두 자리 달이에요. 사이의 줄표는 그대로 나와요. '%m-%d'면 03-14, '%Y'만 쓰면 2026이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "첫 카드의 결과에서 2월 12일 주문의 wd 값은?",
        code: PIECES,
        options: ["4", "12", "2"],
        answer: 0,
        explain: "2026년 2월 12일은 목요일이라 4예요(0 일요일, 1 월요일 …). 12는 day 칸의 일, 2는 달이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "strftime('%w', 날짜)가 0을 내는 요일은?",
        options: ["일요일", "월요일", "토요일"],
        answer: 0,
        explain: "'%w'는 일요일 0부터 토요일 6까지예요. 그래서 월요일은 1, 토요일은 6이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "12월 주문 수를 세려고 쓴 이 SQL의 결과는?",
        code: "SELECT COUNT(*) AS n\nFROM orders\nWHERE strftime('%m', ordered_on)\n  = 12",
        options: ["0", "124", "12"],
        answer: 0,
        explain: "strftime이 내는 '12'는 글자예요. 이 장터에서는 글자 '12'와 숫자 12를 같다고 보지 않아 0건이에요. '12'로 감싸면 124건이에요.",
      },
      {
        type: "choice", concept: "monthly",
        q: "둘째 카드의 SQL 결과는 몇 행일까요?",
        code: MONTHLY,
        options: ["12행", "591행", "1행"],
        answer: 0,
        explain: "2026년 1월부터 12월까지 달마다 한 행이에요. 591은 주문 전체 수, 1행은 묶지 않고 COUNT만 셌을 때예요.",
      },
      {
        type: "choice", concept: "monthly",
        q: "둘째 카드에서 GROUP BY month 대신 GROUP BY ordered_on으로 묶으면?",
        options: ["주문이 있는 날마다 묶여 행이 훨씬 많아진다", "그대로 달마다 12행", "모든 주문이 한 행으로 묶인다"],
        answer: 0,
        explain: "ordered_on은 날짜 하나하나라 날마다 묶여요. 주문이 있는 날이 254일이라 254행이 돼요. 달로 묶으려면 달 조각으로 묶어요.",
      },
      {
        type: "choice", concept: "monthly",
        q: "달마다 주문이 몇 건인지 보인 결과는?",
        options: [
          { sql: "SELECT strftime('%Y-%m', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nGROUP BY month\nORDER BY month" },
          { sql: "SELECT strftime('%m-%d', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nGROUP BY month\nORDER BY month" },
          { sql: "SELECT strftime('%Y', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nGROUP BY month\nORDER BY month" },
        ],
        answer: 0, tables: ["orders"],
        explain: "2026-01 29건부터 2026-12 124건까지 12행이 정답이에요. '%m-%d'면 날마다, '%Y'면 한 해 591건 한 행이에요.",
      },
      {
        type: "blank", concept: "monthly",
        q: "요일마다 주문 수가 나오게 빈자리를 채워 보세요.",
        code: "SELECT strftime(___, ordered_on)\n    AS wd,\n  COUNT(*) AS n\nFROM orders\nGROUP BY wd",
        chips: ["'%w'", "'%d'", "'%m'"],
        answer: 0,
        explain: "요일 번호는 '%w'예요. 수요일(3)이 98건으로 가장 많아요. '%d'는 날짜의 일, '%m'은 달마다 묶여요.",
      },
      {
        type: "order", concept: "monthly",
        q: "달마다 주문 수를 보게 줄을 놓아 보세요.",
        lines: ["SELECT strftime('%Y-%m',", "ordered_on) AS month,", "COUNT(*) AS n", "FROM orders", "GROUP BY month"],
        explain: "달 조각에 month라는 이름을 붙이고, 그 이름으로 묶어 COUNT를 세요. 12행이 나와요.",
      },
      {
        id: "16-2-b1", type: "build", concept: "monthly",
        q: "주문을 달마다 묶어 몇 건인지 보여 줘",
        cards: ["SELECT", "strftime('%Y-%m', ordered_on)", "AS month,", "COUNT(*) AS n", "FROM", "orders", "GROUP BY", "month"],
        extra: ["strftime('%m-%d', ordered_on)", "ordered_on"],
        tables: ["orders"],
        hints: [
          "주문 날짜에서 연-월 조각을 뽑아 이름을 붙이고, 그 이름으로 묶어 세요.",
          "strftime('%Y-%m', ordered_on) 카드, AS month, COUNT(*) AS n, 그리고 GROUP BY month예요.",
        ],
        explain: "1월 29건, 2월 23건 … 12월 124건, 12행이에요. '%m-%d'나 ordered_on으로 묶으면 날마다 묶여요.",
      },
      {
        id: "16-2-b2", type: "build", concept: "monthly",
        q: "12월 주문만 요일마다 몇 건인지 보여 줘",
        cards: ["SELECT", "strftime('%w', ordered_on)", "AS wd,", "COUNT(*) AS n", "FROM", "orders", "WHERE", "ordered_on >= '2026-12-01'", "GROUP BY", "wd"],
        extra: ["strftime('%d', ordered_on)", "ordered_on >= '2026-11-01'"],
        tables: ["orders"],
        hints: [
          "12월 1일부터의 주문만 고르고, 요일 번호로 묶어 세요.",
          "strftime('%w', ordered_on) AS wd, COUNT(*) AS n, WHERE 다음 12월 조건, GROUP BY wd예요.",
        ],
        explain: "12월에는 목요일(4)과 토요일(6)이 22건씩으로 가장 많아요. '%d'는 날마다, 11월부터면 11월 주문까지 세어져요.",
      },
      {
        type: "check", concept: "monthly",
        q: "16-2에서 배운 것으로 맞는 말은?",
        options: [
          "strftime('%Y-%m', 날짜)로 연-월 조각을 뽑아 GROUP BY 하면 달마다 묶인다",
          "strftime이 내는 달은 숫자라서 = 12로 견주면 된다",
          "ordered_on으로 묶으면 달마다 묶인다",
        ],
        answer: 0,
        explain: "strftime은 글자를 내요. 그래서 이 장터에서는 '12'처럼 따옴표로 견줘요. 날짜 그대로 묶으면 날마다예요.",
      },
    ],
  },
  {
    id: "16-3", chapter: 16, title: "지난달 대비 증감",
    goal: "LAG로 지난달 값을 붙이고 늘고 준 비율을 낸다",
    summary: [
      "달마다 셈 → LAG로 지난달 붙이기",
      "(이번 − 지난) × 100.0 ÷ 지난",
      "첫 달은 지난달이 없어 빈칸",
    ],
    cards: [
      {
        say: "16장 대표 문제 「월별 매출과 증감률」! 중간 표 m에 달마다 완료 매출을, p에 LAG로 지난달 매출(prev)을 붙였어요. 그다음 늘어난 만큼을 지난달로 나눠 100을 곱하면 증감률(pct)! 12월은 147% 늘었어요.",
        sql: MARKET,
      },
      {
        say: "같은 모양을 주문 수로 해 봐요. 9장 기억나요? 정수끼리 나누면 이 장터에서는 소수점 아래를 버려요. 100을 곱한 pct_int는 2월이 -20, 100.0을 곱한 pct는 -20.7이에요.",
        sql: COUNT_PCT,
      },
    ],
    items: [
      {
        type: "choice", concept: "change",
        q: "대표 문제의 중간 표 p에서 LAG(sales) OVER (ORDER BY month)가 붙이는 값은?",
        options: ["바로 앞 달의 매출", "바로 다음 달의 매출", "그 달까지 쌓인 매출"],
        answer: 0,
        explain: "달 차례로 줄 세운 뒤 바로 앞 행, 곧 지난달 매출이에요. 다음 달은 LEAD, 쌓인 매출은 15장 누적 합이에요.",
      },
      {
        type: "choice", concept: "change",
        q: "첫 카드의 결과에서 2026-04의 pct 값은?",
        code: MARKET,
        options: ["102.6", "3825", "-37.4"],
        answer: 0,
        explain: "3월 1888에서 4월 3825엽전으로 1937 늘어 1888로 나누면 102.6%, 두 배 넘게 늘었어요. 3825는 4월 매출, -37.4는 3월의 증감률이에요.",
      },
      {
        type: "choice", concept: "change",
        q: "같은 결과에서 2026-01의 prev와 pct가 빈칸(NULL)인 까닭은?",
        options: ["1월 앞에는 달이 없어 LAG가 빈칸이고, 빈칸과의 셈도 빈칸이라서", "1월 매출이 0엽전이라서", "1월 주문이 모두 취소라서"],
        answer: 0,
        explain: "첫 행은 앞 행이 없어 LAG가 빈칸이에요. 빈칸으로 빼고 나누면 결과도 빈칸이에요. 1월 매출은 3571엽전이에요.",
      },
      {
        type: "choice", concept: "change",
        q: "첫 카드의 결과에서 매출이 지난달보다 가장 크게 줄어든 달은?",
        options: ["2026-08 (-55.3%)", "2026-03 (-37.4%)", "2026-02 (-15.5%)"],
        answer: 0,
        explain: "7월 6334에서 8월 2833엽전으로 절반 넘게 줄었어요. 음수 pct가 클수록 많이 줄어든 거예요.",
      },
      {
        type: "choice", concept: "change",
        q: "증감률 식에서 100이 아니라 100.0을 곱한 까닭은?",
        options: ["정수끼리 나누면 이 장터에서는 소수점 아래를 버려서", "100을 곱하면 오류가 나서", "ROUND는 100.0과만 쓸 수 있어서"],
        answer: 0,
        explain: "9장에서 본 정수 나눗셈이에요. 100.0을 곱하면 실수 셈이 되어 소수점 아래가 남고, ROUND로 첫째 자리까지 맞춰요.",
      },
      {
        type: "choice", concept: "change",
        q: "둘째 카드의 결과에서 2026-02의 pct_int와 pct는?",
        code: COUNT_PCT,
        options: ["-20과 -20.7", "-20.7과 -20.7", "-6과 -20.7"],
        answer: 0,
        explain: "29건에서 23건으로 6건 줄었어요. 600 ÷ 29를 정수로 나누면 소수점 아래를 버려 -20, 실수로 나누면 -20.7이에요. -6은 줄어든 건수예요.",
      },
      {
        type: "choice", concept: "change",
        q: "지난달 23건, 이번 달 30건이면 증감률(소수 첫째 자리)은?",
        options: ["30.4", "7", "-23.3"],
        answer: 0,
        explain: "늘어난 7건을 지난달 23건으로 나눠 100을 곱해요. 7은 늘어난 건수, -23.3은 거꾸로 이번 달로 나눈 값이에요. 2026-03이 바로 이 경우예요.",
      },
      {
        type: "choice", concept: "change",
        q: "달마다 주문 수와 지난달보다 늘어난 건수를 보인 결과는?",
        options: [
          { sql: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month)\nSELECT month, n,\n  n - LAG(n) OVER (\n    ORDER BY month) AS diff\nFROM m\nORDER BY month" },
          { sql: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month)\nSELECT month, n,\n  n - LEAD(n) OVER (\n    ORDER BY month) AS diff\nFROM m\nORDER BY month" },
          { sql: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month)\nSELECT month, n,\n  n - LAG(n) OVER (\n    ORDER BY n) AS diff\nFROM m\nORDER BY month" },
        ],
        answer: 0, tables: ["orders"],
        explain: "1월 빈칸, 2월 -6, 3월 7 … 12월 63인 표가 정답이에요. LEAD는 다음 달과 견주고, n 차례로 LAG하면 「지난달」이 아니에요.",
      },
      {
        type: "blank", concept: "change",
        q: "중간 표 p에 지난달 주문 수 prev가 붙게 빈자리를 채워 보세요.",
        code: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month),\np AS (\n  SELECT month, n,\n    ___(n) OVER (\n      ORDER BY month) AS prev\n  FROM m)\nSELECT * FROM p",
        chips: ["LAG", "LEAD", "SUM"],
        answer: 0,
        explain: "지난달은 바로 앞 행이라 LAG예요. LEAD는 다음 달, SUM은 그달까지 쌓인 주문 수예요.",
      },
      {
        type: "blank", concept: "change",
        q: "증감률이 소수 첫째 자리까지 나오게 빈자리를 채워 보세요.",
        code: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month),\np AS (\n  SELECT month, n,\n    LAG(n) OVER (\n      ORDER BY month) AS prev\n  FROM m)\nSELECT month,\n  ROUND((n - prev) * ___\n    / prev, 1) AS pct\nFROM p",
        chips: ["100.0", "100", "1.0"],
        answer: 0,
        explain: "100.0을 곱해야 실수로 나눠져요. 100이면 이 장터에서는 소수점 아래를 버린 -20, 1.0이면 백분율이 아닌 -0.2 같은 비율이에요.",
      },
      {
        id: "16-3-b1", type: "build", concept: "change",
        q: "달마다 주문 수와, 지난달보다 몇 건 늘었는지 보여 줘",
        cards: ["WITH m AS (SELECT", "strftime('%Y-%m', ordered_on)", "AS month, COUNT(*) AS n", "FROM orders GROUP BY month)", "SELECT month, n,", "n - LAG(n) OVER", "(ORDER BY month) AS diff", "FROM m"],
        extra: ["n - LEAD(n) OVER", "(ORDER BY n) AS diff"],
        tables: ["orders"],
        hints: [
          "중간 표에서 달마다 주문 수를 세고, 바깥에서 이번 달 수에서 지난달 수를 빼요.",
          "n - LAG(n) OVER 다음 (ORDER BY month) AS diff, 끝은 FROM m이에요.",
        ],
        explain: "2월 -6, 3월 7 … 12월 63건 늘었어요. LEAD면 다음 달과 견주고, n 차례면 「지난달」이 아니라 바로 적은 달과 견줘요.",
      },
      {
        id: "16-3-b2", type: "build", concept: "change",
        q: "달마다 주문 수가 지난달보다 몇 % 늘었는지 소수 첫째 자리까지 보여 줘",
        cards: ["WITH m AS (SELECT", "strftime('%Y-%m', ordered_on)", "AS month, COUNT(*) AS n", "FROM orders GROUP BY month),", "p AS (SELECT month, n,", "LAG(n) OVER (ORDER BY month)", "AS prev FROM m)", "SELECT month, ROUND((n - prev)", "* 100.0 / prev, 1) AS pct", "FROM p"],
        extra: ["* 100 / prev, 1) AS pct", "LEAD(n) OVER (ORDER BY month)"],
        tables: ["orders"],
        hints: [
          "달마다 세는 중간 표, 지난달 수를 붙이는 중간 표를 차례로 만들고, 바깥에서 비율을 셈해요.",
          "p 안에 LAG(n) OVER (ORDER BY month) AS prev, 바깥은 ROUND((n - prev) 다음 * 100.0 / prev, 1) AS pct예요.",
        ],
        explain: "대표 문제 「월별 매출과 증감률」과 같은 뼈대예요! 매출 대신 주문 수를 셌어요. 2월 -20.7 … 12월 103.3%. 100을 곱하면 정수 나눗셈으로 -20이 돼요.",
      },
      {
        type: "check", concept: "change",
        q: "16-3에서 배운 것으로 맞는 말은?",
        options: [
          "달마다 셈한 중간 표에 LAG로 지난달 값을 붙이고, (이번 − 지난) × 100.0 ÷ 지난으로 증감률을 낸다",
          "증감률은 이번 달 값에서 지난달 값을 뺀 것으로 끝난다",
          "첫 달의 증감률은 0%로 나온다",
        ],
        answer: 0,
        explain: "늘어난 만큼을 지난달로 나눠야 「몇 %」가 돼요. 첫 달은 지난달이 없어 빈칸이에요.",
      },
    ],
  },
  {
    id: "16-4", chapter: 16, title: "다른 데이터베이스의 날짜",
    goal: "MySQL·PostgreSQL의 날짜 함수를 이 장터 SQL과 짝 짓는다",
    summary: [
      "이 장터는 날짜를 글자로 둬요",
      "MySQL: DATE_FORMAT·DATEDIFF",
      "PostgreSQL: TO_CHAR·날짜 빼기",
    ],
    cards: [
      {
        say: "이 장터는 날짜를 글자로 두지만 MySQL·PostgreSQL은 보통 DATE라는 날짜 형으로 두고 함수 이름도 달라요. 아래는 MySQL! DATE_FORMAT이 strftime 일을, DATEDIFF가 날 수 세기를 해요.",
        show: "SELECT order_id,\n  DATE_FORMAT(ordered_on, '%Y-%m')\n    AS month,\n  ordered_on + INTERVAL 7 DAY\n    AS week_later,\n  DATEDIFF('2026-12-31', ordered_on)\n    AS days_left\nFROM orders\nWHERE customer_id = 7",
        dialect: "MySQL",
      },
      {
        say: "PostgreSQL에서는 TO_CHAR가 'YYYY-MM' 무늬로 연-월을 뽑아요. 날짜끼리 빼면 바로 사이 날 수! INTERVAL로 7일을 더하고, DATE_TRUNC는 'start of month'처럼 그달 첫날로 잘라요.",
        show: "SELECT order_id,\n  TO_CHAR(ordered_on, 'YYYY-MM')\n    AS month,\n  ordered_on + INTERVAL '7 days'\n    AS week_later,\n  DATE '2026-12-31' - ordered_on\n    AS days_left,\n  DATE_TRUNC('month', ordered_on)\n    AS month_start\nFROM orders\nWHERE customer_id = 7",
        dialect: "PostgreSQL",
      },
    ],
    items: [
      {
        type: "choice", concept: "datefunc",
        q: "MySQL의 DATE_FORMAT(ordered_on, '%Y-%m')과 같은 일을 하는 이 장터의 SQL은?",
        options: ["strftime('%Y-%m', ordered_on)", "date(ordered_on, '+1 month')", "JULIANDAY(ordered_on)"],
        answer: 0,
        explain: "둘 다 날짜에서 연-월 글자를 뽑아요. 무늬 '%Y-%m'도 같아요. date()는 날짜를 옮기고, JULIANDAY는 날 번호를 내요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "PostgreSQL의 TO_CHAR(ordered_on, 'YYYY-MM')과 같은 일을 하는 이 장터의 SQL은?",
        options: ["strftime('%Y-%m',\n  ordered_on)", "strftime('%d',\n  ordered_on)", "date(ordered_on,\n  'start of month')"],
        answer: 0,
        explain: "연-월 글자를 뽑는 일이에요. PostgreSQL은 무늬를 YYYY·MM으로, 이 장터는 %Y·%m으로 적어요. 그달 1일은 날짜라 '2026-02-01'처럼 일까지 나와요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "MySQL의 ordered_on + INTERVAL 7 DAY와 같은 일을 하는 이 장터의 SQL은?",
        options: ["date(ordered_on, '+7 days')", "ordered_on + 7", "strftime('%d', ordered_on) + 7"],
        answer: 0,
        explain: "7일 뒤 날짜예요. 이 장터에서 날짜 글자에 7을 그냥 더하면 앞의 2026만 읽어 2033이라는 숫자가 나와요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "MySQL의 DATEDIFF('2026-12-31', ordered_on)과 같은 일을 이 장터에서 하려면?",
        options: ["JULIANDAY(…)끼리 빼기", "날짜 글자끼리 그냥 빼기", "date()에 두 날짜 넣기"],
        answer: 0,
        explain: "DATEDIFF는 앞 날짜에서 뒤 날짜를 뺀 날 수예요. 이 장터에서는 JULIANDAY('2026-12-31') - JULIANDAY(ordered_on)이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "PostgreSQL에서 DATE 형 날짜끼리 빼면 무엇이 나올까요?",
        options: ["두 날짜 사이의 날 수", "언제나 오류", "연도끼리 뺀 값"],
        answer: 0,
        explain: "PostgreSQL은 날짜 형이 따로 있어 빼기만으로 날 수가 나와요. 이 장터는 날짜가 글자라 JULIANDAY로 바꿔서 빼요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "PostgreSQL의 DATE_TRUNC('month', ordered_on)과 비슷한 일을 하는 이 장터의 SQL은?",
        options: ["date(ordered_on,\n  'start of month')", "strftime('%m',\n  ordered_on)", "date(ordered_on,\n  '+1 month')"],
        answer: 0,
        explain: "둘 다 그달 첫날로 잘라요. strftime('%m')은 달 번호 글자만, '+1 month'는 한 달 뒤 날짜예요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "16-4 카드의 MySQL·PostgreSQL SQL을 이 장터에서 돌리면?",
        options: ["돌지 않는다(이 장터에 없는 함수라 단서가 나온다)", "MySQL 카드만 돈다", "같은 결과가 나온다"],
        answer: 0,
        explain: "그래서 보기 전용 카드였어요. DATE_FORMAT·TO_CHAR 같은 함수는 이 장터에 없어요. 데이터베이스마다 날짜 문법이 달라요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "날짜를 두는 방법으로 맞는 말은?",
        options: ["이 장터는 글자로, MySQL·PostgreSQL은 보통 DATE 형으로 둔다", "셋 다 날짜를 글자로만 둔다", "MySQL만 날짜를 둘 수 있다"],
        answer: 0,
        explain: "이 장터는 '2026-02-04' 같은 글자를 날짜 함수로 읽어요. 날짜 형이 따로 있는 데이터베이스는 함수 이름과 셈 방법이 달라요.",
      },
      {
        type: "blank", concept: "monthly",
        q: "PostgreSQL의 'YYYY-MM'과 같은 연-월이 나오게 빈자리를 채워 보세요.",
        code: "SELECT strftime(___, ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nGROUP BY month",
        chips: ["'%Y-%m'", "'YYYY-MM'", "'%m'"],
        answer: 0,
        explain: "이 장터의 무늬는 %Y·%m이에요. 'YYYY-MM'을 넣으면 글자가 그대로 나와 모든 주문이 한 묶음, '%m'은 연도 없이 달만 나와요.",
      },
      {
        id: "16-4-b1", type: "build", concept: "datefunc",
        q: "한가람(6번 손님)의 주문마다 바로 앞 주문과 며칠 떨어졌는지 보여 줘",
        cards: ["SELECT", "order_id, ordered_on,", "JULIANDAY(ordered_on)", "- JULIANDAY(LAG(ordered_on)", "OVER (ORDER BY ordered_on,", "order_id)) AS gap_days", "FROM", "orders", "WHERE", "customer_id = 6"],
        extra: ["- JULIANDAY(LEAD(ordered_on)", "- LAG(ordered_on)"],
        tables: ["orders"],
        hints: [
          "6번 손님 주문을 날짜 차례로 놓고, 지금 주문 날짜에서 바로 앞 주문 날짜를 날 번호로 빼요.",
          "JULIANDAY(ordered_on) 다음 - JULIANDAY(LAG(ordered_on), OVER (ORDER BY ordered_on, 와 order_id)) AS gap_days예요.",
        ],
        explain: "MySQL이라면 DATEDIFF로 할 일을 JULIANDAY로 했어요. 1월 26일 세 건은 같은 날이라 0, 28일 주문은 2일 뒤예요. LEAD는 다음 주문과 견줘요.",
      },
      {
        id: "16-4-b2", type: "build", concept: "monthly",
        q: "완료된 주문만 달마다 몇 건인지 보여 줘",
        cards: ["SELECT", "strftime('%Y-%m', ordered_on)", "AS month,", "COUNT(*) AS n", "FROM", "orders", "WHERE", "status = '완료'", "GROUP BY", "month"],
        extra: ["strftime('%Y', ordered_on)", "status = '취소'"],
        tables: ["orders"],
        hints: [
          "완료 주문만 남기고, 연-월 조각으로 묶어 세요.",
          "WHERE status = '완료', 그리고 strftime('%Y-%m', ordered_on) AS month로 GROUP BY month예요.",
        ],
        explain: "PostgreSQL이라면 TO_CHAR(ordered_on, 'YYYY-MM')로 할 일이에요. 1월 28건 … 12월 116건이에요. '%Y'면 한 해가 한 묶음, 취소면 1월 1건부터예요.",
      },
      {
        type: "check", concept: "datefunc",
        q: "16-4에서 배운 것으로 맞는 말은?",
        options: [
          "날짜 함수는 데이터베이스마다 이름이 달라, 이 장터의 strftime·date·JULIANDAY가 하는 일로 짝 지어 읽는다",
          "DATE_FORMAT은 이 장터에서도 그대로 돈다",
          "날짜 문법은 모든 데이터베이스에서 같다",
        ],
        answer: 0,
        explain: "연-월 뽑기, 며칠 뒤, 사이 날 수처럼 하는 일은 같고 이름만 달라요. 다른 데이터베이스를 만나면 하는 일로 찾아봐요.",
      },
    ],
  },
  {
    id: "16-5", chapter: 16, title: "16장 평가", isExam: true,
    goal: "날짜 셈, 달마다 묶기, 지난달 대비를 모두 써 본다",
    summary: [
      "date·JULIANDAY로 날짜 셈",
      "strftime('%Y-%m')으로 달마다",
      "LAG + × 100.0 ÷ 지난달 = 증감률",
    ],
    cards: [
      {
        say: "16장 정리! date()로 며칠 뒤, JULIANDAY로 사이 날 수, strftime으로 달·요일 조각, 그 조각으로 묶고 LAG로 지난달과 견줬어요. 아래는 대표 문제 「월별 매출과 증감률」이에요!",
        sql: MARKET,
      },
    ],
    items: [
      {
        type: "choice", concept: "datefunc",
        q: "이 SQL의 결과로 나오는 값은?",
        code: "SELECT date('2026-02-23', '+7 days')\n  AS later",
        options: ["2026-03-02", "2026-02-30", "2026-03-23"],
        answer: 0,
        explain: "2월은 28일까지라 2월 23일의 7일 뒤는 3월 2일이에요. date()가 달 넘김을 셈해요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "2월 1일부터 3월 1일까지 며칠인지 셈한 이 SQL의 결과는?",
        code: "SELECT JULIANDAY('2026-03-01')\n  - JULIANDAY('2026-02-01') AS days",
        options: ["28", "30", "1"],
        answer: 0,
        explain: "2026년 2월은 28일까지라 28일이에요. JULIANDAY끼리 빼면 사이 날 수예요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "2026년 12월 25일의 요일 번호를 뽑은 이 SQL의 결과는?",
        code: "SELECT strftime('%w', '2026-12-25')\n  AS wd",
        options: ["5", "25", "12"],
        answer: 0,
        explain: "그날은 금요일이라 5예요(0 일요일 … 6 토요일). 25는 일, 12는 달이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "이 장터에서 이 SQL의 결과는?",
        code: "SELECT COUNT(*) AS n\nFROM orders\nWHERE strftime('%m', ordered_on)\n  = 12",
        options: ["0", "124", "591"],
        answer: 0,
        explain: "strftime은 '12'라는 글자를 내서 숫자 12와 같지 않아요(이 장터에서는). '12'로 감싸야 12월 124건이에요.",
      },
      {
        type: "choice", concept: "monthly",
        q: "주문을 달마다 묶을 때 GROUP BY에 쓸 조각은?",
        options: ["strftime('%Y-%m', ordered_on)", "strftime('%d', ordered_on)", "date(ordered_on, '+1 month')"],
        answer: 0,
        explain: "연-월 조각이 같은 주문끼리 한 묶음이 돼요. '%d'는 일마다, date(…, '+1 month')는 날짜 하나하나라 날마다 묶여요.",
      },
      {
        type: "choice", concept: "monthly",
        q: "완료된 주문만 달마다 센 결과는?",
        options: [
          { sql: "SELECT strftime('%Y-%m', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nWHERE status = '완료'\nGROUP BY month\nORDER BY month" },
          { sql: "SELECT strftime('%Y-%m', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nWHERE status = '취소'\nGROUP BY month\nORDER BY month" },
          { sql: "SELECT strftime('%Y-%m', ordered_on)\n    AS month,\n  COUNT(*) AS n\nFROM orders\nGROUP BY month\nORDER BY month" },
        ],
        answer: 0,
        explain: "1월 28건, 2월 21건으로 시작하는 표가 정답이에요. 취소만 세면 1월 1건, 조건이 없으면 1월 29건이에요.",
      },
      {
        type: "choice", concept: "change",
        q: "대표 문제의 결과에서 2026-12의 pct 값은?",
        code: MARKET,
        options: ["147", "14036", "103.3"],
        answer: 0,
        explain: "11월 5682에서 12월 14036엽전으로 147% 늘었어요. 14036은 12월 매출, 103.3은 주문 수의 증감률이에요.",
      },
      {
        type: "choice", concept: "change",
        q: "증감률에서 * 100.0 대신 * 100을 곱하면?",
        options: ["이 장터에서는 정수 나눗셈이 되어 소수점 아래가 버려진다", "오류가 난다", "결과가 똑같다"],
        answer: 0,
        explain: "sales·prev·100이 모두 정수라 나눗셈의 소수점 아래가 사라져요(9장). 100.0을 곱하면 실수로 셈해요.",
      },
      {
        type: "choice", concept: "change",
        q: "대표 문제에서 2026-01의 pct가 빈칸(NULL)인 까닭은?",
        options: ["지난달이 없어 prev가 빈칸이고, 빈칸과의 셈은 빈칸이라서", "1월은 완료 주문이 없어서", "ROUND가 1월을 빼서"],
        answer: 0,
        explain: "LAG는 앞 행이 없으면 빈칸이에요. 첫 달은 견줄 지난달이 없어요.",
      },
      {
        type: "choice", concept: "change",
        q: "지난달 매출이 200엽전, 이번 달이 150엽전이면 증감률은?",
        options: ["-25.0", "-50.0", "33.3"],
        answer: 0,
        explain: "50엽전 줄어든 것을 지난달 200으로 나누면 -25%예요. -50은 줄어든 엽전, 33.3은 이번 달로 나눈 값이에요.",
      },
      {
        type: "choice", concept: "datefunc",
        q: "PostgreSQL의 TO_CHAR(ordered_on, 'YYYY-MM')이 하는 일과 같은 이 장터의 SQL은?",
        options: ["strftime('%Y-%m', ordered_on)", "JULIANDAY(ordered_on)", "date(ordered_on, '+7 days')"],
        answer: 0,
        explain: "둘 다 날짜에서 연-월 글자를 뽑아요. 함수 이름과 무늬 적는 법만 달라요.",
      },
      {
        type: "blank", concept: "change",
        q: "지난달 주문 수 prev가 붙게 빈자리를 채워 보세요.",
        code: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  GROUP BY month)\nSELECT month, n,\n  LAG(n) OVER (\n    ORDER BY ___) AS prev\nFROM m",
        chips: ["month", "n", "prev"],
        answer: 0,
        explain: "달 차례로 줄 세워야 바로 앞 행이 지난달이에요. n 차례면 주문 수가 바로 적은 달이 붙고, prev는 아직 없는 이름이라 단서가 나와요.",
      },
      {
        id: "16-5-b1", type: "build", concept: "change",
        q: "달마다 주문 수가 지난달보다 몇 % 늘었는지 소수 첫째 자리까지 보여 줘",
        cards: ["WITH m AS (SELECT", "strftime('%Y-%m', ordered_on)", "AS month, COUNT(*) AS n", "FROM orders GROUP BY month),", "p AS (SELECT month, n,", "LAG(n) OVER (ORDER BY month)", "AS prev FROM m)", "SELECT month, ROUND((n - prev)", "* 100.0 / prev, 1) AS pct", "FROM p"],
        extra: ["* 100 / prev, 1) AS pct", "LAG(n) OVER (ORDER BY n)"],
        tables: ["orders"],
        hints: [
          "달마다 세고, 지난달 수를 붙이고, 늘어난 만큼을 지난달로 나눠 100을 곱해요.",
          "p 안에 LAG(n) OVER (ORDER BY month) AS prev, 바깥은 * 100.0 / prev, 1) AS pct예요.",
        ],
        explain: "대표 문제 「월별 매출과 증감률」과 같은 뼈대를 다시 놓았어요! 2월 -20.7 … 12월 103.3%. * 100이면 -20처럼 잘리고, n 차례로 LAG하면 지난달이 아니에요.",
      },
      {
        id: "16-5-b2", type: "build", concept: "datefunc",
        q: "무쇠(7번 손님)의 주문마다 바로 앞 주문과 며칠 떨어졌는지 보여 줘",
        cards: ["SELECT", "order_id, ordered_on,", "JULIANDAY(ordered_on)", "- JULIANDAY(LAG(ordered_on)", "OVER (ORDER BY ordered_on,", "order_id)) AS gap_days", "FROM", "orders", "WHERE", "customer_id = 7"],
        extra: ["- JULIANDAY(LEAD(ordered_on)", "+ JULIANDAY(LAG(ordered_on)"],
        tables: ["orders"],
        hints: [
          "7번 손님 주문을 날짜 차례로 놓고, 바로 앞 주문 날짜를 날 번호로 바꿔 빼요.",
          "JULIANDAY(ordered_on) 다음 - JULIANDAY(LAG(ordered_on), 그리고 OVER 덩어리 둘이에요.",
        ],
        explain: "빈칸, 5, 3, 11일이에요. LEAD면 다음 주문과 견줘 음수, 더하면 날 번호 둘의 합이 나와요.",
      },
      {
        id: "16-5-b3", type: "build", concept: "monthly",
        q: "달마다 주문 수를 많은 달부터 보여 줘. 수가 같으면 이른 달부터",
        cards: ["SELECT", "strftime('%Y-%m', ordered_on)", "AS month,", "COUNT(*) AS n", "FROM", "orders", "GROUP BY", "month", "ORDER BY", "n DESC, month"],
        extra: ["n, month", "strftime('%m-%d', ordered_on)"],
        tables: ["orders"],
        hints: [
          "연-월 조각으로 묶어 세고, 센 수가 큰 달부터 줄 세워요. 같은 수는 달 차례로요.",
          "GROUP BY month 다음 ORDER BY, 그리고 n DESC, month 카드예요.",
        ],
        explain: "12월 124건, 11월 61건, 7월 59건 … 2월 23건이에요. 5월·9월 39건, 8월·10월 47건이 같아 month를 둘째 기준으로 달았어요.",
      },
      {
        type: "check", concept: "change",
        q: "16장에서 배운 것으로 맞는 말은?",
        options: [
          "날짜를 date·JULIANDAY로 셈하고, strftime으로 달마다 묶은 뒤 LAG로 지난달과 견줘 증감률을 낸다",
          "이 장터의 날짜는 숫자라서 그냥 빼면 날 수가 나온다",
          "달마다 묶으려면 ordered_on으로 GROUP BY 한다",
        ],
        answer: 0,
        explain: "분석 도깨비 세 걸음째 끝! 실무에서는 이 SQL로 쇼핑몰의 주문 표에서 월별 매출 보고서와 전월 대비 증감률을 만들어요.",
      },
    ],
  },
];

// 매일 도전 틀 (쓰기 안내 6절). 16장을 끝낸 학습자에게 값을 바꿔 가며 나온다.
// - 16-T1 C: 주문이 있는 손님, D: 2~9일. date(정답) / JULIANDAY는 날 번호, strftime은 무늬 자리에 날짜가 들어가 빈칸.
// - 16-T2 C: 주문이 있는 손님. 연-월(정답) / '%Y' 한 해 묶음 / '%m-%d' 날마다 — 열 값의 모양이 달라 보기가 겹치지 않는다.
// - 16-T3 MM: 시작 달 01~10(그달부터 끝까지 달마다). LAG(정답) / LEAD는 다음 달, SUM은 쌓인 수.
export const TEMPLATES = [
  {
    id: "16-T1", concept: "datefunc", type: "blank",
    q: "{C}번 손님의 주문마다 {D}일 뒤 날짜가 나오게 빈자리를 채워 보세요.",
    sql: "SELECT order_id, ordered_on,\n  ___(ordered_on, '+{D} days')\n    AS later\nFROM orders\nWHERE customer_id = {C}",
    chips: ["date", "JULIANDAY", "strftime"],
    answer: 0,
    vars: { C: [1, 3, 4, 6, 7, 8, 13, 17, 18], D: { min: 2, max: 9 } },
    explain: "날짜를 옮기는 함수는 date예요. JULIANDAY는 날 번호(숫자)를 내고, strftime은 첫 자리에 무늬가 와야 해요.",
  },
  {
    id: "16-T2", concept: "monthly", type: "choice",
    q: "이 SQL의 결과로 알맞은 표는?",
    sql: "SELECT strftime('%Y-%m', ordered_on)\n    AS month, COUNT(*) AS n\nFROM orders\nWHERE customer_id = {C}\nGROUP BY month",
    wrong: [
      "SELECT strftime('%Y', ordered_on)\n    AS month, COUNT(*) AS n\nFROM orders\nWHERE customer_id = {C}\nGROUP BY month",
      "SELECT strftime('%m-%d', ordered_on)\n    AS month, COUNT(*) AS n\nFROM orders\nWHERE customer_id = {C}\nGROUP BY month",
    ],
    vars: { C: [1, 2, 3, 4, 6, 7, 8, 13, 17, 18] },
    explain: "{C}번 손님의 주문을 연-월 조각으로 묶어 달마다 세요. '%Y'면 한 해 한 묶음, '%m-%d'면 날마다 묶여요.",
  },
  {
    id: "16-T3", concept: "change", type: "blank",
    q: "2026-{MM}부터 달마다 주문 수 옆에 지난달 주문 수가 붙게 빈자리를 채워 보세요.",
    sql: "WITH m AS (\n  SELECT strftime('%Y-%m',\n      ordered_on) AS month,\n    COUNT(*) AS n\n  FROM orders\n  WHERE ordered_on >= '2026-{MM}-01'\n  GROUP BY month)\nSELECT month, n,\n  ___(n) OVER (\n    ORDER BY month) AS prev\nFROM m",
    chips: ["LAG", "LEAD", "SUM"],
    answer: 0,
    vars: { MM: ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10"] },
    explain: "지난달은 달 차례로 바로 앞 행이라 LAG예요. 첫 달은 앞 행이 없어 빈칸이에요. LEAD는 다음 달, SUM은 쌓인 수예요.",
  },
];
