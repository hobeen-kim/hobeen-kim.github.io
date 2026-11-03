"""4장 4절 윈도우 함수(전체 정렬 후 거르기) vs LATERAL(카테고리마다 인덱스로 3개) (light/dark PNG)."""
from _common import diagram


def step(d, x, y, w, h, fc, label, size=8.8):
    d.box(x, y, w, h, fc)
    d.text(x + w / 2, y + h / 2, label, size=size)


def draw(d):
    P = d.P
    # 왼쪽: 윈도우 함수
    d.text(24, 47.5, "윈도우 함수 ROW_NUMBER()", size=10, weight="bold", color=P["orange"])
    step(d, 9, 37, 30, 6.5, P["blue"], "products 전체 50,000행 읽기")
    d.arrow(24, 36.8, 24, 33.2, color=P["orange"])
    step(d, 9, 26.5, 30, 6.5, P["brown"], "(카테고리, 날짜) 순으로 전체 정렬")
    d.arrow(24, 26.3, 24, 22.7, color=P["orange"])
    step(d, 9, 16, 30, 6.5, P["brown"], "모든 행에 순번 1, 2, 3, ...")
    d.arrow(24, 15.8, 24, 12.2, color=P["orange"])
    step(d, 9, 5.5, 30, 6.5, P["green"], "rn <= 3만 남김 → 300행")
    d.text(24, 1.8, "비용: 전체 행 수에 비례", size=8.8, color=P["orange"], weight="bold")

    d.ax.plot([50, 50], [2, 48], color=P["edge"], lw=1.0, ls=(0, (3, 3)))

    # 오른쪽: LATERAL
    d.text(76, 47.5, "LATERAL JOIN", size=10, weight="bold", color=P["accent"])
    step(d, 54, 37, 22, 6.5, P["blue"], "categories 100행")
    d.arrow(76.3, 40.25, 80.7, 40.25, color=P["accent"])
    d.box(81, 35.5, 17, 9.5, P["purple"])
    d.text(89.5, 40.25, "카테고리마다\n반복 (100번)", size=8.6)
    d.arrow(89.5, 35.2, 89.5, 30.7, color=P["accent"])
    d.box(56, 16.5, 42, 14, P["gray"])
    d.text(77, 27.6, "인덱스 (category_id, created_at)", size=8.8, weight="bold")
    for k, lab in enumerate(["최신 1", "최신 2", "최신 3"]):
        x = 59 + k * 9
        d.box(x, 19, 8, 5, P["green"], ec=P["accent"], lw=1.2)
        d.text(x + 4, 21.5, lab, size=8)
    d.text(89.5, 21.5, "LIMIT 3에서\n멈춤", size=8.4, color=P["accent"])
    d.arrow(77, 16.2, 77, 12.2, color=P["accent"])
    step(d, 62, 5.5, 30, 6.5, P["green"], "100 × 3 = 300행")
    d.text(76, 1.8, "비용: 카테고리 수 × 3", size=8.8, color=P["accent"], weight="bold")


diagram("04-window-vs-lateral", draw, w=12, h=6, xmax=100, ymax=50)
