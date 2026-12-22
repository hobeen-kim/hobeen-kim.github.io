"""CH24 4절 한 노드가 죽어도 로그인이 이어지는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("24-node-failure", [
    ("w", "새싹농장 웹", "blue"),
    ("n1", "node1", "purple"),
    ("n2", "node2", "purple"),
    ("d", "DB", "chip"),
], [
    msg("w", "n1", "민지 로그인"),
    msg("n1", "d", "세션을 적는다"),
    ret("n1", "w", "토큰"),
    phase("node1을 강제로 죽인다"),
    msg("w", "n2", "토큰 갱신"),
    act("n2", "node1이 빠진 것을 알아채고\n클러스터를 다시 짠다", "purple"),
    msg("n2", "d", "같은 세션을 잇는다"),
    ret("n2", "w", "새 토큰"),
], w=10)
