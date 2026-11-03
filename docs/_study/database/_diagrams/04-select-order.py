"""4장: SELECT 문의 작성 순서와 논리적 실행 순서."""
from _common import diagram

WRITTEN = ["SELECT", "FROM", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "LIMIT"]
EXEC = [
    ("① FROM", "테이블 결정"),
    ("② WHERE", "행 거르기"),
    ("③ GROUP BY", "같은 값끼리 묶기"),
    ("④ HAVING", "묶음 거르기"),
    ("⑤ SELECT", "컬럼 계산, 별칭 생성"),
    ("⑥ ORDER BY", "정렬"),
    ("⑦ LIMIT", "개수 자르기"),
]


def draw(d):
    P = d.P
    d.ax.set_ylim(5, 42)  # 아래쪽 빈 공간을 잘라낸다
    w, step, x0 = 10.2, 12.0, 16.0
    centers = [x0 + w / 2 + i * step for i in range(7)]

    d.text(8, 36, "작성 순서", size=10.5, color=P["dim"])
    d.text(8, 16, "실행 순서", size=10.5, weight="bold")

    for i, kw in enumerate(WRITTEN):
        cx = centers[i]
        d.box(cx - w / 2, 33, w, 6, P["chip"], lw=1.0)
        d.text(cx, 36, kw, size=9.6, color=P["dim"])

    for i, (kw, desc) in enumerate(EXEC):
        cx = centers[i]
        color = P["purple"] if kw.endswith("SELECT") else P["blue"]
        d.box(cx - w / 2, 13, w, 6, color)
        d.text(cx, 16, kw, size=9.6)
        d.text(cx, 9.2, desc, size=8.2, color=P["dim"])
        if i < 6:
            d.arrow(cx + w / 2 + 0.2, 16, centers[i + 1] - w / 2 - 0.2, 16, lw=1.5)

    # 작성 위치에서 실행 위치로 옮겨 가는 선
    exec_pos = {"FROM": 0, "WHERE": 1, "GROUP BY": 2, "HAVING": 3, "SELECT": 4,
                "ORDER BY": 5, "LIMIT": 6}
    for i, kw in enumerate(WRITTEN):
        j = exec_pos[kw]
        color = P["orange"] if kw == "SELECT" else P["edge"]
        d.arrow(centers[i], 32.6, centers[j], 19.4, color=color, style="-|>",
                lw=1.6 if kw == "SELECT" else 1.0, ls="-" if kw == "SELECT" else "--")


diagram("04-select-order", draw, w=12, h=4.44, xmax=100, ymax=42)
