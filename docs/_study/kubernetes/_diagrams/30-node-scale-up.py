"""30장 2절: 자리가 없는 파드가 생긴 때부터 새 노드에 앉을 때까지 (light/dark PNG)."""
from _common import act, msg, sequence

sequence("30-node-scale-up", [
    ("s", "스케줄러", "purple"),
    ("a", "Cluster\nAutoscaler", "purple"),
    ("c", "클라우드", "gray"),
    ("n", "새 노드", "chip"),
], [
    act("s", "앉힐 노드가 없어\nPending으로 둔다", "purple"),
    msg("s", "a", "Pending인 파드"),
    act("a", "노드를 더하면\n앉을지 셈한다", "purple"),
    msg("a", "c", "노드 그룹에\n한 대 더"),
    msg("c", "n", "가상 머신을 켠다"),
    msg("n", "s", "노드로 등록하고 Ready가 된다"),
    msg("s", "n", "기다리던 파드를 앉힌다"),
])
