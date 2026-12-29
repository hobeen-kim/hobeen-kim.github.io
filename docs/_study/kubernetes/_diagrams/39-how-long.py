"""39장 5절: 어디에 적었느냐에 따라 파일이 남는 길이가 다르다 (light/dark PNG)."""
from _common import diagram

X0 = 27
E1, E2, E3 = 45, 63, 81
ROWS = [
    ("컨테이너 안의 파일", E1, "orange"),
    ("emptyDir", E2, "orange"),
    ("hostPath", E3, "orange"),
    ("노드 밖의 디스크", 98, "accent"),
]


def draw(d):
    P = d.P
    for x, label in ((E1, "컨테이너가\n다시 뜬다"), (E2, "새 파드가\n같은 노드에 뜬다"), (E3, "새 파드가\n다른 노드에 뜬다")):
        d.ax.plot([x, x], [2, 32], color=P["edge"], lw=1.2, ls=(0, (4, 4)), zorder=1)
        d.text(x, 36, label, size=10)
    d.text(X0 + 1, 36, "파일을\n적는다", size=10, ha="left")
    for i, (name, end, color) in enumerate(ROWS):
        y = 25.5 - i * 7.6
        d.text(X0 - 2, y + 2.3, name, size=10.5, ha="right")
        d.box(X0, y, end - X0 - 0.5, 4.6, P["brown"], ec=P[color], lw=1.8)
        if end < 98:
            d.text(end + 1.5, y + 2.3, "사라진다" if end != E3 else "보이지 않는다", size=9.5, color=P["orange"], ha="left")
        else:
            d.text((X0 + end) / 2, y + 2.3, "계속 보인다", size=9.5)


diagram("39-how-long", draw, w=10.5, h=4.2, ymax=40)
