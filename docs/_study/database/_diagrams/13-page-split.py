"""13장: 끝에 붙이는 삽입과 가운데 끼우는 삽입(페이지 분할). 한 페이지에 6칸이라고 가정."""
from _common import diagram

SW, SH = 4.0, 5.0


def page(d, x, y, keys, fc, ec=None, lw=1.3, new=None):
    P = d.P
    d.box(x - 0.6, y - 0.6, 6 * SW + 1.2, SH + 1.2, P["chip"], ec=ec, lw=lw)
    for i in range(6):
        k = keys[i] if i < len(keys) else None
        is_new = new is not None and k == new
        d.box(x + i * SW, y, SW, SH, P["orange"] if is_new else (fc if k is not None else P["bg"]),
              ec=P["edge"], lw=0.7, r=0.005)
        if k is not None:
            d.text(x + i * SW + SW / 2, y + SH / 2, str(k), size=9,
                   color=P["bg"] if is_new else P["text"], weight="bold" if is_new else "normal")


def draw(d):
    P = d.P
    # ---------- 왼쪽: 끝에 추가 ----------
    d.text(29, 52, "AUTO_INCREMENT: 항상 끝에 붙는다", size=11, weight="bold")
    d.text(4, 44.5, "넣기 전", size=9, color=P["dim"], ha="left")
    page(d, 4, 36, [1, 2, 3, 4, 5, 6], P["green"])
    page(d, 31, 36, [7, 8, 9, 10], P["green"])
    d.text(4, 26.5, "11, 12, 13을 넣은 뒤", size=9, color=P["dim"], ha="left")
    page(d, 4, 18, [1, 2, 3, 4, 5, 6], P["green"])
    page(d, 31, 18, [7, 8, 9, 10, 11, 12], P["green"])
    page(d, 4, 6, [13], P["green"], new=13, ec=P["accent"], lw=2)
    d.text(31, 9.5, "끝 페이지가 차면", size=9, color=P["accent"], weight="bold", ha="left")
    d.text(31, 6.3, "새 페이지를 이어 붙인다", size=9, color=P["accent"], weight="bold",
           ha="left")
    d.text(29, 1.5, "꽉 찬 앞 페이지는 건드리지 않는다", size=9, color=P["dim"])

    # ---------- 오른쪽: 가운데 끼우기 ----------
    d.text(90, 52, "무작위 키: 가운데에 끼어든다", size=11, weight="bold")
    d.text(66, 44.5, "넣기 전 (꽉 찬 페이지에 40을 넣어야 한다)", size=9, color=P["dim"],
           ha="left")
    page(d, 66, 36, [12, 25, 38, 51, 64, 77], P["brown"])
    d.box(94, 36, 8, SH, P["orange"], ec=P["orange"], r=0.005)
    d.text(98, 36 + SH / 2, "40", size=9.5, weight="bold", color=P["bg"])
    d.arrow(93.7, 38.5, 90.5, 38.5, color=P["orange"], lw=1.6)
    d.arrow(78, 34.2, 78, 26.5, color=P["orange"], lw=2)
    d.text(80, 30.5, "페이지 분할", size=10, color=P["orange"], weight="bold", ha="left")
    d.text(66, 26.5 - 2.2, "", size=1)
    page(d, 66, 17, [12, 25, 38, 40], P["brown"], new=40, ec=P["orange"], lw=2)
    page(d, 93, 17, [51, 64, 77], P["brown"], ec=P["orange"], lw=2)
    d.text(91.5, 10.5, "새 페이지를 하나 더 받아 행을 반씩 나눈다", size=9, color=P["orange"],
           weight="bold")
    d.text(91.5, 6.5, "두 페이지 모두 빈칸이 생기고, 부모 노드에도 항목이 하나 는다", size=9,
           color=P["dim"])


diagram("13-page-split", draw, w=12, h=5.5, xmax=120, ymax=55)
