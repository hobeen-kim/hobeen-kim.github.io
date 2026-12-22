"""CH16 2절 이미 쓴 리프레시 토큰이 다시 왔을 때: 공격자가 먼저인 경우와 앱이 먼저인 경우 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("16-rotation", [
    ("c", "새싹농장 앱", "blue"),
    ("a", "인가 서버", "purple"),
    ("x", "공격자\n(A를 베껴 갔다)", "brown"),
], [
    phase("공격자가 먼저 쓰면"),
    msg("x", "a", "A로 갱신", "orange"),
    ret("a", "x", "새 토큰 B"),
    msg("c", "a", "A로 갱신"),
    act("a", "A는 이미 쓴 토큰이다.\nA에서 이어진 토큰을 모두 끊는다", "purple"),
    msg("x", "a", "B로 갱신", "orange"),
    ret("a", "x", "거절"),
    phase("앱이 먼저 쓰면"),
    msg("c", "a", "A로 갱신"),
    ret("a", "c", "새 토큰 B"),
    msg("x", "a", "A로 갱신", "orange"),
    act("a", "A는 이미 쓴 토큰이다.\nA에서 이어진 토큰을 모두 끊는다", "purple"),
    msg("c", "a", "B로 갱신"),
    ret("a", "c", "거절 (다시 로그인한다)"),
])
