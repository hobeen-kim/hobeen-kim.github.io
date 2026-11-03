"""4장 2절 OFFSET(앞을 읽고 버림) vs Keyset(책갈피로 바로 감) (light/dark PNG)."""
from _common import diagram


def bar(d, y, h, x0, x_skip, x_end, skip_style):
    P = d.P
    if skip_style == "read":
        d.box(x0, y, x_skip - x0, h, P["gray"], ec=P["orange"], lw=1.3)
        n = 26
        for k in range(1, n):
            xx = x0 + (x_skip - x0) * k / n
            d.ax.plot([xx, xx], [y + 0.6, y + h - 0.6], color=P["orange"], lw=0.6, alpha=0.6, zorder=3)
    else:
        d.box(x0, y, x_skip - x0, h, P["bg"], ec=P["edge"], lw=1.0)
        d.ax.patches[-1].set_linestyle("--")
    d.box(x_skip, y, x_end - x_skip, h, P["green"], ec=P["accent"], lw=1.6)


def draw(d):
    P = d.P
    x0, xs, xe = 16, 80, 90
    # OFFSET
    d.box(1, 33, 13, 9, P["brown"])
    d.text(7.5, 37.5, "OFFSET\n100000", size=9.6, weight="bold")
    bar(d, 34, 7, x0, xs, xe, "read")
    d.ax.text((x0 + xs) / 2, 37.5, "앞의 100,000개를 읽고 버린다", fontsize=9.4, color=P["orange"],
              ha="center", va="center", zorder=6,
              bbox=dict(boxstyle="round,pad=0.35", facecolor=P["gray"], edgecolor="none"))
    d.text((xs + xe) / 2, 37.5, "10개\n반환", size=8.6, color=P["accent"])
    d.text(x0, 45.5, "1쪽부터 한 장씩 세기", size=9, color=P["dim"], ha="left")
    d.arrow(x0 + 0.3, 43.5, x0 + 0.3, 41.4, color=P["orange"], lw=1.4)
    d.text(xe + 1, 37.5, "깊을수록\n느려진다", size=8.6, color=P["orange"], ha="left")

    # Keyset
    d.box(1, 9, 13, 9, P["green"])
    d.text(7.5, 13.5, "Keyset\nid < :last_id", size=9.2, weight="bold")
    bar(d, 10, 7, x0, xs, xe, "skip")
    d.text((x0 + xs) / 2, 13.5, "읽지 않는다", size=9.4, color=P["dim"])
    d.text((xs + xe) / 2, 13.5, "10개\n반환", size=8.6, color=P["accent"])
    d.text(xs - 1, 25.5, "책갈피(마지막 id)로 인덱스에서 바로 찾아 내려간다", size=9, color=P["accent"], ha="right")
    d.arrow(xs - 0.5, 24, xs + 0.2, 17.6, color=P["accent"], lw=1.8)
    d.text(xe + 1, 13.5, "항상\n10개만", size=8.6, color=P["accent"], ha="left")
    d.text((x0 + xe) / 2, 3.2, "정렬된 인덱스 항목 (최신 → 과거)", size=8.6, color=P["dim"])
    d.arrow(x0, 6.2, xe, 6.2, color=P["edge"], lw=1.0)


diagram("04-offset-vs-keyset", draw, w=12, h=6, xmax=100, ymax=50)
