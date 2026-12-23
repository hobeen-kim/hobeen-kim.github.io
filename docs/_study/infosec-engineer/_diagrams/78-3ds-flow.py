"""CH78 3절 3-D Secure에서 위험이 낮을 때와 높을 때 갈리는 흐름 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("78-3ds-flow", [
    ("m", "민지", "gray"),
    ("s", "새싹농장\n(상점)", "blue"),
    ("i", "카드사\n(발급사)", "purple"),
], [
    msg("m", "s", "카드로 결제"),
    msg("s", "i", "거래와 기기의 정보를 보내\n본인인지 묻는다"),
    act("i", "위험을 셈한다", "purple"),
    phase("위험이 낮으면: 마찰 없는 흐름"),
    ret("i", "s", "본인으로 인정"),
    phase("위험이 높으면: 추가 인증"),
    msg("i", "m", "일회용 비밀번호나 생체로 확인"),
    ret("m", "i", "답한다"),
    ret("i", "s", "본인으로 인정"),
], w=9.5)
