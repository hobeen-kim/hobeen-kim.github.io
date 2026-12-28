"""19장 4절: 같은 두 명단에 집합 연산 넷을 걸었을 때 저마다 남기는 행 (light/dark PNG)."""
from _common import diagram, table

OLD = ["민지네 농장", "초록영농조합"]
NOW = ["민지네 농장", "햇살농협"]
RESULT = [("UNION ALL", OLD + NOW), ("UNION", OLD + NOW[1:]),
          ("INTERSECT", [n for n in OLD if n in NOW]), ("EXCEPT", [n for n in OLD if n not in NOW])]


def draw(d):
    P = d.P
    top, w = 19.6, 13.6
    table(d, 1, top, None, ("오래된 손님",), [(n,) for n in OLD], (w,))
    table(d, 17, top, None, ("이번 달 손님",), [(n,) for n in NOW], (w,))
    d.ax.plot([35.3, 35.3], [1.2, top + 4.0], color=P["edge"], lw=1.0, ls=(0, (3, 3)), zorder=1)
    for i, (op, names) in enumerate(RESULT):
        x = 40 + i * 15.1
        table(d, x, top, None, (op,), [(n,) for n in names], (w,))
        d.text(x + w / 2, top + 1.7, f"{len(names)}행", size=10.5, color=P["accent"])


diagram("19-four-ops", draw, w=10, h=2.4, xmax=100, ymax=24)
