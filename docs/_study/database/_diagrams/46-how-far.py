"""46장 6절: 커밋할 때 로그가 어디까지 가면 답을 하는가. 설정 0, 2, 1의 자리와, 서버나 전원이 꺼질 때 사라지는 범위 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y, h = 16.2, 10.0
    cols = [(1, "InnoDB의 로그 버퍼", "서버의 메모리", "chip", "0"),
            (37.5, "운영체제의 메모리", "서버가 건네준 것", "chip", "2"),
            (74, "로그 파일", "디스크", "brown", "1")]
    for x, name, sub, fc, value in cols:
        d.box(x, y, 25, h, P[fc])
        d.text(x + 12.5, y + 6.4, name, size=11)
        d.text(x + 12.5, y + 3.0, sub, size=9.5, color=P["dim"])
        d.text(x + 12.5, y + h + 5.2, f"값이 {value}이면", size=10.5, color=P["accent"])
        d.arrow(x + 12.5, y + h + 3.6, x + 12.5, y + h + 0.5, lw=1.8)
    d.arrow(26.4, y + h / 2, 37.1, y + h / 2, color=P["edge"], lw=1.8)
    d.text(31.7, y + h / 2 + 2.0, "쓰기", size=9.5)
    d.arrow(62.9, y + h / 2, 73.6, y + h / 2, color=P["edge"], lw=1.8)
    d.text(68.2, y + h / 2 + 2.0, "fsync", size=9.5)
    d.text(50, y + h + 9.0, "커밋했다고 답하는 때: 로그가 여기까지 왔을 때", size=10.5)

    for x2, yy, s in ((26, 10.4, "서버만 죽으면 여기까지 사라진다"), (62.5, 4.6, "전원이 나가면 여기까지 사라진다")):
        d.ax.plot([1, x2], [yy, yy], color=P["orange"], lw=2.0, zorder=3)
        for x in (1, x2):
            d.ax.plot([x, x], [yy, yy + 1.8], color=P["orange"], lw=2.0, zorder=3)
        d.text(1, yy - 2.0, s, size=10, color=P["orange"], ha="left")


diagram("46-how-far", draw, w=10, h=3.7, xmax=100, ymax=37)
