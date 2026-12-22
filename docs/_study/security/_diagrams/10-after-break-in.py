"""앱의 자리에 앉은 공격자의 코드가 하려는 일과, 일마다 미리 치워 둔 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 9.2, 21, 12.6, P["brown"], ec=P["orange"], lw=1.9)
    d.text(12, 15.5, "앱의 자리에서 도는\n공격자의 코드", size=10.8)
    rows = (
        ("프로그램을 내려놓는다", "읽기 전용 파일 시스템", "디스크"),
        ("비밀값을 긁어 간다", "환경 변수에 비밀값을 두지 않는다", "열쇠"),
        ("바깥과 주고받는다", "정한 주소로만 나간다", "공격자의 서버"),
        ("테이블을 지운다", "읽고 쓰기만 되는 계정", "데이터베이스"),
    )
    for i, (want, cut, target) in enumerate(rows):
        y = 25.0 - i * 7.6
        h = 5.4
        cy = y + h / 2
        d.text(37.5, cy + 1.5, want, size=10.2)
        d.ax.plot([25.2, 25.2], [cy, 15.5], color=P["orange"], lw=1.8, zorder=2)
        d.arrow(25.2, cy, 49.4, cy, color=P["orange"])
        d.box(50, y, 28.5, h, P["bg"], ec=P["accent"], lw=1.8)
        d.text(64.2, cy, cut, size=10.2)
        d.ax.plot([79.2, 83.2], [cy, cy], color=P["edge"], lw=1.4, ls=(0, (2, 2)))
        d.box(83.8, y, 14.7, h, P["chip"])
        d.text(91.1, cy, target, size=10.2)
    d.ax.plot([22.8, 25.2], [15.5, 15.5], color=P["orange"], lw=1.8, zorder=2)


diagram("10-after-break-in", draw, w=11, h=3.4, ymax=32)
