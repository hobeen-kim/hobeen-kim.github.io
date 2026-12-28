"""23장 4절: 번호를 붙이는 쿼리를 한 겹 감싸면 바깥의 WHERE가 번호를 보고 거른다 (light/dark PNG)."""
from _common import diagram

INNER = [("FROM staff", "8행"), ("WHERE\ndept_id IS NOT NULL", "7행"), ("윈도우 함수\nrn을 붙인다", "7행")]
OUTER = [("FROM ranked", "7행"), ("WHERE\nrn <= 2", "6행"), ("ORDER BY\ndept_id, rn", "6행")]
X, W, H, GAP = 17, 21, 6.6, 9.5


def line(d, y, title, steps, hot):
    P = d.P
    d.text(1, y + H / 2, title, size=10.5, ha="left")
    for k, (label, count) in enumerate(steps):
        x = X + k * (W + GAP)
        on = k == hot
        d.box(x, y, W, H, P["blue"] if on else P["gray"], ec=P["accent"] if on else None,
              lw=2.2 if on else 1.4, r=0.02)
        d.text(x + W / 2, y + H / 2, label, size=10)
        if k < 2:
            d.arrow(x + W + 0.4, y + H / 2, x + W + GAP - 0.4, y + H / 2)
            d.text(x + W + GAP / 2, y + H / 2 + 1.9, count, size=9.5, color=P["dim"])


def draw(d):
    P = d.P
    y1, y2 = 15.2, 2.4
    line(d, y1, "안쪽 쿼리\n(ranked)", INNER, 2)
    line(d, y2, "바깥 쿼리", OUTER, 1)
    # 안쪽의 결과가 바깥의 FROM으로 내려간다
    xr, xl, ym = X + 2 * (W + GAP) + W / 2, X + W / 2, (y1 + y2 + H) / 2
    d.path([(xr, y1 - 0.3), (xr, ym), (xl, ym), (xl, y2 + H + 0.3)])
    d.text((xr + xl) / 2, ym + 1.5, "번호가 붙은 7행", size=9.5, color=P["dim"])


diagram("23-filter-after", draw, w=10, h=2.4, xmax=100, ymax=24)
