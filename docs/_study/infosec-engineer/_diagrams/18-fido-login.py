"""CH18 4절 FIDO의 등록과 로그인, 가짜 사이트에서 막히는 자리 (light/dark PNG)."""
from _common import act, msg, phase, sequence

sequence("18-fido-login", [
    ("p", "준호의 휴대폰\n(개인키를 가진 쪽)", "gray"),
    ("s", "주문 관리 화면\nsaessak.example", "blue"),
    ("x", "가짜 사이트\nsaessak-login.example", "brown"),
], [
    phase("등록할 때 한 번"),
    act("p", "saessak.example 전용\n키 쌍을 만든다", "purple"),
    msg("p", "s", "공개키"),
    phase("로그인할 때마다"),
    msg("s", "p", "난수"),
    act("p", "지문으로 열고, 난수와 주소에\n개인키로 서명한다", "purple"),
    msg("p", "s", "서명"),
    act("s", "공개키로 서명을 확인", "blue"),
    phase("가짜 사이트에 속았을 때"),
    msg("x", "p", "진짜 사이트에서 받아 온 난수", "orange"),
    act("p", "saessak-login.example에\n등록한 키가 없어 멈춘다", "purple"),
], w=9.5)
