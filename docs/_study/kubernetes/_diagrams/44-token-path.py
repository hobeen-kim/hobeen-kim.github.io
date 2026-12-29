"""44장 2절: kubelet이 토큰을 받아 파일로 놓고 한 시간쯤마다 바꾸며, 파드를 지우면 옛 토큰이 막힌다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("44-token-path", [
    ("p", "파드", "blue"),
    ("k", "노드의\nkubelet", "chip"),
    ("a", "API 서버", "purple"),
    ("x", "토큰을\n베낀 곳", "gray"),
], [
    msg("k", "a", "이 파드 몫의\n토큰을 달라"),
    ret("a", "k", "서명한 토큰"),
    msg("k", "p", "파일로 놓기"),
    msg("p", "a", "잡 목록을 달라 (토큰을 함께 보냄)"),
    act("a", "서명, 만료,\n파드가 있는지 확인", "purple"),
    ret("a", "p", "잡 목록"),
    phase("한 시간쯤 뒤"),
    msg("k", "a", "새 토큰 받기"),
    msg("k", "p", "파일 바꾸기"),
    phase("파드를 지운 뒤"),
    msg("x", "a", "베껴 둔 토큰", "orange"),
    ret("a", "x", "401", "orange"),
], w=10)
