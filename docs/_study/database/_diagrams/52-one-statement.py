"""52장 2절: 조건을 붙인 UPDATE 한 문장. 나중 주문은 앞의 커밋을 기다렸다가 10판을 보고 0행을 고친다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("52-one-statement", [
    ("a", "세션 A\n(민지네 농장의 주문)", "gray"),
    ("d", "데이터베이스", "purple"),
    ("b", "세션 B\n(초록영농조합의 주문)", "gray"),
], [
    msg("a", "d", "30판 이상 있으면 30판을 빼라"),
    ret("d", "a", "1행을 고쳤다"),
    msg("b", "d", "30판 이상 있으면 30판을 빼라"),
    act("d", "그 행은 A가 잠갔다: B가 기다린다", "blue"),
    msg("a", "d", "커밋한다"),
    act("d", "다시 보니 10판이다", "blue"),
    ret("d", "b", "0행을 고쳤다"),
])
