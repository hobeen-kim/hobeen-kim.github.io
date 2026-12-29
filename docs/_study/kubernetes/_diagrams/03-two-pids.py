"""3장 1절: 서버의 목록에서 111700번인 프로세스가 컨테이너 안의 목록에서는 1번이다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 서버에서 본 목록
    d.box(2, 2, 45, 36, P["chip"])
    d.text(24.5, 34.6, "서버에서 본 목록", size=11)
    rows = ((26.5, "1", "systemd", False), (20, "…", "", False), (12.5, "111700", "sleep 3600", True), (5.5, "…", "", False))
    for y, num, name, hot in rows:
        if not name:
            d.text(24.5, y + 2, num, size=12, color=P["dim"])
            continue
        d.box(5, y, 39, 5, P["blue"] if hot else P["bg"], ec=P["accent"] if hot else None, lw=2.2 if hot else 1.2)
        d.text(8, y + 2.5, num, size=10.5, ha="left")
        d.text(21, y + 2.5, name, size=10.5, ha="left")

    # 오른쪽: 컨테이너 안에서 본 목록
    d.box(63, 2, 35, 25, P["blue"])
    d.text(80.5, 23, "box 안에서 본 목록", size=11)
    for y, num, name, hot in ((12.5, "1", "sleep 3600", True), (5.5, "6", "ps", False)):
        d.box(66, y, 29, 5, P["bg"], ec=P["accent"] if hot else None, lw=2.2 if hot else 1.2)
        d.text(69, y + 2.5, num, size=10.5, ha="left")
        d.text(77, y + 2.5, name, size=10.5, ha="left")

    d.arrow(44.4, 15, 65.6, 15, style="<|-|>")
    d.text(55, 17.6, "같은 프로세스", size=10, color=P["accent"])


diagram("03-two-pids", draw, w=11, h=4.4, ymax=40)
