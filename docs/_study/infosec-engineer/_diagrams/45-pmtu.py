"""CH45 4절 ICMP를 막은 방화벽 때문에 경로 MTU 탐색이 실패하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("45-pmtu", [
    ("w", "web", "blue"),
    ("f", "새싹농장\n방화벽", "chip"),
    ("r", "길 가운데의\n라우터", "chip"),
    ("c", "손님", "gray"),
], [
    msg("w", "r", "사진 패킷 1,500바이트, DF"),
    act("r", "다음 구간의 MTU는 1,400\n쪼갤 수 없어 버림", "chip"),
    ret("r", "f", "유형 3, 코드 4\nMTU 1,400"),
    act("f", "ICMP라서 버림", "gray"),
    msg("w", "r", "같은 크기로 다시 보냄"),
    act("r", "또 버림", "chip"),
    note("r", "c", "손님에게는 사진이 오지 않는다"),
])
