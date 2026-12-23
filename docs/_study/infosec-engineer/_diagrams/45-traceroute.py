"""CH45 3절 TTL을 1부터 늘려 길을 알아내는 traceroute (light/dark PNG)."""
from _common import sequence, msg, ret

sequence("45-traceroute", [
    ("p", "web\n192.168.10.10", "blue"),
    ("f", "방화벽\n192.168.10.1", "chip"),
    ("r", "라우터\n203.0.113.1", "chip"),
    ("s", "가까운 서버\n198.51.100.80", "blue"),
], [
    msg("p", "f", "TTL 1"),
    ret("f", "p", "시간 초과 (유형 11)"),
    msg("p", "r", "TTL 2"),
    ret("r", "p", "시간 초과 (유형 11)"),
    msg("p", "s", "TTL 3"),
    ret("s", "p", "포트에 닿지 못함 (유형 3, 코드 3)"),
])
