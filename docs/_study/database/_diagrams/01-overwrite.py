"""1장 1절: 두 사람이 같은 주문서를 내려받아 고친 뒤 차례로 올려, 먼저 올린 세 건이 덮이는 흐름 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("01-overwrite", [
    ("s", "소라", "gray"),
    ("f", "공유 폴더의\n주문서.xlsx", "blue"),
    ("d", "배송 담당", "gray"),
], [
    ret("f", "s", "9:00 내려받는다 (41줄)"),
    ret("f", "d", "9:10 내려받는다 (41줄)"),
    act("s", "새 주문 세 건을 더한다"),
    act("d", "보낸 주문에 표시한다"),
    msg("s", "f", "9:40 올린다 (44줄)"),
    msg("d", "f", "10:00 올린다 (41줄)", "orange"),
    note("f", "f", "남은 파일은 41줄"),
])
