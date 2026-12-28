"""52장 4절: 준호가 상품 화면을 열어 둔 사이에 주문이 재고를 뺐고, 저장할 때 버전이 달라 0행이 되는 순서 (light/dark PNG)."""
from _common import msg, phase, ret, sequence

sequence("52-stale-screen", [
    ("a", "준호의\n상품 화면", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "민지네 농장의\n주문", "gray"),
], [
    msg("a", "d", "딸기 모종을 연다"),
    ret("d", "a", "40판, 버전 1"),
    phase("준호가 이름을 고치는 5분 동안"),
    msg("b", "d", "30판을 빼고 버전을 올린다"),
    ret("d", "b", "1행을 고쳤다(10판, 버전 2)"),
    phase("저장을 누른다"),
    msg("a", "d", "버전이 아직 1이면 고쳐라"),
    ret("d", "a", "0행을 고쳤다", "orange"),
])
