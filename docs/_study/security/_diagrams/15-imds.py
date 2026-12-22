"""주소만 정할 수 있는 심부름이 옛 메타데이터와 IMDSv2에서 어떻게 끝나나 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("15-imds", [
    ("x", "공격자", "brown"),
    ("c", "새싹농장 API", "blue"),
    ("m", "메타데이터 서비스", "purple"),
], [
    phase("옛 방식 (IMDSv1)"),
    msg("x", "c", "메타데이터의 주소를 적는다", "orange"),
    msg("c", "m", "GET으로 그 주소를 연다", "orange"),
    ret("m", "c", "역할의 임시 키"),
    phase("새 방식 (IMDSv2)"),
    msg("x", "c", "메타데이터의 주소를 적는다", "orange"),
    msg("c", "m", "GET으로 그 주소를 연다", "orange"),
    act("m", "PUT으로 받은 번호표가 없다", "purple"),
    ret("m", "c", "거절"),
])
