"""CH11 3절 MAC이 잡는 것과 놓치는 것: 바꿔 보내기와 그대로 다시 보내기 (light/dark PNG)."""
from _common import act, msg, phase, sequence

sequence("11-replay", [
    ("m", "민지\n(키가 있다)", "gray"),
    ("x", "공격자\n(키가 없다)", "brown"),
    ("j", "준호\n(키가 있다)", "gray"),
], [
    msg("m", "j", "ship 100, MAC d2cd5c61"),
    act("x", "지나가는 것을\n베껴 둔다", "brown"),
    phase("글을 바꿔 보내면"),
    msg("x", "j", "ship 1000, MAC d2cd5c61", "orange"),
    act("j", "다시 계산하니 다르다\n버린다", "green"),
    phase("이튿날 그대로 다시 보내면"),
    msg("x", "j", "ship 100, MAC d2cd5c61", "orange"),
    act("j", "다시 계산하니 같다\n또 100판을 보낸다", "brown"),
], w=10)
