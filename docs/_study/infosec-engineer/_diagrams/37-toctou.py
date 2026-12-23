"""CH37 5절 확인한 때와 쓰는 때 사이에 파일이 링크로 바뀌는 순서 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("37-toctou", [
    ("f", "farmlog\n(SetUID root)", "blue"),
    ("t", "/tmp/today.txt", "green"),
    ("x", "공격자", "brown"),
], [
    msg("f", "t", "실행한 사람이 써도 되나\naccess()"),
    ret("t", "f", "된다"),
    note("f", "x", "확인과 사용 사이의 틈"),
    msg("x", "t", "지우고 같은 이름의\n링크를 만든다", "orange"),
    act("t", "root의 파일을\n가리키는 링크", "brown"),
    msg("f", "t", "이름으로 다시 연다\nfopen()"),
    act("t", "링크를 따라가\nroot의 파일에 쓴다", "brown"),
], w=9.5)
