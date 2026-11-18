// 11장 「표 잇기 ②」 (설계 §6: LEFT JOIN, 여러 표 잇기, 짝 없는 행 / 장터 예: 한 번도 안 산 손님).
// 쓰기 안내: docs/lesson-writing-guide.md · 점검: node tests/content.js --chapter 11
// 11장 낱말은 10장까지에 LEFT·OUTER(판정 R23, LEFT OUTER JOIN)를 더한 것이다. OUTER는 11-1 둘째 카드에서 보여 준다.
// - 장터 예 「한 번도 안 산 손님」(11-2-b1·11-5-b1): SELECT c.name FROM customers c LEFT JOIN orders o
//   ON c.customer_id = o.customer_id WHERE o.order_id IS NULL → 임바다(11)·표다솜(34)·돌쇠(49) 3명.
//   7장(「이런 손님은 11장에서」)과 10장(「남기는 LEFT JOIN은 11장」, 「11장 대표 문제」)의 약속을 갚는다.
// - 확인한 값(data/market.sql, openEngine):
//   주문 없는 손님 3명: 임바다(사람, 개울마을)·표다솜(사람, 은행나무마을, 나이 빈칸)·돌쇠(도깨비, 은행나무마을, 나이 빈칸).
//   안 팔린 물건 2가지: 꿀떡(10번, 2번 가게 여우골 떡방, 주인 금순, 8엽전)·보따리(30번, 6번 가게 바람 보따리, 주인 오영감, 16엽전).
//   customers LEFT JOIN orders = 594행(591 + 3), items LEFT JOIN order_items = 1243행(1241 + 2).
//   손님 30·34·36번: 백설 주문 1건(183), 표다솜 0건, 보람 2건(234·271) → LEFT JOIN 4행, JOIN 3행.
//   9월 첫 손님(first_visit LIKE '2026-09%'): 정다온 2·굴렁이 6·이도윤 1·윤보리 8·돌쇠 0 → LEFT JOIN 18행, JOIN 17행.
//   은행나무마을 9명: COUNT(*)/COUNT(o.order_id) = 박서연 32/32·남이슬 23/23·소란이 28/28·오이든 14/14·백설 1/1·
//     표다솜 1/0·보람 2/2·돌쇠 1/0·산돌이 3/3. 취소 수(ON에 AND o.status = '취소'): 박서연 3·소란이 6·오이든 2, 나머지 6명 0.
//     같은 조건을 WHERE에 두면 3행(박서연·소란이·오이든). 세 표 LEFT JOIN 수량 합(취소 포함): 남이슬 78·돌쇠 0·박서연 96·
//     백설 4·보람 5·산돌이 16·소란이 101·오이든 43·표다솜 0. 둘째를 JOIN으로 쓰면 7행(표다솜·돌쇠 빠짐).
//   2번 가게 물건 팔린 수량 SUM(oi.qty): 인절미 108·송편 67·약과 70·식혜 46·꿀떡 NULL(COALESCE면 0). 팔린 횟수(내역 행) 66·45·46·29·0.
//   취소한 적 없는 손님 32명(60 − 취소한 적 있는 28, 주문 없는 3명 포함). 완료 주문이 없는 손님은 주문 없는 3명과 같다.
//   한 번에 3개씩(qty = 3) 주문된 적 없는 물건 12가지: 꿀떡·보따리와 공방(7·8번) 물건 10가지.
//   물건·손님마다 묶을 때는 번호와 이름으로 함께 묶는다(판정 R46: GROUP BY c.customer_id, c.name / i.item_id, i.name).
//   지금 데이터는 이름이 모두 달라 이름만으로도 결과가 같지만, 이름이 같은 손님이 있을 수 있어 이름만으로 묶는 버릇을 들이지 않는다.
//   여러 열 GROUP BY는 11-3 첫 카드에서 처음 보여 준다. 조립은 「i.item_id, i.name」 구절 카드 한 장.
//   묶지 않은 열을 SELECT에 놓는 모양은 7·8장대로 쓰지 않는다.
// - 엔진마다 다른 것(판정 R36): RIGHT JOIN·FULL OUTER JOIN은 낱말 목록 밖(UNTAUGHT)이라 SQL에 쓰지 않고 해설 글로만 말한다.
//   이 장터의 실행기(sql.js 1.15.2)는 SQLite 3.54.0(SELECT sqlite_version()으로 확인)이라 둘 다 돌지만, SQLite는 3.39.0 전에는
//   RIGHT·FULL JOIN이 없었고 MySQL에는 FULL OUTER JOIN이 없다. 그래서 「옛 SQLite처럼 못 쓰는 곳이 있어 표 차례를 바꾼 LEFT JOIN을
//   쓴다」로만 쓴다. LEFT JOIN이 왼쪽 행을 모두 남기는 것, 짝 없는 칸이 NULL인 것, WHERE의 오른쪽 표 조건이 빈칸 행을 거르는 것,
//   COUNT(열)·SUM의 빈칸 규칙은 어디서나 같아 붙이지 않는다.
// - 조립 카드(판정 R38·R40, 10장 JOIN 카드 줄): SELECT·FROM·WHERE·GROUP BY·HAVING은 한 장씩. 표와 별칭은 한 장(「customers c」).
//   「LEFT JOIN order_items oi」·「ON i.item_id = oi.item_id」는 30칸 안이라 한 장씩. 손님 ON 조건 「ON c.customer_id = o.customer_id」는
//   32칸이라 「ON」과 조건 두 장. 11-1-b1·11-2-b1은 LEFT를 낱장으로 두어 JOIN 앞에 놓게 한다(빼면 INNER가 되어 결과가 달라짐).
//   ON에 붙이는 오른쪽 표 조건은 「AND o.status = '취소'」처럼 AND까지 한 장(10장 「ON 조건」 한 장과 같은 생각) — 그래서 WHERE 뒤에
//   놓으면 「WHERE o.order_id IS NULL AND o.status = '취소'」로 0행이 되어, 학습자가 함정 자리를 카드로 직접 겪는다.
// - 헷갈림 카드는 점이 든 이름(i.name)이나 조건·셈 구절이라 표 이름 뒤에 끼워도 별칭으로 읽히지 않는다(R26·R33).
//   INNER 낱장 카드는 LEFT 자리에 놓으면 짝 없는 행이 빠지고, 다른 자리에 끼우면 오류다.
export const CHAPTER = { id: 11, title: "표 잇기 ②" };

