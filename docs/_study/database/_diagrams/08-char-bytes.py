"""8장 4절: '민지네 농장' 여섯 글자가 utf8mb4에서 열여섯 바이트로 저장되는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

TEXT = "민지네 농장"
UNIT = 5.0        # 1바이트의 폭
X0 = 18.0


def draw(d):
    P, ax = d.P, d.ax
    top, low, h = 11.0, 4.6, 4.4
    d.text(15.6, top + h / 2, "글자 6", size=10.5, ha="right")
    d.text(15.6, low + h / 2, "바이트 16", size=10.5, ha="right")
    x = X0
    for ch in TEXT:
        raw = ch.encode("utf-8")
        w, blank = len(raw) * UNIT, ch == " "
        ax.add_patch(Rectangle((x, top), w, h, facecolor=P["bg" if blank else "blue"], edgecolor=P["edge"], lw=1.4, zorder=2))
        d.text(x + w / 2, top + h / 2 - 0.1, "빈칸" if blank else ch, size=9 if blank else 12, color=P["dim"] if blank else None)
        for i, b in enumerate(raw):
            ax.add_patch(Rectangle((x + i * UNIT, low), UNIT, h, facecolor=P["chip"], edgecolor=P["edge"], lw=1.0, zorder=2))
            d.text(x + (i + 0.5) * UNIT, low + h / 2 - 0.1, f"{b:02X}", size=9.5)
        # 글자 하나가 차지한 바이트를 굵은 테두리로 묶는다
        ax.add_patch(Rectangle((x, low), w, h, facecolor="none", edgecolor=P["accent"], lw=2.0, zorder=3))
        d.text(x + w / 2, low - 2.0, f"{len(raw)}바이트", size=9.5, color=P["dim"])
        x += w


diagram("08-char-bytes", draw, w=10, h=1.75, xmax=100, ymax=17.5)
