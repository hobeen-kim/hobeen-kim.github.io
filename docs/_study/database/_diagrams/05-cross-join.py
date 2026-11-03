"""5장 7절 CROSS JOIN: 직원 5행 × 부서 3행 = 15행, 그중 ON 조건에 맞는 칸이 INNER JOIN 결과다 (light/dark PNG)."""
from _common import diagram

EMP = [("김철수", 10), ("이영희", 20), ("박민준", 30), ("최지아", None), ("정다은", 10)]
DEPT = [(10, "개발팀"), (20, "기획팀"), (40, "운영팀")]


def draw(d):
    P = d.P
    cw, ch = 15.5, 3.4
    gx = 22.0            # 격자 왼쪽
    ys = [24.5, 20.0, 15.5, 11.0, 6.5]
    hy = 29.5           # 부서 머리칸 y

    d.text(gx + 1.5 * (cw + 1.0), hy + 3.6, "departments (3행)", size=10,
           weight="bold", color=P["dim"])
    d.text(10.5, hy + 3.6, "employees (5행)", size=10, weight="bold",
           color=P["dim"])
    for j, (did, dname) in enumerate(DEPT):
        x = gx + j * (cw + 1.0)
        d.box(x, hy - ch / 2, cw, ch, P["gray"], ec=P["edge"], lw=1.2)
        d.text(x + cw / 2, hy, f"{did} {dname}", size=10, weight="bold")
    for i, (name, did) in enumerate(EMP):
        y = ys[i]
        d.box(3, y - ch / 2, 15, ch, P["gray"], ec=P["edge"], lw=1.2)
        d.text(10.5, y, f"{name} {did if did is not None else 'NULL'}", size=10,
               weight="bold")
        for j, (ddid, dname) in enumerate(DEPT):
            x = gx + j * (cw + 1.0)
            hit = did is not None and did == ddid
            if hit:
                d.box(x, y - ch / 2, cw, ch, P["blue"], ec=P["accent"], lw=2.0)
                d.text(x + cw / 2, y, f"{name} · {dname}", size=9.5,
                       weight="bold")
            else:
                d.box(x, y - ch / 2, cw, ch, P["chip"], ec=P["edge"], lw=0.9)
                d.text(x + cw / 2, y, f"{name} · {dname}", size=9.5,
                       color=P["dim"])

    # 오른쪽: 행 수와 범례
    rx = 75.5
    d.box(rx, 18.0, 21.5, 7.5, P["brown"], ec=P["orange"], lw=1.4)
    d.text(rx + 10.75, 21.75, "5 × 3 = 15행", size=12, weight="bold",
           color=P["text"])
    d.box(rx, 9.6, 2.6, 2.4, P["blue"], ec=P["accent"], lw=2.0)
    d.text(rx + 3.6, 10.8, "ON 조건에 맞는 짝\n= INNER JOIN 결과 3행", size=9.5,
           ha="left", color=P["text"])


diagram("05-cross-join", draw, w=12.5, h=4.25, xmax=100, ymax=34)
