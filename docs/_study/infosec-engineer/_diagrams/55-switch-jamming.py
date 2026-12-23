"""CH55 1절 스위치 재밍: 표에 있는 목적지로만 갈 때와 표가 찬 뒤 모두에게 갈 때 (light/dark PNG)."""
from _common import diagram

SIZE = 11
BW, BH = 12.0, 6.6                   # 단말 상자
SW = 11.0                            # 스위치 상자의 폭
PANELS = [
    ("평소", [("...:11", "11번 포트"), ("...:01", "24번 포트"), ("", "")], False),
    ("표가 가득 찬 뒤", [("거짓 주소", "15번 포트"), ("거짓 주소", "15번 포트"), ("거짓 주소", "15번 포트")], True),
]


def draw(d):
    P = d.P
    for i, (title, rows, jammed) in enumerate(PANELS):
        x0 = 0.8 + i * 50.4
        cx, mid = x0 + 24.0, 18.6
        d.box(x0, 0.8, 48.0, 45.0, P["chip"])
        d.text(cx, 43.0, title, size=SIZE + 1, weight="bold")
        # 스위치의 MAC 주소 테이블. 포트 번호는 49장(11, 24번)과 75장(15번)의 설정과 같다
        d.text(cx, 40.4, "MAC 주소 테이블", size=SIZE - 1, color=P["dim"])
        for r, (mac, port) in enumerate(rows):
            y = 34.6 - r * 4.3
            for x, w, label in ((cx - 13, 13, mac), (cx, 13, port)):
                d.box(x, y, w, 4.0, P["bg"], ec=P["orange"] if jammed else None, lw=1.2, r=0.01)
                d.text(x + w / 2, y + 2.0, label, size=SIZE - 0.5, color=P["orange"] if jammed else None)
        d.box(cx - SW / 2, mid - BH / 2, SW, BH, P["blue"])
        d.text(cx, mid, "스위치", size=SIZE + 0.5)
        left, right = x0 + 1.4, x0 + 48.0 - 1.4 - BW
        d.box(left, mid - BH / 2, BW, BH, P["gray"])
        d.text(left + BW / 2, mid, "소라의 PC\n(11번)", size=SIZE - 0.5)
        d.box(right, mid - BH / 2, BW, BH, P["bg"], ec=P["accent"], lw=2.0)
        d.text(right + BW / 2, mid, "방화벽\n(24번)", size=SIZE - 0.5)
        d.box(cx - 8, 2.2, 16, BH, P["brown"])
        d.text(cx, 2.2 + BH / 2, "공격자의 PC\n(15번)", size=SIZE - 0.5)
        d.arrow(left + BW + 0.1, mid, cx - SW / 2 - 0.1, mid)
        d.arrow(cx + SW / 2 + 0.1, mid, right - 0.1, mid)
        if jammed:
            d.arrow(cx, mid - BH / 2 - 0.2, cx, 9.0, color=P["orange"])
            d.text(cx + 1.4, 12.2, "여기에도 간다", size=SIZE - 0.5, color=P["orange"], ha="left")
        else:
            d.ax.plot([cx, cx], [9.2, mid - BH / 2 - 0.4], color=P["edge"], lw=1.4, ls=(0, (3, 3)), zorder=1)
            d.text(cx + 1.4, 12.2, "가지 않는다", size=SIZE - 0.5, color=P["dim"], ha="left")


diagram("55-switch-jamming", draw, w=11.0, h=5.0, ymax=46.6)
