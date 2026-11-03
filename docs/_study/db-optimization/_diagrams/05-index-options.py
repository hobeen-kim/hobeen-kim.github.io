"""CH5 3절 is_deleted 인덱스 문제와 DBMS별 해결: 단독 인덱스, MySQL 복합 인덱스, PostgreSQL 부분 인덱스 (light/dark PNG)."""
from _common import diagram, FancyBboxPatch

H = 3.0


def entries(d, x, y_top, w, items, hit):
    """items: 인덱스 항목 글자 목록. hit: 강조할 항목 글자. 반환: 강조 항목 중심 y."""
    P = d.P
    y_hit = None
    for i, s in enumerate(items):
        y = y_top - (i + 1) * (H + 0.5)
        if s == "...":
            d.text(x + w / 2, y + H / 2, "...", size=9, color=P["dim"])
            continue
        if s == hit:
            d.box(x, y, w, H, P["chip"], ec=P["accent"], lw=1.8)
            d.text(x + w / 2, y + H / 2, s, size=8.8, color=P["accent"], weight="bold")
            y_hit = y + H / 2
        else:
            d.box(x, y, w, H, P["chip"], lw=1.0)
            d.text(x + w / 2, y + H / 2, s, size=8.6)
    return y_hit


def query(d, x, y, w, s):
    P = d.P
    d.box(x, y, w, 4.2, P["blue"], lw=1.2)
    d.text(x + w / 2, y + 2.1, s, size=8.6)


def draw(d):
    P = d.P
    # A: 단독 인덱스
    x0 = 1
    d.text(x0, 48.3, "is_deleted 단독 인덱스", size=10.2, weight="bold", ha="left")
    query(d, x0, 40.5, 30, "WHERE is_deleted = false")
    d.box(x0, 27, 7, 6, P["purple"], lw=1.2)
    d.text(x0 + 3.5, 30, "false", size=9)
    d.box(x0 + 9, 27, 21, 6, P["chip"], ec=P["orange"], lw=1.6)
    d.text(x0 + 19.5, 30, "194,000행 (97%)", size=9, color=P["orange"], weight="bold")
    d.box(x0, 18.5, 7, 6, P["purple"], lw=1.2)
    d.text(x0 + 3.5, 21.5, "true", size=9)
    d.box(x0 + 9, 18.5, 3.5, 6, P["chip"], lw=1.0)
    d.text(x0 + 13.5, 21.5, "6,000행 (3%)", size=8.6, ha="left", color=P["dim"])
    d.arrow(x0 + 15, 40.3, x0 + 15, 33.3, color=P["orange"])
    d.text(x0 + 15, 12, "거의 전부 읽는다\n풀 테이블 스캔이 낫다", size=9.4, color=P["orange"])

    d.ax.plot([33, 33], [2, 49], color=P["edge"], lw=0.8, zorder=1)

    # B: MySQL 복합 인덱스
    x1 = 35
    d.text(x1, 48.3, "MySQL: 복합 인덱스 (is_deleted, user_id)", size=10.2, weight="bold", ha="left")
    query(d, x1, 40.5, 31, "is_deleted = false AND user_id = 100")
    items = ["false | 1", "...", "false | 100", "...", "false | 2000",
             "true | 1", "...", "true | 2000"]
    yh = entries(d, x1 + 3, 39.5, 14, items, "false | 100")
    d.arrow(x1 + 24, 40.3, x1 + 17.4, yh + 0.2, color=P["accent"], rad=-0.25)
    d.text(x1 + 19, yh - 3.3, "97행", size=9.4, color=P["accent"], weight="bold", ha="left")
    d.text(x1 + 15.5, 3.6, "전체 행 인덱싱, is_deleted 선두 컬럼", size=9, color=P["dim"])

    d.ax.plot([67.5, 67.5], [2, 49], color=P["edge"], lw=0.8, zorder=1)

    # C: PostgreSQL 부분 인덱스
    x2 = 69
    d.text(x2, 48.3, "PostgreSQL: 부분 인덱스 (WHERE is_deleted = false)", size=10.2, weight="bold", ha="left")
    query(d, x2, 40.5, 30, "is_deleted = false AND user_id = 100")
    items2 = ["1", "...", "100", "...", "2000"]
    yh2 = entries(d, x2 + 3, 39.5, 10, items2, "100")
    d.arrow(x2 + 22, 40.3, x2 + 13.4, yh2 + 0.2, color=P["accent"], rad=-0.25)
    d.text(x2 + 15, yh2 - 3.3, "97행", size=9.4, color=P["accent"], weight="bold", ha="left")
    d.ax.add_patch(FancyBboxPatch(
        (x2 + 3, 9.5), 26, 5.2, boxstyle="round,pad=0.02,rounding_size=0.6",
        linewidth=1.2, edgecolor=P["edge"], facecolor=P["bg"], linestyle="--"))
    d.text(x2 + 16, 12.1, "삭제된 6,000행은 인덱스에 없다", size=8.8, color=P["dim"])
    d.text(x2 + 15, 3.6, "삭제 안 된 행만 인덱싱 (삭제된 만큼 작아진다)", size=9, color=P["dim"])


diagram("05-index-options", draw, w=13.5, h=6.5, xmax=100, ymax=50)
