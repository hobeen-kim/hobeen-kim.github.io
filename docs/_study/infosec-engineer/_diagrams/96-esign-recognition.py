"""CH96 3절 전자서명인증사업자가 운영기준 준수사실의 인정을 받는 순서 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("96-esign-recognition", [
    ("b", "전자서명인증\n사업자", "blue"),
    ("e", "평가기관", "purple"),
    ("k", "인정기관\n(한국인터넷진흥원)", "purple"),
], [
    note("b", "k", "과학기술정보통신부장관이 고시한 운영기준"),
    msg("b", "e", "평가 신청"),
    act("e", "운영기준을 지키는지 평가"),
    msg("e", "k", "평가 결과 제출"),
    act("k", "결과와 자격을 확인해 결정"),
    ret("k", "b", "증명서(유효기간 1년)"),
])
