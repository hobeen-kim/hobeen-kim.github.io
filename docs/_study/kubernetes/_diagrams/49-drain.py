"""49장 4절: kubectl drain이 노드를 막고, 파드마다 축출을 부탁하고, 거절되면 5초 뒤에 다시 부탁한다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("49-drain", [
    ("k", "kubectl drain", "gray"),
    ("a", "API 서버", "purple"),
    ("p", "비우는 노드의\nfarm-api 둘", "blue"),
    ("n", "다른 노드", "blue"),
], [
    msg("k", "a", "이 노드에 새 파드를 받지 않는다"),
    msg("k", "a", "둘 다 비켜 달라(축출)"),
    msg("a", "p", "하나를 끝낸다"),
    ret("a", "k", "다른 하나는 거절(429)", "orange"),
    act("n", "새 파드가 떠서 준비된다", "blue"),
    phase("5초 뒤"),
    msg("k", "a", "남은 하나도 비켜 달라"),
    msg("a", "p", "남은 하나를 끝낸다"),
    act("k", "모두 나간 것을 보고 끝난다"),
])
