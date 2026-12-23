"""CH81 3절 파일 복사와 이미징이 가져가는 것 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

SIZE = 10.5
YMAX = 38.0
X0 = 15.0
H = 7.0
CELLS = [("파일 목록", 12.0, "chip", False),
         ("MEMO.TXT", 17.0, "green", False),
         ("슬랙\n공간", 9.0, "gray", False),
         ("지운 ORDERS.CSV의\n내용", 24.0, "bg", True),
         ("빈 자리", 20.0, "bg", False)]


def cells(d, y, only=None):
    x = X0
    P = d.P
    for i, (name, w, fc, dashed) in enumerate(CELLS):
        if only is None or i in only:
            d.ax.add_patch(FancyBboxPatch((x, y), w - 0.5, H, boxstyle="round,pad=0.02,rounding_size=0.5", linewidth=1.5,
                                          edgecolor=P["orange"] if dashed else P["edge"], facecolor=P[fc], linestyle="--" if dashed else "-"))
            d.text(x + (w - 0.5) / 2, y + H / 2, name, size=SIZE)
        x += w
    return x


def draw(d):
    P = d.P
    y_copy, y_disk, y_img = 28.6, 15.4, 2.2
    for y, name in ((y_copy, "파일 복사"), (y_disk, "원본 디스크"), (y_img, "이미징")):
        d.text(X0 - 1.6, y + H / 2, name, size=SIZE + 0.5, weight="bold", ha="right")
    cells(d, y_copy, only={1})
    cells(d, y_disk)
    cells(d, y_img)
    x = X0
    for i, (_, w, _, _) in enumerate(CELLS):
        cx = x + (w - 0.5) / 2
        if i == 1:
            d.arrow(cx, y_disk + H + 0.2, cx, y_copy - 0.2)
        d.arrow(cx, y_disk - 0.2, cx, y_img + H + 0.2)
        x += w
    d.text(X0 + 55.5, y_copy + H / 2, "가져오지 않는다", size=SIZE, color=P["dim"])


diagram("81-image-vs-copy", draw, w=11, h=YMAX * 0.115, ymax=YMAX)
