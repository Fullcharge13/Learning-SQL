// 분석 보고서 공방 (v0.5, 설계 docs/specs/2026-11-18-분석-보고서-공방-설계.md §2·§4). 검사: node tests/reports.js
//
// REPORTS: [{ id: "R1"…(학습자 저장에 남으니 바꾸지 않음), need: 열리는 장(그 장을 끝내면),
//   client: 의뢰인(shops.owner), shop: 그 가게 이름(shops.name), title: 보고서 제목,
//   intro: 두억이가 의뢰를 전하는 말, finale: 완성 창에 보이는 의뢰인 한마디,
//   sections: [3~4개 { goal: 과제(학습자가 두억이에게 부탁하는 말투, 조립 화면의 q),
//     say: 결과가 보고서에 들어간 뒤 두억이 말, show: "table" | "bars" | "number",
//     build: { id: "R1-1", cards, extra, tables, hints } — 레슨 build 문제와 같은 모양(점검기 재사용),
//     conclude: { q, options: 2~3개, answer, why } — 한 줄 결론,
//     check(rows): 정답 결과 행으로 결론 정답이 맞는지(검사기가 돌림, 빌드에서 빠짐) }] }]
//
// 쓰기 규칙: 낱말은 need장까지. 카드 더미 12장 이하(정답 10장 + 헷갈림 2장 이상). 카드 크기는 그 장 레슨과 같게
//   (5장 이하 보고서 R1은 심화 1~5장처럼 판정 R51 구절 카드, 8·11장은 R38·R45, 14·16장은 R47 덩어리 카드).
//   차례가 있는 결과는 고유한 열까지 ORDER BY(R13). 숫자·이름은 data/market.sql로 실행해 확인한 것만.
//
// 장터 데이터에서 확인한 것(node tests/reports.js가 check로 다시 확인):
// - R1: 가게 8곳은 먹거리·약재·잡화·공방 두 곳씩. 가장 싼 다섯: 식혜 5, 인절미 6, 한지 6, 송편 7, 도토리묵 8
//   (꿀떡도 8엽전이지만 물건 번호 10이라 도토리묵(3) 뒤 여섯째). 가장 비싼 다섯: 금방망이 400 … 쇠솥 260. 400 ÷ 5 = 80배.
// - R2: 바람 보따리(6번) 갓 110 · 노리개 45 · 담뱃대 33 · 복주머니 28 · 보따리 16. 가게별 평균 값 7번 266, 8번 220,
//   6번 46.4, 3번 41.8 …(갓을 빼면 6번 평균은 122 ÷ 4 = 30.5). 재고 10개 아래 물건이 둘 이상인 가게: 3번 3개, 8번 2개.
// - R3: 마을별 손님 큰바위마을 11 … 여우고개 3(솔바위골·은행나무마을 9명씩). 마을별 주문(취소 포함) 은행나무마을 103,
//   솔바위골 90(완료만 세도 92 · 83이라 결론이 같음). 한 번도 주문하지 않은 손님: 임바다(개울마을)·표다솜·돌쇠(은행나무마을).
//   주문은 「몇 번 찾아왔나」를 보려고 취소도 셈(매출이 아니라 방문 횟수). 매출은 R4·R5에서도 다루지 않는다(아래).
// - R4: 떡방 값 순위 약과 9 · 꿀떡 8 · 송편 7 · 인절미 6 · 식혜 5(값이 모두 달라 RANK가 1~5). 가게마다 가장 비싼 물건 8개 중
//   약과 9엽전이 가장 쌈. 장터 전체 비싼 차례 RANK에서 약과는 33등(메밀전도 9엽전이라 함께 33등, 다음은 35등).
//   ※ 설계 초안의 「매출 순위」는 세 표(order_items·items·orders 완료)를 잇고 묶고 창 함수까지 써야 해서 카드 13장을
//     넘는다(카드 30칸 한도). 취소를 함께 세면 떡방 2등(약과 70 · 송편 67 → 완료만 59 · 64)과 국밥집 1등이 뒤바뀌어
//     쓰지 않았다. 판정 R47처럼 물건 표의 값 순위로 같은 모양(RANK·PARTITION BY·WITH)을 조립한다.
// - R5: 달별 완료 주문 01 28 · 02 21 · 03 24 · 04 44 · 05 35 · 06 42 · 07 56 · 08 41 · 09 36 · 10 41 · 11 58 · 12 116.
//   여름(06~08) 139건 > 12월 116건. 전달보다 가장 크게 는 달 12월 +58, 가장 크게 준 달 08월 −15.
//   ※ 설계 초안의 「달별 매출」·「약재 가게 여름 비중」은 세·네 표를 이어야 해 카드 12장에 들지 않는다. 주문 표로
//     계절 무늬를 보고, 약재 무늬는 17장(17-?의 약재 줄 비중 6~8월 45% 넘음)으로 넘긴다는 말만 finale에 둔다.

