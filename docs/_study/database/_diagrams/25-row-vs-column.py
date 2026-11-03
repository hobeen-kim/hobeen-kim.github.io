"""25장: 같은 표를 행 지향과 컬럼 지향으로 저장했을 때 집계 쿼리가 읽는 부분."""
from matplotlib.patches import Patch, Rectangle, FancyBboxPatch

from _common import diagram

ROWS = [("3", "2024-01-10", "서울", "60"), ("4", "2024-02-05", "서울", "40"),
        ("5", "2024-03-12", "부산", "80"), ("6", "2024-03-25", "대구", "50")]
COLS = ["sale_id", "sale_date", "region", "amount"]
NEED = {"region", "amount"}


def cell(d, x, y, w, h, s, read):
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=P["chip"], edgecolor=P["edge"], lw=1.0, zorder=2))
    if read:
        d.ax.add_patch(Rectangle((x, y), w, h, facecolor=P["accent"], edgecolor=P["edge"],
                                 lw=1.0, alpha=0.40, zorder=3))
    d.text(x + w / 2, y + h / 2, s, size=9)


def group(d, x, y, w, h, label):
    P = d.P
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.0",
                                  linewidth=1.3, edgecolor=P["edge"], facecolor="none",
                                  linestyle=(0, (4, 3)), zorder=1))
    d.text(x + 1.2, y + h - 1.8, label, size=9, color=P["dim"], ha="left")


def draw(d):
    P = d.P
    d.ax.text(50, 41.2, "SELECT region, SUM(amount) FROM sales_fact GROUP BY region",
              fontsize=10, family="monospace", color=P["text"], ha="center", va="center")

    widths = {"sale_id": 7, "sale_date": 11, "region": 7.5, "amount": 7.5}

    # 행 지향: 한 행의 모든 컬럼이 붙어 있고, 페이지 단위로 읽는다
    d.text(22.5, 36.4, "행 지향 저장소 (MySQL InnoDB, PostgreSQL)", size=10.5, weight="bold")
    group(d, 2.5, 6.5, 40, 27, "페이지")
    x = 5
    for c in COLS:
        d.text(x + widths[c] / 2, 28.6, c, size=8.5, color=P["dim"])
        x += widths[c] + 0.6
    for r, row in enumerate(ROWS):
        y = 22.6 - r * 4.6
        x = 5
        d.text(4.2, y + 1.9, f"행{r + 1}", size=8.5, color=P["dim"], ha="right")
        for c, v in zip(COLS, row):
            cell(d, x, y, widths[c], 3.8, v, True)
            x += widths[c] + 0.6
    d.text(22.5, 3.0, "필요 없는 컬럼까지 페이지째 읽는다", size=9.5, color=P["dim"])

    # 컬럼 지향: 컬럼마다 따로 모아 저장한다
    d.text(75, 36.4, "컬럼 지향 저장소 (BigQuery, ClickHouse 등)", size=10.5, weight="bold")
    x = 54
    for ci, c in enumerate(COLS):
        w = widths[c] + 0.5
        group(d, x - 0.8, 6.5, w + 1.6, 27, "")
        d.text(x + w / 2, 30.6, c, size=8.5, color=P["dim"])
        for r, row in enumerate(ROWS):
            y = 23.5 - r * 4.6
            cell(d, x, y, w, 3.8, row[ci], c in NEED)
        x += w + 2.2
    d.text(75, 3.0, "region과 amount 묶음만 읽는다", size=9.5, color=P["dim"])

    d.legend([Patch(facecolor=P["accent"], alpha=0.40, edgecolor=P["edge"], label="디스크에서 읽는 부분")],
             loc="upper left", anchor=(0.005, 0.995), fontsize=9)


diagram("25-row-vs-column", draw, w=13, h=5.6, ymax=43.08)
