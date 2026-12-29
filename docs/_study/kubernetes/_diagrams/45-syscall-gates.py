"""45장 4절: 앱의 부탁은 seccomp, 권한과 파일의 주인, AppArmor를 지나 커널에 닿는다 (light/dark PNG)."""
from _common import diagram

GATES = [
    ("seccomp", "받아 주는 부탁인가"),
    ("사용자 번호와\n권한 조각", "이 사용자가 해도 되나"),
    ("AppArmor", "이 컨테이너가 이 파일을\n건드려도 되나"),
]


def draw(d):
    P = d.P
    d.box(1.5, 10, 12, 10, P["blue"])
    d.text(7.5, 15, "컨테이너의\n앱", size=10.5)
    d.box(24, 2, 74.5, 25, P["chip"])
    d.text(26, 24.2, "노드의 커널", size=10.5, ha="left")
    xs = [26.5, 45.5, 64.5]
    for x, (name, ask) in zip(xs, GATES):
        d.box(x, 6, 16, 14.5, P["gray"])
        d.text(x + 8, 16.2, name, size=10.5)
        d.text(x + 8, 9.8, ask, size=8.8, color=P["dim"])
    d.box(83.5, 10, 12.5, 7, P["brown"])
    d.text(89.75, 13.5, "실제로 한다", size=10)
    d.arrow(13.9, 13.5, 26.1, 13.5)
    d.text(18.8, 16.2, "시스템 콜", size=9.5, color=P["accent"])
    d.arrow(42.9, 13.5, 45.1, 13.5)
    d.arrow(61.9, 13.5, 64.1, 13.5)
    d.arrow(80.9, 13.5, 83.1, 13.5)


diagram("45-syscall-gates", draw, w=11.5, h=3.4, ymax=29)
