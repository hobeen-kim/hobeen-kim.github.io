"""두 세션(트랜잭션)의 시간 흐름 그림 도우미 (18·19장 그림용).

세션 A는 왼쪽 열, 세션 B는 오른쪽 열에 두고 시간은 위에서 아래로 흐른다.

    from _d09_timeline import timeline

    steps = [
        # (줄 번호, 열 "A"|"B", 글자, 종류)
        (0, "B", "UPDATE balance = 0\n(커밋 전)", "write"),
        (1, "A", "SELECT balance\n→ 0", "bad"),
    ]
    links = [(0, "B", 1, "A", "커밋 전 값이 보인다")]
    timeline("19-dirty-read", steps, links)

종류(kind)
- "plain": 보통 문장
- "write": 데이터를 바꾸는 문장
- "bad": 이상 현상이 드러난 결과(주황 테두리)
- "good": 기대한 결과(청록 테두리)
- "end": COMMIT/ROLLBACK 같은 끝맺음
- "note": 테두리 없는 설명 글자
"""
from _common import diagram

LANE_X = {"A": 9.0, "B": 55.0}
LANE_W = 40.0


def timeline(name, steps, links=(), lanes=("세션 A", "세션 B"), row_h=7.4,
             w=11.0, top_pad=9.6, box_h=None, size=11.5, rows=None):
    n = rows if rows is not None else max(s[0] for s in steps) + 1
    ymax = top_pad + n * row_h + 3.0
    bh = box_h or row_h * 0.78
    h = max(3.6, ymax * 0.112)

    def yc_of(r):
        return ymax - top_pad - r * row_h - row_h / 2.0

    def draw(d):
        P = d.P
        # 열 머리와 세로 안내선
        for key, title, fc in (("A", lanes[0], P["blue"]), ("B", lanes[1], P["green"])):
            x = LANE_X[key]
            d.box(x, ymax - 7.4, LANE_W, 5.4, fc, lw=1.6)
            d.text(x + LANE_W / 2, ymax - 4.7, title, size=size + 1.5, weight="bold")
            d.ax.plot([x + LANE_W / 2] * 2, [ymax - 7.6, 1.5], color=P["edge"],
                      lw=1.0, ls=(0, (2, 3)), zorder=1)
        # 시간 축
        d.arrow(4.0, ymax - 8.2, 4.0, 2.0, color=P["dim"], lw=1.5)
        d.text(4.0, ymax - 6.6, "시간", size=size - 1.5, color=P["dim"])
        # 단계 상자
        for r, lane, text, kind in steps:
            yc = yc_of(r)
            x = LANE_X[lane]
            fill = P["blue"] if lane == "A" else P["green"]
            ec, lw, color, weight = P["edge"], 1.3, P["text"], "normal"
            if kind == "bad":
                ec, lw, color, weight = P["orange"], 2.6, P["text"], "bold"
            elif kind == "good":
                ec, lw, color, weight = P["accent"], 2.6, P["text"], "bold"
            elif kind == "end":
                fill = P["gray"]
            elif kind == "plain":
                fill = P["chip"]
            if kind == "note":
                d.text(x + LANE_W / 2, yc, text, size=size - 1.0, color=P["dim"])
                continue
            d.box(x + 1.0, yc - bh / 2, LANE_W - 2.0, bh, fill, ec=ec, lw=lw)
            d.text(x + LANE_W / 2, yc, text, size=size, color=color, weight=weight)
            # 줄 번호
            d.text(6.6, yc, str(r + 1), size=size - 2.0, color=P["dim"])
        # 세션 사이 화살표
        for r1, l1, r2, l2, label in links:
            y1, y2 = yc_of(r1), yc_of(r2)
            if l1 == "B" and l2 == "A":
                x1, x2 = LANE_X["B"] + 1.0, LANE_X["A"] + LANE_W - 1.0
            elif l1 == "A" and l2 == "B":
                x1, x2 = LANE_X["A"] + LANE_W - 1.0, LANE_X["B"] + 1.0
            else:
                x1 = x2 = LANE_X[l1] + LANE_W / 2
            d.arrow(x1, y1, x2, y2, color=P["orange"], lw=1.7, ls=(0, (4, 2.5)))
            if label:
                # 화살표가 출발하는 줄의 빈 칸(도착 열)에 둔다
                if l2 == "A":
                    d.text(LANE_X["A"] + LANE_W - 2.0, y1, label, size=size - 1.0,
                           color=P["orange"], weight="bold", ha="right")
                else:
                    d.text(LANE_X["B"] + 2.0, y1, label, size=size - 1.0,
                           color=P["orange"], weight="bold", ha="left")

    diagram(name, draw, w=w, h=h, xmax=100, ymax=ymax)
