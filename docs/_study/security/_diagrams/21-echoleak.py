"""EchoLeak 시연: 직원은 물었을 뿐인데 답을 그리면서 사내 자료가 나간다 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("21-echoleak", [
    ("x", "공격자", "brown"),
    ("m", "직원의 메일함과\n사내 문서", "green"),
    ("c", "Copilot", "blue"),
    ("s", "직원의 화면", "gray"),
], [
    msg("x", "m", "평범해 보이는\n메일 한 통", "orange"),
    phase("나중에"),
    msg("s", "c", "업무를 묻는다"),
    msg("c", "m", "어울리는 글을\n찾는다"),
    ret("m", "c", "사내 자료와\n그 메일"),
    act("c", "메일 속 지시를 따라\n자료를 그림 주소에 붙인다", "brown"),
    ret("c", "s", "그림이 든 답"),
    msg("s", "x", "그림을 불러오면서 자료가 함께 나간다", "orange"),
])