export const REPORTS = [
  {
    id: "R1", need: 5, client: "최보부", shop: "구름 잡화점", title: "장터 안내 책자",
    intro: "구름 잡화점 최보부 님이 의뢰를 맡겼어요: 장터에 처음 온 손님에게 줄 안내 책자를 만들고 싶대요. 가게 목록부터 싼 물건, 비싼 물건까지 함께 채워 봐요!",
    finale: "고마워요! 이 책자를 잡화점 문 앞에 걸어 둘게요. 처음 온 손님도 이제 길을 안 잃겠어요.",
    sections: [
      {
        goal: "가게의 분류, 이름, 주인을 분류 차례로 보여 줘(같은 분류는 가게 번호 차례)",
        say: "분류가 같은 가게끼리 붙어 섰어요. 분류는 가나다 차례, 같은 분류 안에서는 shop_id 차례예요.",
        show: "table",
        build: {
          id: "R1-1",
          cards: ["SELECT", "category,", "name,", "owner", "FROM", "shops", "ORDER BY", "category,", "shop_id"],
          extra: ["category DESC,", "name"],
          tables: ["shops"],
          hints: [
            "가게 표에서 열 셋을 고르고, 분류로 먼저 줄 세운 뒤 가게 번호로 한 번 더 세워요.",
            "SELECT 뒤에 category, name, owner를 쉼표로 잇고, ORDER BY 뒤에 category, 다음 shop_id를 놓아요.",
          ],
        },
        conclude: {
          q: "표를 보고 고른 한 줄 결론은?",
          options: ["먹거리 가게가 가장 많아요", "분류마다 가게가 두 곳씩 있어요", "공방은 한 곳뿐이에요"],
          answer: 1,
          why: "공방·먹거리·약재·잡화가 두 곳씩, 모두 8곳이에요. 어느 분류도 더 많거나 적지 않아요.",
        },
        check(rows) {
          const n = {};
          for (const [cat] of rows) n[cat] = (n[cat] || 0) + 1;
          return rows.length === 8 && Object.keys(n).length === 4 && Object.values(n).every((v) => v === 2);
        },
      },
      {
        goal: "가장 싼 물건 다섯 가지의 이름과 값을 싼 차례로 보여 줘(같은 값은 물건 번호 차례)",
        say: "막대가 짧을수록 싸요! 인절미와 한지는 둘 다 6엽전이라 item_id가 작은 인절미가 먼저 섰어요.",
        show: "bars",
        build: {
          id: "R1-2",
          cards: ["SELECT", "name,", "price", "FROM", "items", "ORDER BY", "price,", "item_id", "LIMIT 5"],
          extra: ["price DESC,", "LIMIT 3"],
          tables: ["items"],
          hints: [
            "물건 표에서 이름과 값을 고르고, 값이 싼 차례로 세운 뒤 다섯 줄만 남겨요.",
            "ORDER BY 뒤에 price, 다음 item_id를 놓고, 끝에 LIMIT 5를 붙여요.",
          ],
        },
        conclude: {
          q: "막대를 보고 고른 한 줄 결론은?",
          options: ["가장 싼 식혜는 6엽전이에요", "값이 같은 물건은 없어요", "다섯 가지 모두 10엽전이 안 돼요"],
          answer: 2,
          why: "가장 비싼 도토리묵도 8엽전이에요. 식혜는 5엽전이고, 인절미와 한지는 6엽전으로 값이 같아요.",
        },
        check(rows) {
          const prices = rows.map((r) => r[1]);
          return rows.length === 5 && rows[0][0] === "식혜" && rows[0][1] === 5 && prices.every((p) => p < 10)
            && new Set(prices).size < prices.length;
        },
      },
      {
        goal: "가장 비싼 물건 다섯 가지의 이름과 값을 비싼 차례로 보여 줘(같은 값은 물건 번호 차례)",
        say: "이번엔 막대가 쭉쭉 길어요! 다섯째 쇠솥도 260엽전이에요. 앞 절의 싼 물건과 견줘 볼까요?",
        show: "bars",
        build: {
          id: "R1-3",
          cards: ["SELECT", "name,", "price", "FROM", "items", "ORDER BY", "price DESC,", "item_id", "LIMIT 5"],
          extra: ["price,", "LIMIT 7"],
          tables: ["items"],
          hints: [
            "앞 절과 거의 같아요. 이번엔 값이 비싼 차례로 세워요.",
            "ORDER BY 뒤에 price DESC, 다음 item_id를 놓고, 끝에 LIMIT 5를 붙여요.",
          ],
        },
        conclude: {
          q: "두 막대 그래프를 견주면?",
          options: ["가장 비싼 금방망이는 가장 싼 식혜의 80배예요", "다섯 가지 모두 300엽전이 넘어요", "장승이 가장 비싸요"],
          answer: 0,
          why: "금방망이 400엽전 ÷ 식혜 5엽전 = 80배예요. 은방망이 280, 쇠솥 260은 300엽전이 안 되고, 장승은 350엽전으로 둘째예요.",
        },
        check(rows) {
          return rows.length === 5 && rows[0][0] === "금방망이" && rows[0][1] === 400 && rows[0][1] / 5 === 80
            && rows.some((r) => r[1] < 300) && rows[1][0] === "장승";
        },
      },
    ],
  },
  {
    id: "R2", need: 8, client: "오영감", shop: "바람 보따리", title: "가게 성적표",
    intro: "바람 보따리 오영감 님의 의뢰예요: 「우리 가게 물건값이 장터에서 어느 정도인지, 재고가 모자란 물건이 많은 가게는 어딘지 알고 싶구먼.」 GROUP BY로 가게 성적표를 만들어 봐요!",
    finale: "허허, 갓 하나가 우리 가게 평균을 끌어올리고 있었구먼! 성적표 잘 받았네. 재고는 이웃 가게에도 일러 주겠네.",
    sections: [
      {
        goal: "바람 보따리(6번 가게) 물건의 이름과 값을 비싼 차례로 보여 줘(같은 값은 물건 번호 차례)",
        say: "오영감 님 가게 물건 다섯 가지예요. 맨 위 갓 막대만 훌쩍 길어요!",
        show: "bars",
        build: {
          id: "R2-1",
          cards: ["SELECT", "name,", "price", "FROM", "items", "WHERE", "shop_id = 6", "ORDER BY", "price DESC,", "item_id"],
          extra: ["price,", "LIMIT 3"],
          tables: ["items"],
          hints: [
            "물건 표에서 6번 가게 물건만 거르고, 값이 비싼 차례로 세워요.",
            "WHERE shop_id = 6 다음에 ORDER BY price DESC, item_id를 놓아요.",
          ],
        },
        conclude: {
          q: "막대를 보고 고른 한 줄 결론은?",
          options: ["다섯 가지 값이 모두 비슷해요", "갓 하나만 100엽전이 넘어요", "보따리가 가장 비싸요"],
          answer: 1,
          why: "갓은 110엽전이고 둘째인 노리개는 45엽전이에요. 보따리는 16엽전으로 가장 싸요.",
        },
        check(rows) {
          return rows.length === 5 && rows[0][0] === "갓" && rows.filter((r) => r[1] > 100).length === 1
            && rows[4][0] === "보따리";
        },
      },
      {
        goal: "가게 번호마다 물건 평균 값을 avg_price로, 평균이 높은 차례로 보여 줘(같으면 가게 번호 차례)",
        say: "가게마다 평균 값을 냈어요. 공방 두 곳(7번·8번)이 훨씬 높고, 6번 바람 보따리가 그다음이에요.",
        show: "table",
        build: {
          id: "R2-2",
          cards: ["SELECT", "shop_id,", "AVG(price) AS avg_price", "FROM", "items", "GROUP BY", "shop_id", "ORDER BY", "avg_price DESC,", "shop_id"],
          extra: ["avg_price,", "MAX(price) AS avg_price"],
          tables: ["items"],
          hints: [
            "물건 표를 가게 번호로 묶고, 묶음마다 값의 평균을 내요. 그다음 평균이 높은 차례로 세워요.",
            "SELECT 뒤에 shop_id,와 AVG(price) AS avg_price를, GROUP BY shop_id 뒤에 ORDER BY avg_price DESC, shop_id를 놓아요.",
          ],
        },
        conclude: {
          q: "6번 가게(바람 보따리)의 성적은?",
          options: ["평균 값 1등이에요", "평균 값 꼴찌예요", "공방 두 곳 다음, 3등이에요"],
          answer: 2,
          why: "7번 266엽전, 8번 220엽전 다음이 6번 46.4엽전이에요. 그런데 갓(110엽전)을 빼면 30.5엽전이라 3번 가게(41.8엽전)보다 낮아요. 비싼 물건 하나가 평균을 끌어올려요.",
        },
        check(rows) {
          return rows.length === 8 && rows[0][0] === 7 && rows[1][0] === 8 && rows[2][0] === 6
            && Math.abs(rows[2][1] - 46.4) < 1e-9 && rows[3][0] === 3 && rows[3][1] > 30.5;
        },
      },
      {
        goal: "재고가 10개 아래인 물건이 둘 이상인 가게 번호를 보여 줘",
        say: "WHERE가 먼저 재고 적은 물건만 남기고, HAVING이 묶음을 걸렀어요. 두 가게가 남았어요!",
        show: "table",
        build: {
          id: "R2-3",
          cards: ["SELECT", "shop_id", "FROM", "items", "WHERE", "stock < 10", "GROUP BY", "shop_id", "HAVING", "COUNT(*) >= 2"],
          extra: ["COUNT(*) > 2", "stock > 10"],
          tables: ["items"],
          hints: [
            "재고가 10개 아래인 물건만 남긴 뒤 가게 번호로 묶어 세고, 둘 이상인 묶음만 남겨요.",
            "WHERE stock < 10, GROUP BY shop_id, HAVING COUNT(*) >= 2 차례예요.",
          ],
        },
        conclude: {
          q: "오영감 님께 드릴 한 줄 결론은?",
          options: ["3번과 8번 가게가 물건을 서둘러 채워야 해요", "6번 가게도 재고가 모자라요", "재고가 모자란 가게는 없어요"],
          answer: 0,
          why: "3번 산삼 약방은 3가지, 8번 뚝딱 공방은 2가지가 10개 아래예요. 5번 가게 짚신은 0개지만 한지는 재고가 빈칸(NULL)이라 세지 않아 하나뿐이에요.",
        },
        check(rows) {
          return rows.length === 2 && rows[0][0] === 3 && rows[1][0] === 8 && !rows.some((r) => r[0] === 6);
        },
      },
    ],
  },
  {
    id: "R3", need: 11, client: "달래 할멈", shop: "도깨비 국밥집", title: "단골 마을 보고서",
    intro: "도깨비 국밥집 달래 할멈의 의뢰예요: 「국밥 배달을 시작하려는데, 어느 마을 손님이 자주 오는지 알려 주렴.」 마을을 묶고, 표를 이어 단골 마을을 찾아봐요!",
    finale: "아이고, 주문이 가장 많은 큰바위마을부터 배달을 돌아야겠구나. 은행나무마을의 아직 안 와 본 손님한테는 국밥 맛보기를 들고 가 보마. 고맙다!",
    sections: [
      {
        goal: "마을마다 손님 수를 n으로, 손님이 많은 차례로 보여 줘(같으면 마을 이름 차례)",
        say: "큰바위마을 막대가 가장 길어요. 솔바위골과 은행나무마을은 9명씩이라 이름 차례로 섰어요.",
        show: "bars",
        build: {
          id: "R3-1",
          cards: ["SELECT", "village,", "COUNT(*) AS n", "FROM", "customers", "GROUP BY", "village", "ORDER BY", "n DESC,", "village"],
          extra: ["n,", "COUNT(age) AS n"],
          tables: ["customers"],
          hints: [
            "손님 표를 마을로 묶어 세고, 많은 차례로 세워요. 같으면 마을 이름으로 한 번 더 세워요.",
            "GROUP BY village 다음에 ORDER BY n DESC, village를 놓아요.",
          ],
        },
        conclude: {
          q: "막대를 보고 고른 한 줄 결론은?",
          options: ["큰바위마을 손님이 11명으로 가장 많아요", "모든 마을의 손님 수가 같아요"],
          answer: 0,
          why: "큰바위마을 11명이 1등, 여우고개가 3명으로 가장 적어요.",
        },
        check(rows) {
          const last = rows[rows.length - 1];
          return rows[0][0] === "큰바위마을" && rows[0][1] === 11 && last[0] === "여우고개" && last[1] === 3;
        },
      },
      {
        goal: "손님 표와 주문 표를 이어 마을마다 주문 수를 n으로 보여 줘",
        say: "주문은 취소된 것도 함께 셌어요. 몇 번 찾아왔는지가 궁금하니까요! 큰바위마을이 123건으로 가장 많아요.",
        show: "bars",
        build: {
          id: "R3-2",
          cards: ["SELECT", "c.village,", "COUNT(*) AS n", "FROM", "customers c", "JOIN orders o", "ON", "c.customer_id = o.customer_id", "GROUP BY", "c.village"],
          extra: ["LEFT JOIN orders o", "c.customer_id = o.order_id"],
          tables: ["customers", "orders"],
          hints: [
            "손님 표와 주문 표를 손님 번호로 이은 뒤, 마을로 묶어 주문 행을 세요.",
            "FROM customers c JOIN orders o ON c.customer_id = o.customer_id 다음에 GROUP BY c.village예요.",
          ],
        },
        conclude: {
          q: "1절의 손님 수와 견주면?",
          options: ["손님이 9명씩인 두 마을 중 은행나무마을 주문이 더 많아요", "손님이 9명씩인 두 마을은 주문 수도 같아요"],
          answer: 0,
          why: "은행나무마을과 솔바위골은 손님이 9명씩인데 주문은 103건과 90건이에요. 손님 수가 같아도 단골의 정도는 달라요.",
        },
        check(rows) {
          const n = Object.fromEntries(rows);
          return n["은행나무마을"] === 103 && n["솔바위골"] === 90 && n["큰바위마을"] > n["여우고개"];
        },
      },
      {
        goal: "한 번도 주문하지 않은 손님이 몇 명인지 n 하나로 보여 줘",
        say: "LEFT JOIN으로 짝 없는 손님만 남겨 셌어요. 60명 가운데 3명이에요!",
        show: "number",
        build: {
          id: "R3-3",
          cards: ["SELECT", "COUNT(*) AS n", "FROM", "customers c", "LEFT JOIN orders o", "ON", "c.customer_id = o.customer_id", "WHERE", "o.order_id IS NULL"],
          extra: ["JOIN orders o", "o.order_id IS NOT NULL", "COUNT(o.order_id) AS n"],
          tables: ["customers", "orders"],
          hints: [
            "손님 표에 주문 표를 LEFT JOIN으로 이으면, 주문이 없는 손님은 주문 칸이 빈칸(NULL)이 돼요.",
            "WHERE o.order_id IS NULL로 짝 없는 손님만 남기고, 남은 행을 COUNT(*)로 세요.",
          ],
        },
        conclude: {
          q: "달래 할멈께 드릴 한 줄 결론은?",
          options: ["모든 손님이 한 번은 주문했어요", "손님 절반이 아직 주문하지 않았어요", "손님 60명 중 3명은 아직 한 번도 주문하지 않았어요"],
          answer: 2,
          why: "임바다(개울마을), 표다솜·돌쇠(은행나무마을) 세 명이에요. 은행나무마을은 9명 중 7명만 주문하고도 103건이에요.",
        },
        check(rows) {
          return rows.length === 1 && rows[0][0] === 3;
        },
      },
    ],
  },
  {
    id: "R4", need: 14, client: "금순", shop: "여우골 떡방", title: "값 순위표",
    intro: "여우골 떡방 금순 님의 의뢰예요: 「우리 떡값이 장터에서 어디쯤인지 순위표로 보고 싶어요.」 RANK와 PARTITION BY로 순위표를 만들어 봐요!",
    finale: "약과가 33등이었다니! 우리 떡은 장터에서 가장 부담 없는 값이네요. 순위표는 떡방 벽에 붙일게요. 고마워요!",
    sections: [
      {
        goal: "떡방(2번 가게) 물건의 이름, 값, 비싼 차례 순위 rk를 보여 줘",
        say: "떡방 물건 다섯에 RANK로 순위를 붙였어요. 값이 모두 달라서 1등부터 5등까지 하나씩이에요.",
        show: "table",
        build: {
          id: "R4-1",
          cards: ["SELECT", "name, price,", "RANK() OVER", "(ORDER BY price DESC)", "AS rk", "FROM", "items", "WHERE", "shop_id = 2"],
          extra: ["(ORDER BY price)", "shop_id = 3"],
          tables: ["items"],
          hints: [
            "떡방 물건만 거르고, RANK() OVER 괄호 안에 비싼 차례를 적어요.",
            "RANK() OVER (ORDER BY price DESC) AS rk, 그리고 WHERE shop_id = 2예요.",
          ],
        },
        conclude: {
          q: "떡방 순위표를 보고 고른 한 줄 결론은?",
          options: ["떡방 물건은 모두 10엽전이 안 돼요", "약과가 떡방에서 가장 싸요", "떡방에는 값이 같은 물건이 있어요"],
          answer: 0,
          why: "1등 약과도 9엽전이에요. 약과는 가장 비싼 쪽이고, 다섯 값은 모두 달라요.",
        },
        check(rows) {
          const prices = rows.map((r) => r[1]);
          return rows.length === 5 && prices.every((p) => p < 10) && new Set(prices).size === 5
            && rows.find((r) => r[2] === 1)[0] === "약과";
        },
      },
      {
        goal: "가게마다 가장 비싼 물건(가게 안 순위 1등)의 이름과 값을 보여 줘",
        say: "PARTITION BY로 가게마다 순위를 따로 매기고, 1등만 남겼어요. 바깥 ORDER BY로 싼 1등부터 세웠어요.",
        show: "bars",
        build: {
          id: "R4-2",
          cards: ["WITH ranked AS", "(SELECT shop_id, name, price,", "RANK() OVER", "(PARTITION BY shop_id", "ORDER BY price DESC) AS rk", "FROM items)", "SELECT name, price FROM ranked", "WHERE rk = 1", "ORDER BY price, shop_id"],
          extra: ["(PARTITION BY item_id", "ORDER BY price) AS rk", "WHERE rk = 2"],
          tables: ["items"],
          hints: [
            "WITH로 가게마다 값 순위를 붙인 중간 표를 만들고, 바깥에서 1등만 골라요.",
            "OVER 괄호 안에 PARTITION BY shop_id와 ORDER BY price DESC를, 바깥은 WHERE rk = 1이에요.",
          ],
        },
        conclude: {
          q: "여덟 가게의 1등 물건을 견주면?",
          options: ["떡방의 1등 약과가 가장 싸요", "산삼이 1등 물건 중 가장 비싸요"],
          answer: 0,
          why: "약과는 9엽전, 둘째로 싼 국밥집 수육도 25엽전이에요. 가장 비싼 1등은 금방망이 400엽전이에요.",
        },
        check(rows) {
          const min = rows.reduce((a, r) => (r[1] < a[1] ? r : a));
          const max = rows.reduce((a, r) => (r[1] > a[1] ? r : a));
          return rows.length === 8 && min[0] === "약과" && min[1] === 9 && max[0] === "금방망이";
        },
      },
      {
        goal: "장터 물건 전체를 비싼 차례로 순위 rk를 매겼을 때, 약과의 순위만 보여 줘",
        say: "물건 40가지 가운데 약과는 33등! 9엽전인 메밀전도 함께 33등이라, RANK는 그다음을 35등으로 건너뛰어요.",
        show: "number",
        build: {
          id: "R4-3",
          cards: ["WITH ranked AS", "(SELECT name,", "RANK() OVER", "(ORDER BY price DESC) AS rk", "FROM items)", "SELECT rk FROM ranked", "WHERE name = '약과'"],
          extra: ["DENSE_RANK() OVER", "(ORDER BY price) AS rk"],
          tables: ["items"],
          hints: [
            "WITH로 모든 물건에 비싼 차례 순위를 붙이고, 바깥에서 약과 한 줄의 순위만 골라요.",
            "중간 표 안은 RANK() OVER (ORDER BY price DESC) AS rk, 바깥은 WHERE name = '약과'예요.",
          ],
        },
        conclude: {
          q: "금순 님께 드릴 한 줄 결론은?",
          options: ["떡방 1등 약과도 장터 전체에서는 값이 싼 쪽이에요", "약과는 장터에서 값이 딱 가운데예요", "약과는 장터에서 비싼 쪽이에요"],
          answer: 0,
          why: "40가지 중 33등이면 뒤에서 여덟째예요. 가운데는 20등 언저리예요.",
        },
        check(rows) {
          return rows.length === 1 && rows[0][0] === 33;
        },
      },
    ],
  },
  {
    id: "R5", need: 16, client: "한약수", shop: "산삼 약방", title: "계절 주문 보고서",
    intro: "산삼 약방 한약수 님의 의뢰예요: 「약재를 언제 넉넉히 들여놓을지 가늠하려고, 장터 전체 주문이 달마다 어떻게 오르내리는지 알고 싶소.」 strftime으로 달을 뽑아 계절 무늬를 찾아봐요!",
    finale: "여름에도 주문이 한 번 솟는구려. 약재 가게만 따로 보면 여름 무늬가 더 뚜렷하다니, 그건 17장에서 같이 봅시다. 수고했소!",
    sections: [
      {
        goal: "완료된 주문만 달(두 자리 숫자)마다 세어 month와 n으로 보여 줘",
        say: "장터 장부는 모두 2026년이라 달만 뽑아도 돼요. 12월 막대가 가장 길고, 7월에도 한 번 불쑥 솟아요!",
        show: "bars",
        build: {
          id: "R5-1",
          cards: ["SELECT", "strftime('%m', ordered_on)", "AS month,", "COUNT(*) AS n", "FROM", "orders", "WHERE", "status = '완료'", "GROUP BY", "month"],
          extra: ["strftime('%d', ordered_on)", "status = '취소'"],
          tables: ["orders"],
          hints: [
            "주문 날짜에서 달만 뽑아 month라 이름 붙이고, 완료 주문만 남겨 달마다 세요.",
            "strftime('%m', ordered_on) AS month, COUNT(*) AS n, WHERE status = '완료', GROUP BY month예요.",
          ],
        },
        conclude: {
          q: "막대를 보고 고른 한 줄 결론은?",
          options: ["12월이 가장 많고, 7월에도 한 번 솟아요", "달마다 주문 수가 거의 같아요", "여름 석 달이 한 해에서 가장 적어요"],
          answer: 0,
          why: "12월 116건이 1등이에요. 7월은 56건으로 앞뒤 달(42건·41건)보다 많아요. 가장 적은 달은 2월 21건이에요.",
        },
        check(rows) {
          const n = Object.fromEntries(rows);
          const top = rows.reduce((a, r) => (r[1] > a[1] ? r : a));
          return rows.length === 12 && top[0] === "12" && top[1] === 116 && n["07"] === 56
            && n["07"] > n["06"] && n["07"] > n["08"] && Math.min(...rows.map((r) => r[1])) === n["02"];
        },
      },
      {
        goal: "여름(6~8월)에 완료된 주문 수 n 하나만 보여 줘",
        say: "strftime이 뽑은 달은 글자라서, 글자 06부터 08까지를 BETWEEN으로 골랐어요. 여름 석 달은 139건이에요!",
        show: "number",
        build: {
          id: "R5-2",
          cards: ["SELECT", "COUNT(*) AS n", "FROM", "orders", "WHERE", "status = '완료'", "AND", "strftime('%m', ordered_on)", "BETWEEN '06' AND '08'"],
          extra: ["BETWEEN '06' AND '09'", "OR"],
          tables: ["orders"],
          hints: [
            "완료 주문 가운데 달이 6~8월인 것만 남겨 세요. 두 조건을 AND로 이어요.",
            "AND 뒤에 strftime('%m', ordered_on) BETWEEN '06' AND '08'을 놓아요.",
          ],
        },
        conclude: {
          q: "1절의 12월(116건)과 견주면?",
          options: ["여름 석 달을 합쳐도 12월 한 달보다 적어요", "여름 석 달을 합치면 12월 한 달보다 많아요"],
          answer: 1,
          why: "6월 42건 + 7월 56건 + 8월 41건 = 139건이라 12월 116건보다 23건 많아요.",
        },
        check(rows) {
          return rows.length === 1 && rows[0][0] === 139 && rows[0][0] > 116;
        },
      },
      {
        goal: "완료 주문의 달별 수 n과, 전달보다 늘어난 수 diff를 달 차례로 보여 줘",
        say: "LAG로 바로 앞 달의 n을 가져와 뺐어요. 1월은 앞 달이 없어서 diff가 빈칸(NULL)이에요.",
        show: "table",
        build: {
          id: "R5-3",
          cards: ["WITH m AS (SELECT", "strftime('%m', ordered_on)", "AS month, COUNT(*) AS n", "FROM orders", "WHERE status = '완료'", "GROUP BY month)", "SELECT month, n,", "n - LAG(n) OVER", "(ORDER BY month) AS diff", "FROM m"],
          extra: ["n - LEAD(n) OVER", "(ORDER BY n) AS diff"],
          tables: ["orders"],
          hints: [
            "WITH로 달별 완료 주문 수 표 m을 만들고, 바깥에서 LAG로 앞 달 수를 빼요.",
            "바깥은 SELECT month, n, n - LAG(n) OVER (ORDER BY month) AS diff FROM m이에요.",
          ],
        },
        conclude: {
          q: "한약수 님께 드릴 한 줄 결론은?",
          options: ["7월이 전달보다 가장 크게 늘었어요", "12월이 전달보다 58건 늘어 가장 크게 늘었어요", "8월이 전달보다 가장 크게 늘었어요"],
          answer: 1,
          why: "12월은 116건으로 11월 58건의 두 배, 58건이 늘었어요. 7월은 14건 늘었고, 8월은 오히려 15건 줄어 가장 크게 줄었어요.",
        },
        check(rows) {
          const d = rows.filter((r) => r[2] !== null);
          const up = d.reduce((a, r) => (r[2] > a[2] ? r : a));
          const down = d.reduce((a, r) => (r[2] < a[2] ? r : a));
          return rows.length === 12 && rows[0][2] === null && up[0] === "12" && up[2] === 58
            && down[0] === "08" && down[2] === -15 && rows.find((r) => r[0] === "07")[2] === 14;
        },
      },
    ],
  },
];
