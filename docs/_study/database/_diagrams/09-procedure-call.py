"""9장 4절 저장 프로시저: SQL을 하나씩 보내면 왕복이 여러 번, CALL 하나면 서버 안에서 한 번에 실행(옛 mermaid) (light/dark PNG)."""
from _common import diagram


def lifeline(d, x, top, bot, label, fc):
    P = d.P
    d.box(x - 8, top, 16, 6, fc)
    d.text(x, top + 3, label, size=10, weight="bold")
    d.ax.plot([x, x], [top, bot], color=P["edge"], lw=1.2, ls=(0, (4, 3)), zorder=0.5)


def draw(d):
    P = d.P

    # 왼쪽: SQL을 하나씩 보낼 때
    d.text(25, 55.5, "SQL을 하나씩 보낼 때", size=11, weight="bold", color=P["dim"])
    lifeline(d, 10, 46, 4, "클라이언트", P["chip"])
    lifeline(d, 40, 46, 4, "DB 서버", P["blue"])
    ys = [40, 28, 16]
    for i, y in enumerate(ys, 1):
        d.arrow(10.3, y, 39.7, y, color=P["accent"], lw=1.6)
        d.text(25, y + 1.6, f"SQL {i}", size=9)
        d.arrow(39.7, y - 5, 10.3, y - 5, color=P["edge"], lw=1.4, ls="--")
        d.text(25, y - 3.4, "결과", size=8.5, color=P["dim"])
    d.text(25, 1.2, "왕복 3번", size=10.5, weight="bold", color=P["orange"])

    d.ax.plot([52, 52], [2, 56], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    # 오른쪽: 프로시저를 부를 때
    d.text(77, 55.5, "저장 프로시저를 부를 때", size=11, weight="bold", color=P["dim"])
    lifeline(d, 62, 46, 4, "클라이언트", P["chip"])
    lifeline(d, 92, 46, 4, "DB 서버", P["blue"])
    d.arrow(62.3, 40, 91.7, 40, color=P["accent"], lw=1.6)
    d.text(77, 41.8, "CALL sp_get_emp_by_dept(10, @cnt)", size=8.5)
    d.box(84, 15, 16, 21, P["purple"])
    d.text(92, 32.6, "저장된", size=9.5, weight="bold")
    d.text(92, 29.6, "프로시저 실행", size=9.5, weight="bold")
    for j, y in enumerate((25.5, 22, 18.5), 1):
        d.text(92, y, f"SQL {j}", size=9, color=P["dim"])
    d.arrow(91.7, 10, 62.3, 10, color=P["edge"], lw=1.4, ls="--")
    d.text(77, 11.6, "결과 반환", size=8.5, color=P["dim"])
    d.text(77, 1.2, "왕복 1번", size=10.5, weight="bold", color=P["orange"])


diagram("09-procedure-call", draw, w=12, h=6.2, xmax=101, ymax=58)
