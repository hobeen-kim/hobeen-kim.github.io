"""CH31 1절 rm 한 번이 셸과 프로그램과 커널을 지나가는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(18.5, 3, 40, 24, P["chip"])
    d.text(38.5, 24.2, "사용자 모드", size=10.5, color=P["dim"])
    d.box(67.5, 3, 15.5, 24, P["chip"])
    d.text(75.25, 24.2, "커널 모드", size=10.5, color=P["dim"])

    for x, w, label, color, ec in (
        (1, 11, "소라", "gray", None),
        (20.5, 14.5, "셸\n(bash)", "blue", "accent"),
        (43, 13.5, "rm\n프로그램", "blue", None),
        (69.2, 12.1, "커널", "blue", "accent"),
        (88.5, 10.5, "파일\n시스템", "green", None),
    ):
        d.box(x, 8, w, 11, P[color], ec=P[ec] if ec else None, lw=2.2 if ec else 1.4)
        d.text(x + w / 2, 13.5, label, size=12)

    for x1, x2, mid, label in (
        (12.3, 20.2, 15.2, "명령"),
        (35.3, 42.7, 39, "찾아서\n실행"),
        (56.8, 68.9, 63, "시스템 호출"),
        (81.6, 88.2, 85.8, "고침"),
    ):
        d.arrow(x1, 13.5, x2, 13.5)
        d.text(mid, 17.4 if "\n" in label else 16, label, size=10, color=P["dim"])


diagram("31-shell-kernel", draw, w=11.5, h=3.4, ymax=30)
