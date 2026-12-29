"""40장 2절: WaitForFirstConsumer에서는 파드의 노드를 먼저 고르고 그 노드에 디스크를 만든다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("40-wait-for-pod", [
    ("u", "소라", "gray"),
    ("s", "스케줄러", "purple"),
    ("p", "프로비저너\n(local-path)", "brown"),
    ("k", "saessak-worker2의\nkubelet", "gray"),
], [
    act("u", "PVC를 넣는다 (Pending)", "brown"),
    phase("PVC를 쓰는 파드를 넣은 다음"),
    act("s", "파드가 갈 노드를 고른다", "purple"),
    msg("s", "p", "고른 노드를 PVC에 적는다"),
    act("p", "그 노드에 디스크를 만든다", "brown"),
    ret("p", "s", "PV가 생기고 묶인다 (Bound)"),
    msg("s", "k", "파드를 배정한다"),
    act("k", "디스크를 마운트하고\n컨테이너를 띄운다", "blue"),
], w=10.5)