export const LESSONS = [
  {
    id: "11-1", chapter: 11, title: "LEFT JOIN으로 남기기",
    goal: "LEFT JOIN으로 왼쪽 표의 행을 모두 남기고 빈칸을 읽는다",
    summary: [
      "LEFT JOIN은 왼쪽 표 행을 모두 남겨요",
      "짝 없는 행의 오른쪽 열은 빈칸(NULL)",
      "LEFT OUTER JOIN도 같은 뜻이에요",
    ],
    cards: [
      {
        say: "10장 JOIN은 짝 없는 행을 뺐죠? LEFT JOIN(레프트 조인)은 FROM 쪽 표, 곧 왼쪽 표의 행을 모두 남겨요. 아래 표다솜은 주문이 없어서 order_id 칸이 빈칸(NULL)이에요. 6장의 그 빈칸!",
        sql: "SELECT c.name, o.order_id\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (30, 34, 36)",
      },
      {
        say: "왼쪽은 FROM 뒤 표, 오른쪽은 LEFT JOIN 뒤 표예요. LEFT OUTER JOIN이라 써도 같고 OUTER(아우터)는 빼도 돼요. 손님 60명을 모두 남기니 주문 591행에 짝 없는 손님 3명이 더해져 594행!",
        sql: "SELECT COUNT(*) AS n\nFROM customers c\nLEFT OUTER JOIN orders o\n  ON c.customer_id = o.customer_id",
      },
    ],
    items: [
      {
        type: "choice", concept: "leftjoin",
        q: "LEFT JOIN에서 오른쪽 표에 짝이 없는 왼쪽 행은 어떻게 될까요?",
        options: ["남고, 오른쪽 표의 열은 빈칸(NULL)이 된다", "결과에서 빠진다", "오른쪽 표의 아무 행과 짝지어 남는다"],
        answer: 0,
        explain: "LEFT JOIN은 왼쪽 행을 하나도 버리지 않아요. 붙일 짝이 없으면 오른쪽 칸을 빈칸으로 두고 남겨요. 빠지는 건 10장 INNER JOIN이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "FROM customers c LEFT JOIN orders o …에서 행이 모두 남는 표는?",
        options: ["customers", "orders", "두 표 중 행이 많은 표"],
        answer: 0,
        explain: "FROM 뒤에 적은 customers가 왼쪽 표예요. 손님은 주문이 있든 없든 모두 남아요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "이 SQL 결과에서 표다솜의 order_id는?",
        code: "SELECT c.name, o.order_id\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (30, 34, 36)",
        options: ["NULL", "0", "34"],
        answer: 0,
        explain: "표다솜은 주문이 없어 붙일 주문 행이 없어요. 그래서 주문 쪽 칸이 빈칸(NULL)이에요. 34는 표다솜의 손님 번호예요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "이 SQL의 결과는 몇 행일까요?",
        code: "SELECT c.name, o.order_id\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (30, 34, 36)",
        options: ["4행", "3행", "2행"],
        answer: 0,
        explain: "백설 주문 1행, 표다솜 빈칸 1행, 보람 주문 2행으로 4행이에요. JOIN이었다면 표다솜이 빠져 3행이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "손님 표에 주문 표를 LEFT JOIN으로 이어 센 행 수는?",
        code: "SELECT COUNT(*) AS n\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id",
        options: ["594", "591", "60"],
        answer: 0,
        explain: "주문 591건은 저마다 손님과 짝이 되고, 주문 없는 손님 3명이 빈칸 행으로 하나씩 더해져 594예요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "LEFT JOIN과 LEFT OUTER JOIN의 관계는?",
        options: ["같은 뜻이다(OUTER는 빼고 써도 된다)", "LEFT OUTER JOIN만 짝 없는 행을 남긴다", "LEFT OUTER JOIN은 오른쪽 표를 모두 남긴다"],
        answer: 0,
        explain: "OUTER는 「짝 없는 행도 남기는 바깥 조인」이라는 이름표일 뿐이에요. 대부분 줄여서 LEFT JOIN으로 써요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "FROM orders o LEFT JOIN customers c …로 차례를 바꾸면 주문 없는 손님 3명은?",
        options: ["나오지 않는다", "빈칸 행으로 나온다", "오류가 난다"],
        answer: 0,
        explain: "이제 왼쪽은 주문 표라 주문 591행이 남고, 주문 없는 손님은 아예 없어요. 오른쪽을 남기는 RIGHT JOIN은 옛 SQLite처럼 못 쓰는 곳이 있어, 차례를 바꾼 LEFT JOIN을 써요.",
      },
      {
        type: "blank", concept: "leftjoin",
        q: "주문이 없는 손님도 남게 빈자리를 채워 보세요.",
        code: "SELECT c.name, o.order_id\nFROM customers c\n___ JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (30, 34, 36)",
        chips: ["LEFT", "INNER", "ON"],
        answer: 0,
        explain: "LEFT를 붙이면 표다솜이 빈칸 행으로 남아요. INNER면 짝 없는 표다솜이 빠지고, ON은 JOIN 앞에 올 수 없어 단서가 나와요.",
      },
      {
        type: "order", concept: "leftjoin",
        q: "34번 손님의 이름과 주문 번호를, 주문이 없어도 보게 줄을 놓아 보세요.",
        lines: ["SELECT c.name, o.order_id", "FROM customers c", "LEFT JOIN orders o", "ON c.customer_id = o.customer_id", "WHERE c.customer_id = 34"],
        expect: "name | order_id\n표다솜 | NULL",
        explain: "LEFT JOIN … ON도 10장 JOIN처럼 FROM 바로 뒤예요. 표다솜은 주문이 없어도 빈칸과 함께 한 행으로 남았어요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "34·36번 손님의 이름과 주문 번호를, 주문이 없어도 남겨 보인 결과는?",
        options: [
          { sql: "SELECT c.name, o.order_id\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (34, 36)" },
          { sql: "SELECT c.name, o.order_id\nFROM customers c\nJOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (34, 36)" },
          { sql: "SELECT c.name, o.order_id\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.order_id\nWHERE c.customer_id IN (34, 36)" },
        ],
        answer: 0, tables: ["customers", "orders"],
        explain: "표다솜은 빈칸, 보람은 주문 234·271번인 3행이 정답이에요. JOIN이면 표다솜이 빠지고, 주문 번호와 맞대면 엉뚱한 주문이 붙어요.",
      },
      {
        id: "11-1-b1", type: "build", concept: "leftjoin",
        q: "9월에 처음 온 손님의 이름과 주문 번호를 보여 줘. 주문 없는 손님도 빠짐없이",
        cards: ["SELECT", "c.name, o.order_id", "FROM", "customers c", "LEFT", "JOIN orders o", "ON", "c.customer_id = o.customer_id", "WHERE", "c.first_visit LIKE '2026-09%'"],
        extra: ["INNER", "o.ordered_on LIKE '2026-09%'"],
        tables: ["customers", "orders"],
        hints: [
          "손님 표를 왼쪽에 두고 주문 표를 이어요. 짝 없는 손님도 남기는 JOIN이 필요해요.",
          "SELECT c.name, o.order_id 다음에 FROM customers c, LEFT, JOIN orders o, ON 짝 조건, WHERE 첫 방문 조건이에요.",
        ],
        explain: "9월 첫 손님 5명이 모두 남아 18행이에요. 돌쇠는 주문이 없어 order_id가 빈칸이에요. INNER면 돌쇠가 빠지고, 주문 날짜로 거르면 9월 주문만 남아요.",
      },
      {
        id: "11-1-b2", type: "build", concept: "leftjoin",
        q: "물건 표에 주문 내역 표를 LEFT JOIN으로 이은 행 수를 n이라는 이름으로 보여 줘",
        cards: ["SELECT", "COUNT(*) AS n", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id"],
        extra: ["JOIN order_items oi", "ON i.item_id = oi.order_id"],
        tables: ["items", "order_items"],
        hints: [
          "물건을 왼쪽에 두어 모두 남기고, 물건 번호로 주문 내역과 짝을 지어 행을 세요.",
          "COUNT(*) AS n, FROM items i, LEFT JOIN order_items oi, ON i.item_id = oi.item_id예요.",
        ],
        explain: "1243행이에요. 내역 1241행에 짝 없는 꿀떡·보따리가 빈칸 행 하나씩 더해졌어요. JOIN이면 1241행이에요.",
      },
      {
        type: "check", concept: "leftjoin",
        q: "11-1에서 배운 것으로 맞는 말은?",
        options: [
          "LEFT JOIN은 왼쪽 표의 행을 모두 남기고, 짝 없는 오른쪽 칸은 빈칸이다",
          "LEFT JOIN은 두 표의 행을 모두 남긴다",
          "LEFT JOIN은 짝 없는 행만 남긴다",
        ],
        answer: 0,
        explain: "남는 건 왼쪽 표(FROM 쪽)예요. 짝이 있으면 짝과 붙고, 없으면 오른쪽 칸이 빈칸인 한 행으로 남아요.",
      },
    ],
  },
  {
    id: "11-2", chapter: 11, title: "짝 없는 행 찾기",
    goal: "LEFT JOIN 뒤 IS NULL로 짝 없는 행만 골라낸다",
    summary: [
      "LEFT JOIN 뒤 오른쪽 열 IS NULL",
      "한 번도 안 산 손님은 3명이에요",
      "안 팔린 물건은 꿀떡과 보따리",
    ],
    cards: [
      {
        say: "11장 대표 문제 「한 번도 안 산 손님」이에요! LEFT JOIN으로 손님을 모두 남기면 주문 없는 손님만 order_id가 빈칸이죠? 그 빈칸을 6장 IS NULL로 골라요. 7장에서 미룬 3명이 나와요!",
        sql: "SELECT c.customer_id, c.name\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE o.order_id IS NULL",
      },
      {
        say: "같은 무늬로 한 번도 안 팔린 물건도 찾아요. 빈칸을 볼 열은 오른쪽 표에서 원래 빈칸이 없는 번호 열이 좋아요. 그래야 짝이 없어서 생긴 빈칸만 걸려요.",
        sql: "SELECT i.item_id, i.name, i.shop_id\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE oi.order_id IS NULL",
      },
    ],
    items: [
      {
        type: "choice", concept: "unmatched",
        q: "LEFT JOIN orders o 뒤 WHERE o.order_id IS NULL은 어떤 행을 남길까요?",
        options: ["주문 표에 짝이 없는 손님 행", "주문 번호가 0인 행", "취소된 주문의 행"],
        answer: 0,
        explain: "짝이 있는 행은 o.order_id에 주문 번호가 있어요. 빈칸인 건 짝이 없어 LEFT JOIN이 채운 행뿐이에요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "이 SQL의 결과는 몇 행일까요?",
        code: "SELECT c.customer_id, c.name\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE o.order_id IS NULL",
        options: ["3행", "57행", "60행"],
        answer: 0,
        explain: "임바다·표다솜·돌쇠 3명이에요. 57은 주문한 적 있는 손님 수, 60은 전체 손님 수예요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "한 번도 안 팔린 물건은?",
        options: ["꿀떡과 보따리", "메밀전·한지·장승", "짚신"],
        answer: 0, tables: ["items", "order_items"],
        explain: "주문 내역에 짝이 없는 물건은 꿀떡과 보따리예요. 메밀전·한지·장승은 재고 칸이 빈칸인 물건, 짚신은 재고가 0인 물건이에요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "IS NULL 대신 WHERE o.order_id = NULL로 쓰면?",
        options: ["0행이 나온다", "주문 없는 손님 3명이 나온다", "오류가 난다"],
        answer: 0,
        explain: "6장에서 봤듯 빈칸과 = 로 견주면 참이 되지 않아요. 그래서 한 행도 안 남아요. 빈칸은 늘 IS NULL로 골라요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "IS NULL 대신 IS NOT NULL을 쓰면 무엇이 남을까요?",
        options: ["짝이 있는 행만 남아 JOIN과 같은 결과", "짝 없는 행만 남는다", "손님 60명이 한 번씩 남는다"],
        answer: 0,
        explain: "빈칸 행을 빼면 짝이 맞은 591행만 남아, 10장 INNER JOIN과 같아져요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "10장의 JOIN(INNER JOIN)으로는 한 번도 안 산 손님을 찾을 수 없는 까닭은?",
        options: ["짝 없는 손님이 결과에서 이미 빠져서", "JOIN 뒤에는 WHERE를 쓸 수 없어서", "JOIN은 손님 표를 읽지 못해서"],
        answer: 0,
        explain: "INNER JOIN 결과에는 짝 있는 손님만 있어서 거를 대상이 없어요. 먼저 LEFT JOIN으로 남겨야 IS NULL로 고를 수 있어요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "LEFT JOIN orders o 뒤, 짝 없는 행을 IS NULL로 고를 때 보기 좋은 열은?",
        options: ["o.order_id", "c.customer_id", "c.age"],
        answer: 0,
        explain: "o.order_id는 주문 표에서 늘 값이 있어, 빈칸이면 짝이 없다는 뜻이에요. c.customer_id는 왼쪽 표라 늘 차 있고, c.age는 나이 모르는 손님이 걸려요.",
      },
      {
        type: "blank", concept: "unmatched",
        q: "한 번도 주문하지 않은 손님만 남게 빈자리를 채워 보세요.",
        code: "SELECT c.customer_id, c.name\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE o.order_id ___",
        chips: ["IS NULL", "= NULL", "IS NOT NULL"],
        answer: 0,
        explain: "빈칸은 IS NULL로 골라요. = NULL은 0행, IS NOT NULL은 짝 있는 591행이에요.",
      },
      {
        type: "blank", concept: "unmatched",
        q: "한 번도 안 팔린 물건만 남게 빈자리를 채워 보세요.",
        code: "SELECT i.item_id, i.name\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE ___ IS NULL",
        chips: ["oi.order_id", "i.stock", "i.item_id"],
        answer: 0,
        explain: "오른쪽 표 주문 내역의 열이 빈칸인지 봐요. i.stock은 재고 모르는 물건, i.item_id는 왼쪽 표라 늘 차 있어 0행이에요.",
      },
      {
        type: "order", concept: "unmatched",
        q: "한 번도 안 팔린 물건의 이름을 보게 줄을 놓아 보세요.",
        lines: ["SELECT i.name", "FROM items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "WHERE oi.order_id IS NULL"],
        explain: "LEFT JOIN으로 물건을 모두 남긴 다음에 WHERE로 빈칸 행만 골라요. 꿀떡과 보따리가 나와요.",
      },
      {
        id: "11-2-b1", type: "build", concept: "unmatched",
        q: "한 번도 주문하지 않은 손님의 이름을 보여 줘",
        cards: ["SELECT", "c.name", "FROM", "customers c", "LEFT", "JOIN orders o", "ON", "c.customer_id = o.customer_id", "WHERE", "o.order_id IS NULL"],
        extra: ["o.order_id = NULL", "c.age IS NULL"],
        tables: ["customers", "orders"],
        hints: [
          "손님을 모두 남기게 주문 표를 잇고, 주문 쪽 칸이 빈 손님만 골라요.",
          "LEFT, JOIN orders o, ON 짝 조건 다음에 WHERE o.order_id IS NULL이에요.",
        ],
        explain: "11장의 대표 문제예요! 임바다·표다솜·돌쇠가 나왔어요. = NULL이면 0행, c.age IS NULL이면 나이 모르는 손님이 걸려요.",
      },
      {
        id: "11-2-b2", type: "build", concept: "unmatched",
        q: "한 번도 팔린 적 없는 물건의 이름을 보여 줘",
        cards: ["SELECT", "i.name", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "WHERE", "oi.order_id IS NULL"],
        extra: ["oi.order_id IS NOT NULL", "JOIN order_items oi", "i.stock IS NULL"],
        tables: ["items", "order_items"],
        hints: [
          "물건을 모두 남기게 주문 내역을 잇고, 내역 쪽 칸이 빈 물건만 골라요.",
          "LEFT JOIN order_items oi와 ON 조건 다음에 WHERE oi.order_id IS NULL이에요.",
        ],
        explain: "꿀떡과 보따리예요. JOIN이면 짝 없는 물건이 먼저 빠져 0행, i.stock IS NULL이면 재고 모르는 물건이 걸려요.",
      },
      {
        type: "check", concept: "unmatched",
        q: "11-2에서 배운 것으로 맞는 말은?",
        options: [
          "LEFT JOIN으로 남긴 뒤 오른쪽 열 IS NULL로 짝 없는 행을 찾는다",
          "INNER JOIN 뒤 IS NULL로 짝 없는 행을 찾는다",
          "짝 없는 행은 = NULL로 찾는다",
        ],
        answer: 0,
        explain: "짝 없는 행은 LEFT JOIN이 남겨 주고, 그 행만 오른쪽 열이 빈칸이에요. 빈칸은 늘 IS NULL로 골라요.",
      },
    ],
  },
  {
    id: "11-3", chapter: 11, title: "짝 없는 행 세기",
    goal: "LEFT JOIN 뒤 짝 없는 행을 0으로 바르게 센다",
    summary: [
      "COUNT(*)는 빈칸 행도 1로 세요",
      "COUNT(o.order_id)면 짝 없으면 0",
      "더할 게 없는 SUM은 NULL → COALESCE",
    ],
    cards: [
      {
        say: "손님마다 주문 수를 셀 때 조심! 짝 없는 손님도 빈칸 행이 남아 COUNT(*)는 1, 빈칸을 안 세는 COUNT(o.order_id)는 0! 이름이 같은 손님이 있을 수 있어 번호와 이름으로 함께 묶어요.",
        sql: "SELECT c.name,\n  COUNT(*) AS n_rows,\n  COUNT(o.order_id) AS n_orders\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name\nORDER BY n_orders, c.customer_id",
      },
      {
        say: "더하기도 조심! 7장에서 더할 값이 하나도 없으면 SUM도 빈칸(NULL)이었죠? 아래 꿀떡의 sold가 빈칸이에요. 6장 COALESCE로 감싸면 sold_or_zero처럼 0으로 보여요.",
        sql: "SELECT i.name,\n  SUM(oi.qty) AS sold,\n  COALESCE(SUM(oi.qty), 0)\n    AS sold_or_zero\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2\nGROUP BY i.item_id, i.name",
      },
    ],
    items: [
      {
        type: "choice", concept: "leftjoin",
        q: "이 SQL 결과에서 표다솜의 n_rows와 n_orders는?",
        code: "SELECT c.name,\n  COUNT(*) AS n_rows,\n  COUNT(o.order_id) AS n_orders\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
        options: ["1과 0", "0과 0", "1과 1"],
        answer: 0,
        explain: "표다솜 묶음에는 빈칸 행이 하나 있어요. COUNT(*)는 그 행을 세어 1, COUNT(o.order_id)는 빈칸이라 안 세어 0이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "LEFT JOIN 뒤 COUNT(o.order_id)가 주문 없는 손님을 0으로 세는 까닭은?",
        options: ["그 손님 행의 o.order_id가 빈칸이라 세지 않아서", "COUNT가 왼쪽 표만 세서", "LEFT JOIN이 그 행을 지워서"],
        answer: 0,
        explain: "행은 남아 있지만 주문 칸이 빈칸이에요. 7장 규칙대로 COUNT(열)은 빈칸을 건너뛰어 0이 돼요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "백설(주문 1건)과 표다솜(주문 0건)을 구별해 세는 셈은?",
        options: ["COUNT(o.order_id)", "COUNT(*)", "COUNT(c.customer_id)"],
        answer: 0,
        explain: "COUNT(*)와 COUNT(c.customer_id)는 둘 다 1이 나와 구별이 안 돼요. 오른쪽 표의 열을 세야 짝이 몇 개인지 나와요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "한 번도 안 팔린 꿀떡의 팔린 수량을 더한 이 SQL의 결과 값은?",
        code: "SELECT SUM(oi.qty) AS sold\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.name = '꿀떡'",
        options: ["NULL", "0", "8"],
        answer: 0,
        explain: "꿀떡 행의 qty는 빈칸 하나뿐이라 더할 값이 없어요. 그래서 SUM도 빈칸(NULL)이에요. 8은 꿀떡의 값(엽전)이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "COALESCE로 감싼 이 SQL의 결과 값은?",
        code: "SELECT\n  COALESCE(SUM(oi.qty), 0) AS sold\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.name = '꿀떡'",
        options: ["0", "NULL", "8"],
        answer: 0,
        explain: "SUM이 빈칸이면 COALESCE가 둘째 값 0을 내요. 「안 팔렸다」를 0개로 보여 주는 거예요.",
      },
      {
        type: "blank", concept: "leftjoin",
        q: "주문 없는 손님의 주문 수가 0으로 나오게 빈자리를 채워 보세요.",
        code: "SELECT c.name,\n  COUNT(___) AS n_orders\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
        chips: ["o.order_id", "*", "c.name"],
        answer: 0,
        explain: "오른쪽 표의 o.order_id를 세면 빈칸 행은 0이에요. *와 c.name은 빈칸 행도 세어 표다솜·돌쇠가 1로 나와요.",
      },
      {
        type: "blank", concept: "leftjoin",
        q: "안 팔린 물건의 수량 합이 0으로 보이게 빈자리를 채워 보세요.",
        code: "SELECT i.name,\n  COALESCE(SUM(oi.qty), ___)\n    AS sold_or_zero\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2\nGROUP BY i.item_id, i.name",
        chips: ["0", "1", "NULL"],
        answer: 0,
        explain: "COALESCE는 앞 값이 빈칸이면 뒤 값을 내요. 0을 두면 꿀떡이 0, 1이면 1, NULL이면 그대로 빈칸이에요.",
      },
      {
        type: "order", concept: "leftjoin",
        q: "물건마다 팔린 수량을, 안 팔린 물건은 0으로 보게 줄을 놓아 보세요.",
        lines: ["SELECT i.name,", "COALESCE(SUM(oi.qty), 0) AS sold", "FROM items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "GROUP BY i.item_id, i.name"],
        explain: "LEFT JOIN으로 물건 40가지를 모두 남기고 이름마다 묶어 더해요. 꿀떡과 보따리는 COALESCE 덕에 0이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "2번 가게 물건마다 팔린 횟수를, 안 팔린 물건은 0으로 보인 결과는?",
        options: [
          { sql: "SELECT i.name,\n  COUNT(oi.order_id) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2\nGROUP BY i.item_id, i.name" },
          { sql: "SELECT i.name, COUNT(*) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2\nGROUP BY i.item_id, i.name" },
          { sql: "SELECT i.name,\n  COUNT(oi.order_id) AS n\nFROM items i\nJOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2\nGROUP BY i.item_id, i.name" },
        ],
        answer: 0, tables: ["items", "order_items"],
        explain: "꿀떡이 0인 5행이 정답이에요. COUNT(*)면 꿀떡의 빈칸 행을 세어 1, JOIN이면 꿀떡이 아예 빠져 4행이에요.",
      },
      {
        id: "11-3-b1", type: "build", concept: "leftjoin",
        q: "물건마다 이름과 팔린 횟수(주문 내역 행 수)를 n이라는 이름으로, 안 팔린 물건은 0으로 보여 줘",
        cards: ["SELECT", "i.name", ",", "COUNT(oi.order_id) AS n", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "GROUP BY", "i.item_id, i.name"],
        extra: ["COUNT(*) AS n", "JOIN order_items oi"],
        tables: ["items", "order_items"],
        hints: [
          "물건을 모두 남기게 잇고 이름마다 묶어요. 빈칸 행은 세지 않는 셈이 필요해요.",
          "COUNT(oi.order_id) AS n, LEFT JOIN order_items oi, ON 조건 다음에 GROUP BY i.item_id, i.name이에요.",
        ],
        explain: "물건 40가지가 모두 나오고 꿀떡·보따리는 0이에요. COUNT(*)면 그 둘이 1로, JOIN이면 그 둘이 빠진 38행이 돼요.",
      },
      {
        id: "11-3-b2", type: "build", concept: "unmatched",
        q: "팔린 횟수가 0인 물건의 이름을, 묶어 세는 방법으로 보여 줘",
        cards: ["SELECT", "i.name", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "GROUP BY", "i.item_id, i.name", "HAVING", "COUNT(oi.order_id) = 0"],
        extra: ["COUNT(*) = 0", "JOIN order_items oi"],
        tables: ["items", "order_items"],
        hints: [
          "물건마다 묶어 팔린 횟수를 세고, 그 수가 0인 묶음만 남겨요.",
          "GROUP BY i.item_id, i.name 다음에 HAVING COUNT(oi.order_id) = 0이에요.",
        ],
        explain: "꿀떡과 보따리, IS NULL로 찾은 것과 같아요! LEFT JOIN 뒤 COUNT(*)는 늘 1 이상이라 = 0이면 0행이 돼요.",
      },
      {
        type: "check", concept: "leftjoin",
        q: "11-3에서 배운 것으로 맞는 말은?",
        options: [
          "LEFT JOIN 뒤에는 오른쪽 열을 세고, 빈 SUM은 COALESCE로 0을 만든다",
          "LEFT JOIN 뒤 COUNT(*)는 짝 없는 행을 0으로 센다",
          "LEFT JOIN 뒤 SUM은 짝 없으면 늘 0이 나온다",
        ],
        answer: 0,
        explain: "빈칸 행도 행이라 COUNT(*)는 1로 세요. 오른쪽 열을 세면 0, 더할 게 없는 SUM은 빈칸이라 COALESCE(…, 0)으로 0을 보여요.",
      },
    ],
  },
  {
    id: "11-4", chapter: 11, title: "여러 표와 ON·WHERE",
    goal: "LEFT JOIN을 이어 여러 표를 잇고, 오른쪽 표 조건은 ON에 둔다",
    summary: [
      "LEFT JOIN … ON을 이어 여러 표를",
      "남기려면 뒤에 잇는 표도 LEFT JOIN",
      "오른쪽 표 조건은 WHERE 말고 ON에",
    ],
    cards: [
      {
        say: "LEFT JOIN도 이어 붙여요. 손님 → 주문 → 주문 내역, 세 표! 표다솜·돌쇠는 주문도 내역도 없어 빈칸으로 남아 0개예요. 둘째를 그냥 JOIN으로 쓰면 빈칸 행이 짝을 못 찾아 다시 빠져요.",
        sql: "SELECT c.name,\n  COALESCE(SUM(oi.qty), 0) AS qty\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nLEFT JOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
      },
      {
        say: "함정 하나! 오른쪽 표 조건을 WHERE에 두면 빈칸 행이 그 조건에 걸려 빠져서 INNER JOIN처럼 돼요. 손님마다 취소 수를 0까지 보려면 그 조건을 ON에 AND로 붙여요. 아래는 9명 모두 나와요.",
        sql: "SELECT c.name,\n  COUNT(o.order_id) AS n_cancel\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\n  AND o.status = '취소'\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
      },
    ],
    items: [
      {
        type: "choice", concept: "multijoin",
        q: "표 셋을 LEFT JOIN으로 이으려면?",
        options: ["LEFT JOIN … ON을 두 번 쓴다", "LEFT JOIN 하나 뒤에 표 둘을 쉼표로 적는다", "LEFT JOIN은 두 표만 이을 수 있다"],
        answer: 0,
        explain: "10장 JOIN처럼 표가 하나 늘 때마다 LEFT JOIN … ON을 하나 더해요.",
      },
      {
        type: "choice", concept: "multijoin",
        q: "이 SQL 결과에서 돌쇠의 qty는?",
        code: "SELECT c.name,\n  COALESCE(SUM(oi.qty), 0) AS qty\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nLEFT JOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
        options: ["0", "NULL", "1"],
        answer: 0,
        explain: "돌쇠는 주문도 내역도 없어 qty가 빈칸인 행 하나뿐이에요. SUM은 빈칸이지만 COALESCE가 0으로 바꿔요.",
      },
      {
        type: "choice", concept: "multijoin",
        q: "둘째를 JOIN으로 쓴 이 SQL의 결과는 몇 행일까요?",
        code: "SELECT c.name,\n  COALESCE(SUM(oi.qty), 0) AS qty\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nJOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
        options: ["7행", "9행", "2행"],
        answer: 0,
        explain: "표다솜·돌쇠 행은 o.order_id가 빈칸이라 주문 내역과 짝이 없어요. 둘째가 INNER라 빠져서 9명 중 7행이에요.",
      },
      {
        type: "choice", concept: "multijoin",
        q: "물건·가게·주문 내역으로 「안 팔린 물건의 가게」를 찾을 때 LEFT JOIN이 꼭 필요한 곳은?",
        options: ["물건 표에 주문 내역 표를 이을 때", "물건 표에 가게 표를 이을 때", "어디에도 필요 없다"],
        answer: 0, tables: ["items", "shops", "order_items"],
        explain: "물건은 모두 가게가 있어 가게는 JOIN으로 충분해요. 주문 내역에는 짝 없는 물건이 있어 LEFT JOIN이라야 남아요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "오른쪽 표 조건을 WHERE에 둔 이 SQL의 결과는 몇 행일까요?",
        code: "SELECT c.name,\n  COUNT(o.order_id) AS n_cancel\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\n  AND o.status = '취소'\nGROUP BY c.customer_id, c.name",
        options: ["3행", "9행", "6행"],
        answer: 0,
        explain: "취소한 적 있는 박서연·소란이·오이든만 남아 3행이에요. 취소가 0인 6명은 행이 걸러져 아예 안 보여요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "그 SQL에서 취소 안 한 손님이 사라진 까닭은?",
        options: ["WHERE가 이은 뒤의 행을 걸러, 그 손님 행은 o.status가 '취소'가 아니어서", "LEFT JOIN은 WHERE와 함께 쓸 수 없어서", "GROUP BY가 0인 묶음을 지워서"],
        answer: 0,
        explain: "WHERE는 다 이은 뒤에 걸러요. 완료 주문 행이나 빈칸 행은 '취소'가 아니라 빠져요. ON에 두면 짝을 고를 때만 써서 손님 행은 남아요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "c.village = '은행나무마을'은 WHERE에 둬도 괜찮은 까닭은?",
        options: ["왼쪽 표(손님)의 조건이라 남길 손님을 고르는 일이어서", "글자 값 조건이라서", "ON에는 조건을 하나만 쓸 수 있어서"],
        answer: 0,
        explain: "왼쪽 표 조건은 어느 손님을 볼지 고르는 거라 WHERE에 둬요. 오른쪽 표 조건은 어느 짝을 붙일지라 ON에 둬요.",
      },
      {
        type: "blank", concept: "leftjoin",
        q: "손님마다 취소 수를 0까지 세게 빈자리를 채워 보세요.",
        code: "SELECT c.name,\n  COUNT(o.order_id) AS n_cancel\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\n  ___ o.status = '취소'\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
        chips: ["AND", "WHERE", "OR"],
        answer: 0,
        explain: "ON 조건에 AND로 붙여 「같은 손님이면서 취소인 주문」만 짝지어요. WHERE는 두 번 쓸 수 없어 단서, OR면 엉뚱한 짝이 붙어요.",
      },
      {
        type: "order", concept: "multijoin",
        q: "손님 → 주문 → 주문 내역을 차례로 LEFT JOIN으로 잇게 줄을 놓아 보세요.",
        lines: ["SELECT c.name, oi.qty", "FROM customers c", "LEFT JOIN orders o", "ON c.customer_id = o.customer_id", "LEFT JOIN order_items oi", "ON o.order_id = oi.order_id"],
        explain: "LEFT JOIN과 그 ON이 짝으로 붙어 다녀요. 주문 내역은 주문 번호로 주문 표와 이어져서, 주문 표를 먼저 이어요.",
      },
      {
        id: "11-4-b1", type: "build", concept: "multijoin",
        q: "한 번도 안 팔린 물건이 있는 가게의 이름을 보여 줘",
        cards: ["SELECT", "s.name", "FROM", "items i", "JOIN shops s", "ON i.shop_id = s.shop_id", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "WHERE", "oi.order_id IS NULL"],
        extra: ["JOIN order_items oi", "i.name"],
        tables: ["items", "shops", "order_items"],
        hints: [
          "물건에 가게를 붙이고, 주문 내역은 짝 없는 물건도 남게 이은 뒤 빈칸만 골라요.",
          "JOIN shops s와 ON 조건, LEFT JOIN order_items oi와 ON 조건, WHERE oi.order_id IS NULL이에요.",
        ],
        explain: "꿀떡의 여우골 떡방, 보따리의 바람 보따리예요. 내역을 JOIN으로 이으면 0행, i.name이면 가게 대신 물건 이름이 나와요.",
      },
      {
        id: "11-4-b2", type: "build", concept: "leftjoin",
        q: "주문을 한 번도 취소한 적 없는 손님의 이름을 보여 줘",
        cards: ["SELECT", "c.name", "FROM", "customers c", "LEFT JOIN orders o", "ON", "c.customer_id = o.customer_id", "AND o.status = '취소'", "WHERE", "o.order_id IS NULL"],
        extra: ["AND o.status = '완료'", "JOIN orders o"],
        tables: ["customers", "orders"],
        hints: [
          "취소 주문만 짝으로 붙이고, 그 짝이 없는 손님을 골라요. 취소 조건을 둘 자리가 열쇠예요.",
          "ON c.customer_id = o.customer_id 바로 뒤에 AND o.status = '취소', 그다음 WHERE o.order_id IS NULL이에요.",
        ],
        explain: "32명이에요(주문 없는 3명 포함). 취소 조건을 WHERE 뒤에 두면 0행, '완료'면 완료 주문이 없는 3명만 나와요.",
      },
      {
        type: "check", concept: "leftjoin",
        q: "11-4에서 배운 것으로 맞는 말은?",
        options: [
          "LEFT JOIN에서 오른쪽 표 조건을 WHERE에 두면 짝 없는 행이 빠진다",
          "LEFT JOIN에서는 어느 조건이든 WHERE에 둬도 결과가 같다",
          "LEFT JOIN 뒤에 잇는 표는 JOIN으로 이어도 빈칸 행이 남는다",
        ],
        answer: 0,
        explain: "빈칸 행은 오른쪽 표 조건에 맞지 않아 WHERE에서 걸러져요. 남기려면 그 조건은 ON에, 뒤에 잇는 표도 LEFT JOIN으로!",
      },
    ],
  },
  {
    id: "11-5", chapter: 11, title: "11장 평가", isExam: true,
    goal: "LEFT JOIN으로 짝 없는 행을 남기고 찾고 바르게 셀 수 있다",
    summary: [
      "LEFT JOIN은 왼쪽 행을 모두 남겨요",
      "짝 없는 행은 오른쪽 열 IS NULL로",
      "COUNT(오른쪽 열), 오른쪽 조건은 ON에",
    ],
    cards: [
      {
        say: "11장 정리! LEFT JOIN으로 왼쪽 행을 모두 남기고, 오른쪽 열이 빈칸인 행으로 짝 없는 행을 찾고, 셀 때는 오른쪽 열을 세요. 아래는 대표 문제 「한 번도 안 산 손님」이에요. 같이 풀어 봐요!",
        sql: "SELECT c.name, c.village\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE o.order_id IS NULL",
      },
    ],
    items: [
      {
        type: "choice", concept: "leftjoin",
        q: "LEFT JOIN에서 짝이 없는 왼쪽 행의 오른쪽 열은?",
        options: ["빈칸(NULL)", "0", "왼쪽 행과 같은 값"],
        answer: 0,
        explain: "붙일 짝이 없으니 오른쪽 열은 빈칸으로 채워져요. 숫자 열이어도 0이 아니라 빈칸이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "FROM items i LEFT JOIN order_items oi …에서 행이 모두 남는 표는?",
        options: ["items", "order_items", "두 표 모두"],
        answer: 0,
        explain: "FROM 뒤의 items가 왼쪽 표예요. 물건 40가지는 팔렸든 안 팔렸든 모두 남아요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "LEFT OUTER JOIN으로 이은 이 SQL이 센 수는?",
        code: "SELECT COUNT(*) AS n\nFROM items i\nLEFT OUTER JOIN order_items oi\n  ON i.item_id = oi.item_id",
        options: ["1243", "1241", "40"],
        answer: 0,
        explain: "OUTER가 있어도 LEFT JOIN과 같아요. 내역 1241행에 안 팔린 꿀떡·보따리의 빈칸 행 2개가 더해져 1243이에요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "LEFT JOIN orders o 뒤, 한 번도 안 산 손님만 고르는 조건은?",
        options: ["WHERE o.order_id IS NULL", "WHERE o.order_id = NULL", "WHERE c.customer_id IS NULL"],
        answer: 0,
        explain: "짝 없는 행만 오른쪽 열이 빈칸이에요. = NULL은 0행, c.customer_id는 왼쪽 표라 늘 차 있어 0행이에요.",
      },
      {
        type: "choice", concept: "unmatched",
        q: "이 SQL의 결과는 몇 행일까요?",
        code: "SELECT i.name\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE oi.order_id IS NULL",
        options: ["2행", "3행", "38행"],
        answer: 0,
        explain: "꿀떡과 보따리, 2행이에요. 3은 재고 칸이 빈 물건 수, 38은 팔린 적 있는 물건 수예요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "은행나무마을 손님마다 주문 수를 적은 차례로, 주문 없는 손님은 0으로 보인 결과는?",
        options: [
          { sql: "SELECT c.name,\n  COUNT(o.order_id) AS n\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name\nORDER BY n, c.customer_id" },
          { sql: "SELECT c.name, COUNT(*) AS n\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name\nORDER BY n, c.customer_id" },
          { sql: "SELECT c.name,\n  COUNT(o.order_id) AS n\nFROM customers c\nJOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name\nORDER BY n, c.customer_id" },
        ],
        answer: 0,
        explain: "돌쇠·표다솜이 0인 9행이 정답이에요. COUNT(*)면 그 둘이 1로 보이고, JOIN이면 그 둘이 빠져 7행이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "안 팔린 보따리의 수량을 더한 이 SQL의 결과 값은?",
        code: "SELECT SUM(oi.qty) AS sold\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.name = '보따리'",
        options: ["NULL", "0", "16"],
        answer: 0,
        explain: "더할 수량이 하나도 없어 SUM은 빈칸(NULL)이에요. 16은 보따리의 값(엽전)이에요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "그 빈칸을 0으로 보이려면 SELECT에 무엇을 쓸까요?",
        options: ["COALESCE(SUM(oi.qty), 0)", "SUM(oi.qty) = 0", "SUM(oi.qty, 0)"],
        answer: 0,
        explain: "COALESCE가 빈칸일 때 둘째 값 0을 내요. = 0은 참·거짓을 묻는 식이고, SUM은 값을 하나만 받아요.",
      },
      {
        type: "choice", concept: "leftjoin",
        q: "LEFT JOIN orders o 뒤 WHERE에 o.status = '취소'를 두면?",
        options: ["빈칸 행과 완료 주문 행이 걸러져 INNER JOIN처럼 된다", "짝 없는 손님만 남는다", "아무것도 바뀌지 않는다"],
        answer: 0,
        explain: "WHERE는 이은 뒤에 걸러서 빈칸 행도 빠져요. 짝 없는 손님까지 남기려면 그 조건을 ON에 AND로 붙여요.",
      },
      {
        type: "choice", concept: "multijoin",
        q: "손님 → 주문 → 주문 내역을 이을 때 주문 없는 손님을 남기려면?",
        options: ["두 번 모두 LEFT JOIN으로 잇는다", "첫 번만 LEFT JOIN, 둘째는 JOIN", "둘째만 LEFT JOIN"],
        answer: 0,
        explain: "첫 LEFT JOIN이 남긴 빈칸 행은 둘째가 JOIN이면 짝이 없어 다시 빠져요. 첫째가 JOIN이면 처음부터 빠지고요.",
      },
      {
        type: "blank", concept: "multijoin",
        q: "주문 없는 손님도 끝까지 남게 빈자리를 채워 보세요.",
        code: "SELECT c.name,\n  COALESCE(SUM(oi.qty), 0) AS qty\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\n___ JOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE c.village = '은행나무마을'\nGROUP BY c.customer_id, c.name",
        chips: ["LEFT", "INNER", "ON"],
        answer: 0,
        explain: "둘째도 LEFT JOIN이라야 표다솜·돌쇠가 0으로 남아요. INNER면 둘이 빠지고, ON은 그 자리에 올 수 없어 단서가 나와요.",
      },
      {
        id: "11-5-b1", type: "build", concept: "unmatched",
        q: "한 번도 주문하지 않은 손님의 이름을 보여 줘",
        cards: ["SELECT", "c.name", "FROM", "customers c", "LEFT", "JOIN orders o", "ON", "c.customer_id = o.customer_id", "WHERE", "o.order_id IS NULL"],
        extra: ["INNER", "o.order_id IS NOT NULL"],
        tables: ["customers", "orders"],
        hints: [
          "손님을 모두 남기게 주문 표를 잇고, 짝이 없어 빈칸인 손님만 골라요.",
          "LEFT, JOIN orders o, ON c.customer_id = o.customer_id, WHERE o.order_id IS NULL이에요.",
        ],
        explain: "11장의 대표 문제를 다시 풀었어요! 임바다·표다솜·돌쇠예요. INNER면 0행, IS NOT NULL이면 주문 591건의 손님이 나와요.",
      },
      {
        id: "11-5-b2", type: "build", concept: "multijoin",
        q: "한 번도 안 팔린 물건을 파는 가게의 주인을 보여 줘",
        cards: ["SELECT", "s.owner", "FROM", "items i", "JOIN shops s", "ON i.shop_id = s.shop_id", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "WHERE", "oi.order_id IS NULL"],
        extra: ["JOIN order_items oi", "oi.order_id IS NOT NULL"],
        tables: ["items", "shops", "order_items"],
        hints: [
          "물건에 가게를 붙이고, 주문 내역은 짝 없는 물건도 남게 이어 빈칸만 골라요.",
          "JOIN shops s와 ON 조건, LEFT JOIN order_items oi와 ON 조건, WHERE oi.order_id IS NULL이에요.",
        ],
        explain: "여우골 떡방의 금순(꿀떡), 바람 보따리의 오영감(보따리)이에요. 세 표를 이을 때도 남길 곳만 LEFT JOIN이면 돼요.",
      },
      {
        id: "11-5-b3", type: "build", concept: "leftjoin",
        q: "한 번에 3개씩 주문된 적이 없는 물건의 이름을 보여 줘",
        cards: ["SELECT", "i.name", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "AND oi.qty = 3", "WHERE", "oi.order_id IS NULL"],
        extra: ["AND oi.qty <> 3", "JOIN order_items oi"],
        tables: ["items", "order_items"],
        hints: [
          "수량 3인 내역만 짝으로 붙이고, 그런 짝이 없는 물건을 골라요. 조건을 둘 자리가 열쇠예요.",
          "ON i.item_id = oi.item_id 바로 뒤에 AND oi.qty = 3, 그다음 WHERE oi.order_id IS NULL이에요.",
        ],
        explain: "꿀떡·보따리와 공방 물건 10가지, 12가지예요. 비싼 방망이는 한 번에 3개씩 사지 않았네요! 조건을 WHERE 뒤에 두면 0행이에요.",
      },
      {
        type: "check", concept: "unmatched",
        q: "11장에서 배운 것으로 맞는 말은?",
        options: [
          "LEFT JOIN으로 짝 없는 행을 남겨, 안 산 손님·안 팔린 물건을 찾고 0까지 센다",
          "짝 없는 행을 찾으려면 INNER JOIN 뒤 = NULL로 거른다",
          "LEFT JOIN 뒤 COUNT(*)는 짝 없는 손님을 0으로 센다",
        ],
        answer: 0,
        explain: "LEFT JOIN과 IS NULL, COUNT(오른쪽 열)로 「없는 것」까지 셌어요. 실무에서는 쇼핑몰의 회원 표와 주문 표를 이렇게 이어, 가입만 하고 아직 사지 않은 회원을 찾아요.",
      },
    ],
  },
];

// 매일 도전 틀 (쓰기 안내 6절). 11장을 끝낸 학습자에게 값을 바꿔 가며 나온다.
// - V: 취소 수가 0인 손님이 있는 마을(여우고개는 손님 3명이 모두 취소한 적이 있어 WHERE에 둔 오답과 같아져 뺐다).
//   마을마다 취소 0인 손님: 개울마을 4·느티나무골 3·달빛마을 5·버드나무고개 4·솔바위골 4·은행나무마을 6·큰바위마을 6.
// - 11-T1: 정답(ON에 AND) / 오답 1(WHERE에 둠 → 취소 0인 손님이 빠짐) / 오답 2(COUNT(*) → 0이 1로).
// - 11-T2: 취소한 적 없는 손님(LEFT) / INNER면 0행 / ON은 오류.
export const TEMPLATES = [
  {
    id: "11-T1", concept: "leftjoin", type: "choice",
    q: "이 SQL의 결과로 알맞은 표는?",
    sql: "SELECT c.name,\n  COUNT(o.order_id) AS n\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\n  AND o.status = '취소'\nWHERE c.village = '{V}'\nGROUP BY c.customer_id, c.name",
    wrong: [
      "SELECT c.name,\n  COUNT(o.order_id) AS n\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.village = '{V}'\n  AND o.status = '취소'\nGROUP BY c.customer_id, c.name",
      "SELECT c.name, COUNT(*) AS n\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\n  AND o.status = '취소'\nWHERE c.village = '{V}'\nGROUP BY c.customer_id, c.name",
    ],
    vars: { V: ["개울마을", "느티나무골", "달빛마을", "버드나무고개", "솔바위골", "은행나무마을", "큰바위마을"] },
    explain: "취소 조건이 ON에 있어 {V} 손님이 모두 남고, 취소 안 한 손님은 0이에요. WHERE에 두면 그 손님이 빠지고, COUNT(*)면 0이 1로 보여요.",
  },
  {
    id: "11-T2", concept: "unmatched", type: "blank",
    q: "{V} 손님 중 취소한 적 없는 손님이 나오게 빈자리를 채워 보세요.",
    sql: "SELECT c.name\nFROM customers c\n___ JOIN orders o\n  ON c.customer_id = o.customer_id\n  AND o.status = '취소'\nWHERE c.village = '{V}'\n  AND o.order_id IS NULL",
    chips: ["LEFT", "INNER", "ON"],
    answer: 0,
    vars: { V: ["개울마을", "느티나무골", "달빛마을", "버드나무고개", "솔바위골", "은행나무마을", "큰바위마을"] },
    explain: "LEFT JOIN으로 손님을 모두 남겨야 취소 짝이 없는 손님이 빈칸으로 남아요. INNER면 그 손님이 먼저 빠져 0행이에요.",
  },
];

// ---- 11장 심화 (v0.4, 쓰기 안내 13절 · 디딤돌 docs/specs/2026-11-18-심화-7-12장-디딤돌.md §2 11장) ----
// - 쓸 수 있는 것: 1~11장 낱말(11장 심화 전용 낱말 없음). 조립은 본 과정 11장과 같다(R45: 표와 별칭, ON 조건, ON에 붙는 AND 조건 카드).
//   레슨마다 build 2개. 헷갈림은 모두 레슨이 설명한 까닭으로 틀린다(JOIN이면 짝 없는 행이 빠짐, COUNT(*)는 빈칸 행도 셈, 다른 조건).
// - 11-A1 짝 있음·없음 이름표: 30·34·36번 손님 LEFT JOIN 주문 → 백설 완료, 표다솜 '주문 없음', 보람 완료 둘(4행).
//   가게 LEFT JOIN 물건 AND price >= 300 → 9행(방망이 대장간 금방망이·도깨비방망이 두 행, 뚝딱 공방 장승, 나머지 6곳 '없음').
//   AND price >= 350 → 가게마다 짝이 하나 이하(7번 금방망이, 8번 장승) 8행. AND stock IS NULL → 1·5·8번 '있음'(메밀전·한지·장승).
//   AND stock = 0 → 5번(짚신)만 '있음'. 조건을 WHERE로 옮기면 짝 없는 가게 행이 빠진다(11-4).
// - 11-A2 이으면 행이 불어나요(주제 바꿈, 디딤돌 §4: 잇달은 LEFT JOIN 함정은 11-4가 이미 가르침):
//   손지우(2번) 주문 3건 → 내역과 이으면 6행, 박서연(1번) 32건 → 63행. 완료 주문 542건 → 내역과 이으면 1133행.
//   가게마다 LEFT JOIN 내역: COUNT(oi.item_id) 1번 209·2번 186·3번 203·4번 221·5번 175·6번 134·7번 60·8번 53,
//   COUNT(DISTINCT oi.item_id) 5·4·5·5·5·4·5·5(꿀떡·보따리 안 팔림), COUNT(DISTINCT i.item_id) 모두 5.
//   마을마다 주문한 손님 COUNT(DISTINCT o.customer_id) 개울 7/8·느티 8/8·달빛 6/6·버드 6/6·솔 9/9·여우고개 3/3·은행 7/9·큰 11/11,
//   COUNT(o.customer_id)는 주문 수(86 …). 종류마다 도깨비 23/24·사람 22/24·여우 12/12.
// - 11-A3 의뢰(주제 바꿈, 디딤돌 §4): 도깨비 국밥집(shops 1번) 달래 할멈. 사연은 꾸민 이야기.
//   「묶음 판매 점검」: 주문 내역(qty·item_id)을 이어야만 답할 수 있다(9-A3처럼 물건 표 하나로는 안 됨, 7~9장 내용 검토 지적).
//   한 번에 3개씩(qty = 3) 팔린 줄 143. 가게마다 1번 29·2번 25·3번 29·4번 24·5번 18·6번 18·7번 0·8번 0(WHERE로 옮기면 6행).
//   1번 가게(의뢰인 가게) 물건 국밥 8·수육 7·도토리묵 7·막걸리 5·메밀전 2. 도라지 11(내역 66줄), 도깨비방망이 0.
//   IS NULL 쪽(10~12장 검토 I2, 11-5-b3과 겹쳐 다시 설계): 국밥집 물건(item_id 1~5)이 하나도 안 담긴 주문 408건
//   (= 591 − 담긴 주문 183; IS NOT NULL은 담긴 줄 209줄, 1~10번이면 283건). 주문 1~6번은 모두 국밥집 물건이 없음.
export const ADVANCED = [
  {
    id: "11-A1", chapter: 11, isAdvanced: true, title: "짝 있음·없음 표시",
    goal: "LEFT JOIN 뒤 빈칸에 COALESCE·CASE로 이름표를 단다",
    summary: [
      "COALESCE(오른쪽 열, '없음')로 빈칸 채우기",
      "CASE WHEN 오른쪽 번호 IS NULL로 있음·없음",
      "짝이 둘이면 행도 둘이에요",
    ],
    cards: [
      {
        say: "11장에서 짝 없는 행은 오른쪽 칸이 빈칸이었죠? 오늘은 한 걸음 더, 그 빈칸에 글자 이름표를 달아요. 6장 COALESCE로 o.status를 감싸면 주문 없는 표다솜 칸에 '주문 없음'이 보여요.",
        sql: "SELECT c.name,\n  COALESCE(o.status, '주문 없음')\n    AS status\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (30, 34, 36)",
      },
      {
        say: "있다·없다만 보려면 9장 CASE로! 빈칸인지는 오른쪽 표의 번호 열로 봐요. 원래 빈칸이 없는 열이라 빈칸이면 짝이 없다는 뜻이죠(11-2). 아래는 350엽전 이상 물건이 있는 가게예요.",
        sql: "SELECT s.name,\n  CASE WHEN i.item_id IS NULL\n  THEN '없음' ELSE '있음'\n  END AS has_350\nFROM shops s\nLEFT JOIN items i\n  ON s.shop_id = i.shop_id\n  AND i.price >= 350",
      },
    ],
    items: [
      {
        type: "choice", concept: "adv_left_label",
        q: "LEFT JOIN 뒤 COALESCE(o.status, '주문 없음')은 무엇을 할까요?",
        options: [
          "짝 없는 행의 빈 status 칸에 '주문 없음'을 보여 준다",
          "주문 없는 손님을 결과에서 뺀다",
          "모든 status를 '주문 없음'으로 바꾼다",
        ],
        answer: 0,
        explain: "COALESCE는 앞 값이 빈칸일 때만 뒤 값을 내요. 주문이 있는 행은 '완료'·'취소' 그대로예요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "카드 1의 SQL 결과는 몇 행일까요?",
        code: "SELECT c.name,\n  COALESCE(o.status, '주문 없음')\n    AS status\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nWHERE c.customer_id IN (30, 34, 36)",
        options: ["4행", "3행", "2행"],
        answer: 0,
        explain: "백설 1행, 표다솜 '주문 없음' 1행, 보람 주문 둘이라 2행, 모두 4행이에요. 이름표를 달아도 행 수는 LEFT JOIN 그대로예요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "있음·없음을 가릴 때 i.stock이 아니라 i.item_id가 빈칸인지 보는 까닭은?",
        options: [
          "물건 번호는 원래 빈칸이 없어, 빈칸이면 짝이 없다는 뜻이라서",
          "i.stock은 IS NULL로 볼 수 없어서",
          "i.item_id가 왼쪽 표의 열이라서",
        ],
        answer: 0,
        explain: "재고 칸은 메밀전처럼 원래 빈칸인 행이 있어 짝이 있어도 빈칸일 수 있어요. 번호 열은 짝이 없을 때만 빈칸이에요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "가게마다 300엽전 이상 물건을 붙인 이 SQL의 결과는 몇 행일까요?",
        code: "SELECT s.name,\n  COALESCE(i.name, '없음') AS pricey\nFROM shops s\nLEFT JOIN items i\n  ON s.shop_id = i.shop_id\n  AND i.price >= 300",
        options: ["9행", "8행", "3행"],
        answer: 0,
        explain: "방망이 대장간은 금방망이·도깨비방망이 짝이 둘이라 두 행이에요. 장승의 뚝딱 공방 한 행, '없음' 6행까지 9행이에요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "그 SQL에서 LEFT JOIN을 JOIN으로 바꾸면 300엽전 이상 물건이 없는 가게는?",
        options: ["결과에서 빠진다", "'없음'으로 남는다", "오류가 난다"],
        answer: 0,
        explain: "INNER JOIN은 짝 없는 행을 빼서 이름표를 달 행이 아예 없어요. '없음'을 보이려면 LEFT JOIN으로 남겨야 해요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "i.price >= 300 조건을 ON이 아니라 WHERE에 두면?",
        options: [
          "짝 없는 가게 행은 i.price가 빈칸이라 걸러져 '없음' 행이 사라진다",
          "결과가 똑같다",
          "오류가 난다",
        ],
        answer: 0,
        explain: "11-4의 함정이에요. WHERE는 이은 뒤에 걸러서 빈칸 행이 빠져요. 오른쪽 표 조건은 ON에 AND로!",
      },
      {
        type: "blank", concept: "adv_left_label",
        q: "350엽전 이상 물건이 없는 가게에 '없음'이 나오게 빈자리를 채워 보세요.",
        code: "SELECT s.name,\n  CASE WHEN i.item_id ___\n  THEN '없음' ELSE '있음'\n  END AS has_350\nFROM shops s\nLEFT JOIN items i\n  ON s.shop_id = i.shop_id\n  AND i.price >= 350",
        chips: ["IS NULL", "= NULL", "IS NOT NULL"],
        answer: 0,
        explain: "짝이 없으면 i.item_id가 빈칸이라 IS NULL이에요. = NULL은 늘 참이 아니라 모두 '있음', IS NOT NULL은 거꾸로예요.",
      },
      {
        type: "order", concept: "adv_left_label",
        q: "가게마다 350엽전 이상 물건 이름을, 없으면 '없음'으로 보게 줄을 놓아 보세요.",
        lines: ["SELECT s.name,", "COALESCE(i.name, '없음') AS top", "FROM shops s", "LEFT JOIN items i", "ON s.shop_id = i.shop_id", "AND i.price >= 350"],
        explain: "방망이 대장간 금방망이, 뚝딱 공방 장승, 나머지 6곳은 '없음'이에요. 오른쪽 조건은 ON 뒤에 AND로 붙여요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "가게마다 재고가 0인 물건이 있으면 '있음', 없으면 '없음'으로 보인 결과는?",
        options: [
          { sql: "SELECT s.name,\n  CASE WHEN i.item_id IS NULL\n  THEN '없음' ELSE '있음'\n  END AS zero\nFROM shops s\nLEFT JOIN items i\n  ON s.shop_id = i.shop_id\n  AND i.stock = 0" },
          { sql: "SELECT s.name,\n  CASE WHEN i.item_id IS NULL\n  THEN '없음' ELSE '있음'\n  END AS zero\nFROM shops s\nLEFT JOIN items i\n  ON s.shop_id = i.shop_id\nWHERE i.stock = 0" },
          { sql: "SELECT s.name,\n  CASE WHEN i.item_id IS NULL\n  THEN '없음' ELSE '있음'\n  END AS zero\nFROM shops s\nLEFT JOIN items i\n  ON s.shop_id = i.shop_id\n  AND i.stock < 5" },
        ],
        answer: 0, tables: ["shops", "items"],
        explain: "가게 8곳 중 짚신이 있는 구름 잡화점만 '있음'인 표예요. 조건을 WHERE에 두면 구름 잡화점 한 행만 남고, < 5면 산삼 약방·뚝딱 공방도 '있음'이에요.",
      },
      {
        type: "choice", concept: "adv_left_label",
        q: "이름표를 달 때 한 가게에 조건에 맞는 물건이 둘이면?",
        options: ["짝마다 한 행씩, 그 가게가 두 행 나온다", "한 행으로 합쳐진다", "오류가 난다"],
        answer: 0,
        explain: "LEFT JOIN도 짝마다 한 행이에요(10장). 가게마다 한 행만 보려면 짝이 하나뿐인 조건을 쓰거나 묶어서 세요.",
      },
      {
        id: "11-A1-b1", type: "build", concept: "adv_left_label",
        q: "가게마다 300엽전 이상 물건의 이름을 pricey라는 이름으로, 없으면 '없음'으로 보여 줘",
        cards: ["SELECT", "s.name,", "COALESCE(i.name, '없음')", "AS pricey", "FROM", "shops s", "LEFT JOIN items i", "ON s.shop_id = i.shop_id", "AND i.price >= 300"],
        extra: ["JOIN items i", "COALESCE(i.name, s.name)"],
        tables: ["shops", "items"],
        hints: [
          "가게를 모두 남기고 300엽전 이상 물건만 짝지은 뒤, 짝 없는 빈칸을 '없음'으로 채워요.",
          "LEFT JOIN items i, ON …, AND i.price >= 300, 그리고 COALESCE 카드예요.",
        ],
        explain: "9행이에요. 방망이 대장간은 두 물건이라 두 행! JOIN이면 '없음' 6곳이 빠지고, s.name으로 채우면 가게 이름이 물건 칸에 들어가요.",
      },
      {
        id: "11-A1-b2", type: "build", concept: "adv_left_label",
        q: "가게마다 재고를 모르는 물건이 있으면 '있음', 없으면 '없음'을 unknown_stock으로 보여 줘",
        cards: ["SELECT", "s.name,", "CASE WHEN i.item_id IS NULL", "THEN '없음' ELSE '있음'", "END AS unknown_stock", "FROM", "shops s", "LEFT JOIN items i", "ON s.shop_id = i.shop_id", "AND i.stock IS NULL"],
        extra: ["THEN '있음' ELSE '없음'", "AND i.stock = 0"],
        tables: ["shops", "items"],
        hints: [
          "가게를 모두 남기고 재고 모르는 물건만 짝지은 뒤, 짝이 없으면 '없음'이에요.",
          "ON 뒤에 AND i.stock IS NULL, CASE WHEN i.item_id IS NULL이에요.",
        ],
        explain: "도깨비 국밥집·구름 잡화점·뚝딱 공방이 '있음'이에요. 이름표를 거꾸로 달면 뜻이 뒤집히고, stock = 0이면 짚신의 가게만 '있음'이에요.",
      },
      {
        type: "check", concept: "adv_left_label",
        q: "LEFT JOIN 뒤 이름표에 대해 맞는 말은?",
        options: [
          "짝 없는 빈칸은 COALESCE로 채우거나, 오른쪽 번호 열 IS NULL을 CASE로 보아 있음·없음을 단다",
          "LEFT JOIN 결과의 빈칸에는 이름표를 달 수 없다",
          "짝이 여럿이어도 왼쪽 행은 늘 한 행이다",
        ],
        answer: 0,
        explain: "빈칸은 짝이 없다는 단서예요. 사람이 읽기 좋게 '없음'으로 바꿔 보였어요. 짝이 여럿이면 행도 여럿이란 것도 기억해요.",
      },
    ],
  },
  {
    id: "11-A2", chapter: 11, isAdvanced: true, title: "불어난 행 겹침 없이",
    goal: "불어난 행을 COUNT(DISTINCT 오른쪽 열)로 바르게 센다",
    summary: [
      "짝이 여럿이면 행이 불어나요",
      "가짓수·사람 수는 COUNT(DISTINCT 열)",
      "오른쪽 열을 세야 짝 없으면 0",
    ],
    cards: [
      {
        say: "11장에서 LEFT JOIN 뒤 오른쪽 열을 셌죠? 오늘은 한 걸음 더. 손지우 님 주문 3건에 내역을 이으면 물건마다 한 행이라 6행으로 불어나요. 주문 건수를 세려면 주문 번호를 겹침 없이 세요. 아래 orders_n처럼요!",
        sql: "SELECT COUNT(*) AS rows_n,\n  COUNT(DISTINCT o.order_id)\n    AS orders_n\nFROM orders o\nJOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE o.customer_id = 2",
      },
      {
        say: "가게마다 팔린 물건이 몇 가지인지도 같아요. 내역을 이으면 판 줄마다 한 행! COUNT(oi.item_id)는 줄 수예요. 오른쪽 열을 겹침 없이 세면 가짓수, 안 팔린 꿀떡·보따리는 빈칸이라 빠져서 4예요.",
        sql: "SELECT i.shop_id,\n  COUNT(oi.item_id) AS lines,\n  COUNT(DISTINCT oi.item_id)\n    AS sold_kinds\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id IN (2, 6, 7)\nGROUP BY i.shop_id",
      },
    ],
    items: [
      {
        type: "choice", concept: "adv_join_fanout",
        q: "주문 3건에 내역을 이었더니 6행이 된 까닭은?",
        options: [
          "주문 한 건에 물건이 여럿이라 물건마다 한 행씩 붙어서",
          "JOIN이 같은 행을 두 번 써서",
          "ON 조건이 빠져서",
        ],
        answer: 0,
        explain: "주문 하나가 짝(내역) 둘과 붙으면 두 행이 돼요. 이 장터에서 ON이 빠졌다면 훨씬 많이 불어났을 거예요(10-3).",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "완료 주문에 내역을 이었어요. 이 SQL이 센 수는?",
        code: "SELECT COUNT(*) AS n\nFROM orders o\nJOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE o.status = '완료'",
        options: ["1133", "542", "1712"],
        answer: 0,
        explain: "완료 주문 542건의 내역 줄이 1133줄이에요. 주문 수가 아니라 줄 수를 셌어요. 1712는 수량 합이에요.",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "같은 표에서 주문을 겹침 없이 센 이 SQL의 결과 값은?",
        code: "SELECT COUNT(DISTINCT o.order_id) AS n\nFROM orders o\nJOIN order_items oi\n  ON o.order_id = oi.order_id\nWHERE o.status = '완료'",
        options: ["542", "1133", "591"],
        answer: 0,
        explain: "불어난 1133행 속 주문 번호를 한 번씩만 세면 542건이에요. 591은 취소까지 센 주문 수예요.",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "2번 가게 물건에 내역을 LEFT JOIN으로 이었어요. 이 SQL의 결과 값은?",
        code: "SELECT COUNT(oi.item_id) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2",
        options: ["186", "4", "5"],
        answer: 0,
        explain: "2번 가게 물건이 팔린 줄 186줄이에요. 가짓수가 아니라 줄 수예요. 안 팔린 꿀떡 줄은 빈칸이라 세지 않았어요.",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "같은 이음에서 겹침 없이 센 이 SQL의 결과 값은?",
        code: "SELECT COUNT(DISTINCT oi.item_id) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE i.shop_id = 2",
        options: ["4", "5", "186"],
        answer: 0,
        explain: "팔린 적 있는 물건 4가지예요. 꿀떡은 짝이 없어 oi.item_id가 빈칸이라 COUNT가 세지 않아요.",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "가게마다 팔린 가짓수를 셀 때 COUNT(DISTINCT i.item_id)가 늘 5인 까닭은?",
        options: [
          "왼쪽 물건 표 열이라, 안 팔린 물건도 LEFT JOIN이 남긴 행에 값이 있어서",
          "DISTINCT가 빈칸을 5로 세서",
          "가게마다 다 팔려서",
        ],
        answer: 0,
        explain: "왼쪽 표의 열은 짝이 없어도 차 있어요. 짝이 있는지를 세려면 오른쪽 표의 열을 세요(11-3과 같은 까닭).",
      },
      {
        type: "blank", concept: "adv_join_fanout",
        q: "손님 종류마다 주문해 본 손님 수가 나오게 빈자리를 채워 보세요.",
        code: "SELECT c.kind,\n  COUNT(___ o.customer_id)\n    AS buyers\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nGROUP BY c.kind",
        chips: ["DISTINCT", "*", "ORDER BY"],
        answer: 0,
        explain: "주문마다 한 행이라 겹침을 빼야 사람 수예요. 도깨비 23, 사람 22, 여우 12명이에요. 다른 칩은 그 자리에 올 수 없어 단서가 나와요.",
      },
      {
        type: "order", concept: "adv_join_fanout",
        q: "박서연 님(1번)의 주문 건수를, 내역과 이은 표에서 겹침 없이 세게 줄을 놓아 보세요.",
        lines: ["SELECT COUNT(DISTINCT o.order_id)", "AS orders_n", "FROM orders o", "JOIN order_items oi", "ON o.order_id = oi.order_id", "WHERE o.customer_id = 1"],
        expect: "orders_n\n32",
        explain: "이은 표는 63행이지만 주문은 32건이에요. 겹침 없이 세서 불어난 행에 속지 않았어요.",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "손님 종류마다 손님 수 people과 주문해 본 손님 수 buyers를 보인 결과는?",
        options: [
          { sql: "SELECT c.kind,\n  COUNT(DISTINCT c.customer_id)\n    AS people,\n  COUNT(DISTINCT o.customer_id)\n    AS buyers\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nGROUP BY c.kind" },
          { sql: "SELECT c.kind,\n  COUNT(*) AS people,\n  COUNT(o.customer_id) AS buyers\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nGROUP BY c.kind" },
          { sql: "SELECT c.kind,\n  COUNT(DISTINCT c.customer_id)\n    AS people,\n  COUNT(DISTINCT c.customer_id)\n    AS buyers\nFROM customers c\nLEFT JOIN orders o\n  ON c.customer_id = o.customer_id\nGROUP BY c.kind" },
        ],
        answer: 0, tables: ["customers", "orders"],
        explain: "도깨비 24·23, 사람 24·22, 여우 12·12인 표예요. DISTINCT가 없으면 주문 수가 나오고, 왼쪽 열만 세면 안 산 손님도 세어져요.",
      },
      {
        type: "choice", concept: "adv_join_fanout",
        q: "LEFT JOIN 뒤 COUNT(DISTINCT c.customer_id)와 COUNT(DISTINCT o.customer_id)의 차이는?",
        options: [
          "앞은 손님 수, 뒤는 그중 주문한 손님 수(짝 없으면 빈칸이라 안 셈)",
          "둘은 늘 같다",
          "뒤는 주문 건수다",
        ],
        answer: 0,
        explain: "c는 왼쪽 표라 모든 손님이, o는 오른쪽 표라 짝 있는 손님만 세어져요. 은행나무마을은 9명 중 7명이에요.",
      },
      {
        id: "11-A2-b1", type: "build", concept: "adv_join_fanout",
        q: "가게마다 팔린 적 있는 물건이 몇 가지인지 sold_kinds라는 이름으로 보여 줘",
        cards: ["SELECT", "i.shop_id,", "COUNT(DISTINCT oi.item_id)", "AS sold_kinds", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "GROUP BY", "i.shop_id"],
        extra: ["COUNT(oi.item_id)", "COUNT(DISTINCT i.item_id)"],
        tables: ["items", "order_items"],
        hints: [
          "물건에 내역을 이으면 판 줄마다 행이 불어나니, 오른쪽 물건 번호를 겹침 없이 세요.",
          "COUNT(DISTINCT oi.item_id) 카드에 이름을 붙이고 가게로 묶어요.",
        ],
        explain: "2·6번 4가지, 나머지 5가지예요. DISTINCT가 없으면 판 줄 수(209 …), 왼쪽 i.item_id를 세면 안 팔린 것까지 늘 5예요.",
      },
      {
        id: "11-A2-b2", type: "build", concept: "adv_join_fanout",
        q: "마을마다 주문해 본 손님이 몇 명인지 보여 줘(주문 없는 손님도 남겨 이어서)",
        cards: ["SELECT", "c.village,", "COUNT(DISTINCT o.customer_id)", "FROM", "customers c", "LEFT JOIN orders o", "ON", "c.customer_id = o.customer_id", "GROUP BY", "c.village"],
        extra: ["COUNT(o.customer_id)", "COUNT(DISTINCT c.customer_id)"],
        tables: ["customers", "orders"],
        hints: [
          "주문마다 한 행으로 불어나니, 오른쪽 주문 표의 손님 번호를 겹침 없이 세요.",
          "SELECT c.village, 다음에 COUNT(DISTINCT o.customer_id)를 놓아요.",
        ],
        explain: "개울마을 7명, 은행나무마을 7명처럼 나와요. DISTINCT가 없으면 주문 수(큰바위마을 123), 왼쪽 c를 세면 안 산 손님까지 세어져요.",
      },
      {
        type: "check", concept: "adv_join_fanout",
        q: "이어서 불어난 행을 셀 때 맞는 말은?",
        options: [
          "짝이 여럿이면 행이 불어나니, 가짓수·사람 수는 오른쪽 열을 COUNT(DISTINCT)로 센다",
          "JOIN한 뒤 COUNT(*)는 늘 왼쪽 표의 행 수다",
          "LEFT JOIN 뒤 COUNT(DISTINCT 왼쪽 열)이 짝 있는 것만 센다",
        ],
        answer: 0,
        explain: "무엇을 세는지 먼저 정해요. 줄은 COUNT(*), 주문·물건·사람은 그 번호를 겹침 없이, 짝이 있는지는 오른쪽 열로!",
      },
    ],
  },
  {
    id: "11-A3", chapter: 11, isAdvanced: true, title: "묶음 판매 점검",
    goal: "주문 내역을 LEFT JOIN해 0까지 세고 짝 없는 주문을 찾는다",
    summary: [
      "의뢰: 한 번에 3개씩 팔린 횟수",
      "물건을 왼쪽에, 수량 조건은 ON에 AND",
      "짝 없는 쪽은 오른쪽 번호 IS NULL로",
    ],
    cards: [
      {
        say: "11장에서 짝 없는 행을 0으로 셌죠? 오늘은 의뢰예요! 도깨비 국밥집 달래 할멈이 「한 번에 3개씩 묶어 팔린 게 몇 번인지, 한 번도 없으면 0으로 알려 주게」래요. 수량은 주문 내역에 있어 이어야 해요. 아래는 할멈네 물건이에요.",
        sql: "SELECT i.name,\n  COUNT(oi.order_id) AS bulk\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\n  AND oi.qty = 3\nWHERE i.shop_id = 1\nGROUP BY i.item_id, i.name",
      },
      {
        say: "할멈이 하나 더 물었어요. 「우리 가게 물건이 하나도 안 담긴 주문은 몇 건인가?」 국밥집 물건 번호는 1~5번이에요. 주문을 왼쪽에, 그 물건 조건은 ON에 AND로 붙이고, 짝이 없는 주문만 IS NULL로 골라요(11-2).",
        sql: "SELECT o.order_id, oi.item_id\nFROM orders o\nLEFT JOIN order_items oi\n  ON o.order_id = oi.order_id\n  AND oi.item_id <= 5\nWHERE o.order_id <= 6",
      },
    ],
    items: [
      {
        type: "choice", concept: "adv_apply_11",
        q: "「3개씩 팔린 횟수」를 물건 표만으로 셀 수 없는 까닭은?",
        options: [
          "한 번에 담긴 수량(qty)은 주문 내역 표에 있어서",
          "물건 표에는 shop_id가 없어서",
          "물건 표는 GROUP BY로 묶을 수 없어서",
        ],
        answer: 0,
        explain: "물건 표에는 값과 재고뿐이에요. 팔린 수량은 주문 내역에 있어 물건 번호로 이어야 해요.",
      },
      {
        type: "choice", concept: "adv_apply_11",
        q: "물건 표를 왼쪽(FROM)에, 주문 내역을 LEFT JOIN으로 잇는 까닭은?",
        options: [
          "3개씩 팔린 적이 없는 물건도 행으로 남겨 0으로 보이려고",
          "주문 내역 표가 커서 빨라지려고",
          "주문 내역에는 item_id가 없어서",
        ],
        answer: 0,
        explain: "LEFT JOIN은 왼쪽 행을 모두 남겨요. JOIN이면 짝 없는 방망이들이 빠져 「0번」을 보일 수 없어요.",
      },
      {
        type: "choice", concept: "adv_apply_11",
        q: "COUNT(*) 대신 COUNT(oi.order_id)로 세는 까닭은?",
        options: [
          "짝 없는 물건도 빈칸 행 하나가 남아 COUNT(*)는 1로 세서",
          "COUNT(*)는 GROUP BY와 함께 쓸 수 없어서",
          "oi.order_id가 물건 번호라서",
        ],
        answer: 0,
        explain: "11-3과 같아요. 오른쪽 열은 짝이 없으면 빈칸이라 0이 돼요. COUNT(*)면 한 번도 없는 물건이 1로 보여요.",
      },
      {
        type: "choice", concept: "adv_apply_11",
        q: "수량 조건을 WHERE로 옮긴 이 SQL의 결과는 몇 행일까요?",
        code: "SELECT i.shop_id,\n  COUNT(oi.order_id) AS bulk\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\nWHERE oi.qty = 3\nGROUP BY i.shop_id",
        options: ["6행", "8행", "2행"],
        answer: 0,
        explain: "WHERE가 이은 뒤에 걸러 3개씩 팔린 줄이 없는 공방 7·8번이 사라져 6행이에요. 0인 가게를 보이려면 조건은 ON에(11-4).",
      },
      {
        type: "choice", concept: "adv_apply_11",
        q: "도라지(16번 물건)가 3개씩 팔린 횟수, 이 SQL의 결과 값은?",
        code: "SELECT COUNT(oi.order_id) AS bulk\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\n  AND oi.qty = 3\nWHERE i.item_id = 16",
        options: ["11", "66", "0"],
        answer: 0,
        explain: "도라지는 66번 팔렸는데 그중 한 번에 3개씩은 11번이에요. 66은 수량 조건 없이 센 줄 수예요.",
      },
      {
        type: "choice", concept: "adv_apply_11",
        q: "도깨비방망이(31번 물건)로 바꾸면 결과 값은?",
        code: "SELECT COUNT(oi.order_id) AS bulk\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\n  AND oi.qty = 3\nWHERE i.item_id = 31",
        options: ["0", "1", "NULL"],
        answer: 0,
        explain: "짝이 없어 빈칸 행 하나뿐이라 COUNT(oi.order_id)는 0이에요. NULL이 아니라 0! COUNT는 셀 게 없으면 0이에요.",
      },
      {
        type: "blank", concept: "adv_apply_11",
        q: "국밥집 물건(1~5번)이 하나도 안 담긴 주문만 세게 빈자리를 채워 보세요.",
        code: "SELECT COUNT(*) AS n\nFROM orders o\nLEFT JOIN order_items oi\n  ON o.order_id = oi.order_id\n  AND oi.item_id <= 5\nWHERE oi.order_id ___",
        chips: ["IS NULL", "IS NOT NULL", "= NULL"],
        answer: 0,
        explain: "짝이 없는 주문만 빈칸이라 IS NULL로 408건이에요. IS NOT NULL은 국밥집 물건이 담긴 줄 209줄, = NULL은 0이에요.",
      },
      {
        type: "order", concept: "adv_apply_11",
        q: "뚝딱 공방(8번) 물건에 3개씩 팔린 주문을 붙이되, 없는 물건도 남게 줄을 놓아 보세요.",
        lines: ["SELECT i.name, oi.order_id", "FROM items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "AND oi.qty = 3", "WHERE i.shop_id = 8"],
        explain: "공방 물건은 3개씩 팔린 적이 없어 다섯 모두 order_id가 빈칸인 한 행씩 남아요. 수량 조건은 ON 뒤 AND, 가게 고르기는 WHERE예요.",
      },
      {
        type: "choice", concept: "adv_apply_11",
        q: "가게마다 한 번에 2개 이상 팔린 횟수를 0까지 보인 결과는?",
        options: [
          { sql: "SELECT i.shop_id,\n  COUNT(oi.order_id) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\n  AND oi.qty >= 2\nGROUP BY i.shop_id" },
          { sql: "SELECT i.shop_id,\n  COUNT(*) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\n  AND oi.qty >= 2\nGROUP BY i.shop_id" },
          { sql: "SELECT i.shop_id,\n  COUNT(oi.order_id) AS n\nFROM items i\nLEFT JOIN order_items oi\n  ON i.item_id = oi.item_id\n  AND oi.qty >= 3\nGROUP BY i.shop_id" },
        ],
        answer: 0, tables: ["items", "order_items"],
        explain: "2개 이상인 줄을 세고 짝 없는 줄은 세지 않은 표예요. COUNT(*)면 짝 없는 물건도 1로 세고, >= 3이면 공방 둘이 0이에요.",
      },
      {
        id: "11-A3-b1", type: "build", concept: "adv_apply_11",
        q: "가게마다 물건이 한 번에 3개씩 팔린 횟수를 bulk라는 이름으로, 없는 가게는 0으로 보여 줘",
        cards: ["SELECT", "i.shop_id,", "COUNT(oi.order_id) AS bulk", "FROM", "items i", "LEFT JOIN order_items oi", "ON i.item_id = oi.item_id", "AND oi.qty = 3", "GROUP BY", "i.shop_id"],
        extra: ["COUNT(*) AS bulk", "JOIN order_items oi"],
        tables: ["items", "order_items"],
        hints: [
          "물건을 모두 남기고 3개씩 담긴 내역만 짝지은 뒤, 오른쪽 열을 가게마다 세요.",
          "ON 뒤에 AND oi.qty = 3, COUNT(oi.order_id)로 세요.",
        ],
        explain: "1·3번 29번, 2번 25번 … 공방 7·8번은 0번이에요. COUNT(*)면 공방이 물건 수 5로, JOIN이면 공방 두 곳이 빠져요.",
      },
      {
        id: "11-A3-b2", type: "build", concept: "adv_apply_11",
        q: "국밥집 물건(1~5번)이 하나도 안 담긴 주문이 몇 건인지 n이라는 이름으로 보여 줘",
        cards: ["SELECT", "COUNT(*) AS n", "FROM", "orders o", "LEFT JOIN order_items oi", "ON o.order_id = oi.order_id", "AND oi.item_id <= 5", "WHERE", "oi.order_id IS NULL"],
        extra: ["oi.order_id IS NOT NULL", "AND oi.item_id <= 10"],
        tables: ["orders", "order_items"],
        hints: [
          "주문을 모두 남기고 국밥집 물건이 담긴 줄만 짝지은 뒤, 짝이 없는 주문만 세요.",
          "ON 뒤에 AND oi.item_id <= 5, WHERE 뒤에 oi.order_id IS NULL이에요.",
        ],
        explain: "408건이에요. 주문 591건 중 국밥집 물건이 담긴 183건을 뺀 수죠. IS NOT NULL이면 담긴 줄 209줄, 10번까지면 떡방 물건도 빼서 283건이에요.",
      },
      {
        type: "check", concept: "adv_apply_11",
        q: "달래 할멈의 묶음 판매 점검 SQL에 대해 맞는 말은?",
        options: [
          "물건을 왼쪽에 두고 수량 조건은 ON에, 세기는 오른쪽 열로 해서 0인 것까지 보인다",
          "수량 조건은 WHERE에 둬야 0인 물건이 보인다",
          "COUNT(*)로 세도 짝 없는 물건이 0으로 나온다",
        ],
        answer: 0,
        explain: "LEFT JOIN·ON의 AND·COUNT(오른쪽 열), 11장 세 가지를 함께 썼어요. 다른 장부를 이어야만 답할 수 있는 「없는 것」까지 셌어요.",
      },
    ],
  },
];
