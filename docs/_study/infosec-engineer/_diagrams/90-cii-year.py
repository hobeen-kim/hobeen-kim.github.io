"""CH90 4절 주요정보통신기반시설의 지정과, 해마다 보호대책이 보호계획이 되는 흐름 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("90-cii-year", [
    ("m", "관리기관\n(시설을 운영한다)", "blue"),
    ("c", "중앙행정기관\n(그 분야를 맡은 부처)", "purple"),
    ("b", "정보통신기반\n보호위원회", "gray"),
], [
    phase("지정할 때"),
    msg("c", "b", "지정해도 되는지 심의를 받는다"),
    msg("c", "m", "지정하고 고시한다"),
    act("m", "6개월 안에 첫 취약점 분석·평가", "blue"),
    phase("그 뒤로 해마다"),
    act("m", "취약점 분석·평가", "blue"),
    msg("m", "c", "보호대책 (8월 31일까지)"),
    act("c", "분야의 대책을 모아 보호계획으로", "purple"),
    msg("c", "b", "보호계획 (10월 31일까지)"),
    ret("b", "c", "심의 결과"),
    act("c", "보호계획 확정 (12월 31일까지)", "purple"),
], w=9.5)
