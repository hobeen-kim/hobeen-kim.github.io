"""CH65 5절 ZTNA에서 앱 하나에 이어지기까지 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("65-ztna-flow", [
    ("a", "준호의 노트북\n(에이전트)", "gray"),
    ("p", "정책 관리자\n(PA)", "purple"),
    ("e", "정책 엔진\n(PE)", "purple"),
    ("g", "게이트웨이\n(PEP)", "gray"),
    ("s", "주문 관리\n화면", "blue"),
], [
    msg("a", "p", "주문 관리 화면을\n열고 싶다"),
    msg("p", "e", "판단을 맡김"),
    act("e", "계정, 단말의 상태,\n위치, 때를 본다", "purple"),
    ret("e", "p", "허락"),
    msg("p", "g", "이 노트북의 접속을 받아라"),
    ret("p", "a", "게이트웨이의 주소,\n세션 키"),
    msg("a", "g", "암호화된 연결"),
    msg("g", "s", "이 화면으로만\n넘김"),
    phase("단말의 상태가 나빠지면"),
    msg("p", "g", "연결을 끊어라", "orange"),
], w=11)
