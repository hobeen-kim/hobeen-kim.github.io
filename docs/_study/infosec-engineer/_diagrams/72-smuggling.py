"""CH72 6절 앞뒤 서버가 요청의 끝을 다르게 보는 요청 스머글링 (light/dark PNG)."""
from _common import diagram

H = 7


def draw(d):
    P = d.P

    def cell(x, y, w, label, fc, ec=None):
        d.box(x, y, w, H, P[fc], ec=P[ec] if ec else None, lw=2.2 if ec else 1.2, r=0.01)
        d.text(x + w / 2, y + H / 2, label, size=11.5)

    def brace(x1, x2, y, label, color):
        d.ax.plot([x1, x1, x2, x2], [y + 1.2, y, y, y + 1.2], color=P[color], lw=1.8, zorder=4)
        d.text((x1 + x2) / 2, y - 2.2, label, size=11.5, color=P[color])

    d.text(1, 29.5, "앞의 서버\nContent-Length", size=11.5, ha="left")
    cell(22, 26, 30, "머리글", "blue")
    cell(52.6, 26, 12, "0", "blue")
    cell(65.2, 26, 14, "GREENS", "blue")
    brace(22, 79.2, 23.4, "본문 11바이트까지 요청 하나", "accent")

    d.text(1, 9.5, "뒤의 서버\nTransfer-Encoding", size=11.5, ha="left")
    cell(22, 6, 30, "머리글", "blue")
    cell(52.6, 6, 12, "0", "blue")
    cell(65.2, 6, 14, "GREENS", "brown", ec="orange")
    cell(79.8, 6, 19, "다음 손님의 요청", "gray")
    brace(22, 64.6, 3.8, "0에서 끝난 요청", "accent")
    brace(65.2, 98.8, 3.8, "한 요청으로 이어 붙는다", "orange")


diagram("72-smuggling", draw, w=11.5, h=4.2, ymax=35)
