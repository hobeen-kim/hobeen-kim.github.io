"""49장 3절: 비료 값을 올리는 UPDATE가 잠그는 행. kind에 인덱스가 없을 때와 있을 때 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

PRODUCT = [("1", "토마토 모종", "모종"), ("2", "고추 모종", "모종"), ("3", "상추 모종", "모종"), ("4", "딸기 모종", "모종"),
           ("5", "퇴비 20kg", "비료"), ("6", "요소 비료 20kg", "비료"), ("7", "모종삽", "도구"), ("8", "물뿌리개", "도구"),
           ("9", "오이 모종", "모종"), ("10", "가지 모종", "모종")]
INDEX = [("도구", "7"), ("도구", "8"), ("모종", "1"), ("모종", "2"), ("모종", "3"), ("모종", "4"),
         ("모종", "9"), ("모종", "10"), ("비료", "5"), ("비료", "6")]
WIDTHS = (4.5, 16, 7)


def locked(d, x, w, y, chip=True):
    """지나가며 읽고 잠근 행. 테두리를 청록으로 두르고 오른쪽에 '락'을 단다."""
    P = d.P
    d.ax.add_patch(Rectangle((x, y - ROW_H / 2), w, ROW_H, facecolor="none", edgecolor=P["accent"], lw=2.2, zorder=6))
    if chip:
        d.ax.text(x + w + 2.6, y, "락", fontsize=8.5, color=P["bg"], ha="center", va="center", zorder=8,
                  fontweight="bold", bbox=dict(boxstyle="round,pad=0.25", fc=P["accent"], ec="none"))


def draw(d):
    top, w = 39.6, sum(WIDTHS)
    d.text(1, 45.4, "kind에 인덱스가 없을 때", size=11, ha="left")
    for y in table(d, 1, top, "product", ("id", "name", "kind"), PRODUCT, WIDTHS):
        locked(d, 1, w, y)

    d.text(43, 45.4, "idx_kind가 있을 때", size=11, ha="left")
    iy = table(d, 43, top, "idx_kind", ("kind", "id"), INDEX, (7, 4.5), fill="green")
    py = table(d, 66, top, "product", ("id", "name", "kind"), PRODUCT, WIDTHS, dim=(0, 1, 2, 3, 6, 7, 8, 9))
    for i, (_, no) in enumerate(INDEX):
        if no in ("5", "6"):
            locked(d, 43, 11.5, iy[i], chip=False)
            locked(d, 66, w, py[int(no) - 1])
            d.arrow(54.7, iy[i], 65.8, py[int(no) - 1], lw=1.7)


diagram("49-scan-lock", draw, w=10, h=4.7, xmax=100, ymax=47)
