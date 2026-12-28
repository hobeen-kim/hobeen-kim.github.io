"""12장 2절: 회원마다 두 조건의 답과, 참인 쪽의 명단에만 들어가는 모습. 지역이 NULL이면 어느 쪽도 참이 아니다 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

ROWS = [("언덕농원", "강원"), ("민지네 농장", "전북"), ("초록영농조합", "충남"),
        ("햇살농협", "경남"), ("들꽃마을", "전북"), ("바람골농장", None)]
COLS = [("name", 1, 16), ("region", 17, 9), ("= '전북'", 26, 12), ("<> '전북'", 38, 12)]
DASH = (0, (3, 3))


def draw(d):
    P, top = d.P, 26.0
    y = top - ROW_H
    d.text(1, top + 1.4, "member", size=10.5, ha="left")
    d.text(26, top + 1.4, "조건의 답", size=10.5, ha="left")
    for name, x, w in COLS:
        cell(d, x, y, w, name, P["gray"], size=9.5)

    # 참인 행이 모이는 두 명단
    ltop = top + 0.6
    lists = {"other": (72, ltop, "WHERE region <> '전북'"), "jeonbuk": (72, ltop - 3 * ROW_H - 3.6, "WHERE region = '전북'")}
    seen = {k: 0 for k in lists}
    for x, y0, title in lists.values():
        d.text(x, y0 + 1.4, title, size=10.5, ha="left")

    for name, region in ROWS:
        y -= ROW_H
        mid = y + ROW_H / 2
        cell(d, 1, y, 16, name, P["blue"])
        if region is None:
            cell(d, 17, y, 9, "NULL", P["bg"], ls=DASH)
            for _, x, w in COLS[2:]:
                cell(d, x, y, w, "모름", P["bg"], color=P["orange"], ls=DASH)
            d.arrow(50.6, mid, 71, mid, color=P["orange"], ls="--", lw=1.6)
            d.text(72, mid - 0.1, "참인 곳이 없다", size=10, color=P["orange"], ha="left")
            continue
        cell(d, 17, y, 9, region, P["blue"])
        same = region == "전북"
        for (_, x, w), ok in zip(COLS[2:], (same, not same)):
            cell(d, x, y, w, "참" if ok else "거짓", P["blue" if ok else "bg"], color=None if ok else P["dim"])
        key = "jeonbuk" if same else "other"
        lx, y0, _ = lists[key]
        ly = y0 - ROW_H * (seen[key] + 1)
        seen[key] += 1
        cell(d, lx, ly, 27, name, P["blue"])
        d.arrow(50.6, mid, lx - 0.4, ly + ROW_H / 2, lw=1.6)


diagram("12-where-unknown", draw, w=10, h=2.95, xmax=100, ymax=29.5)
