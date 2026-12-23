"""CH92 5절 서로 다른 회사의 가명정보를 합치는 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("92-combine-flow", [
    ("a", "두 회사\n(결합신청자)", "green"),
    ("k", "결합키관리기관", "purple"),
    ("j", "결합전문기관", "blue"),
], [
    ret("k", "a", "똑같은 솔트"),
    act("a", "결합키를 만든다"),
    msg("a", "k", "결합키, 일련번호"),
    msg("a", "j", "가명처리한 내용, 일련번호"),
    msg("k", "j", "줄과 줄을 잇는 정보"),
    act("j", "두 자료를 합친다"),
    act("j", "다시 처리한 결과를 심사"),
    ret("j", "a", "승인한 결과만 가져간다"),
])
