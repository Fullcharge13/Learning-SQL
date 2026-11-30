// 도깨비 장터 표·열의 한글 뜻 (설계 §5-1). 화면에는 영어 이름과 함께 보인다.
export const SCHEMA = {
  shops: {
    ko: "가게",
    cols: { shop_id: "가게 번호", name: "이름", owner: "주인", category: "종류", opened_on: "연 날" },
  },
  items: {
    ko: "물건",
    cols: { item_id: "물건 번호", shop_id: "가게 번호", name: "이름", price: "값(엽전)", stock: "재고" },
  },
  customers: {
    ko: "손님",
    cols: {
      customer_id: "손님 번호", name: "이름", kind: "종류", age: "나이", village: "사는 마을", first_visit: "첫 방문일",
    },
  },
  orders: {
    ko: "주문",
    cols: { order_id: "주문 번호", customer_id: "손님 번호", ordered_on: "주문 날짜", status: "상태" },
  },
  order_items: {
    ko: "주문 내역",
    cols: { order_id: "주문 번호", item_id: "물건 번호", qty: "수량" },
  },
};

// v0.5.1 「장부 설계도」: 장부마다 기본 키(pk, 줄 하나를 가리키는 번호 — 겹치지도 비지도 않음)와
// 외래 키(fk, { 열: 가리키는 표 } — 그 표의 기본 키를 가리킴). 「쓸 표 보기」 열 목록에 열쇠·「→ 표」 표시로 보인다.
// order_items는 기본 키 열이 따로 없고 order_id와 item_id 둘이 함께(together) 줄 하나를 가리킨다.
// data/market.sql의 `INTEGER PRIMARY KEY`, 실제 값과 맞는지는 tests/unit/schema_keys.test.js가 실행기로 본다.
// 가게 장부(src/stall/ledger.js LEDGER_SCHEMA)는 표 이름이 같아도 이 지도를 쓰지 않는다.
export const KEYS = {
  shops: { pk: "shop_id", fk: {} },
  items: { pk: "item_id", fk: { shop_id: "shops" } },
  customers: { pk: "customer_id", fk: {} },
  orders: { pk: "order_id", fk: { customer_id: "customers" } },
  order_items: { pk: null, together: ["order_id", "item_id"], fk: { order_id: "orders", item_id: "items" } },
};
