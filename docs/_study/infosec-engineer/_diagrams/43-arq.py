"""CH43 5절 2번 프레임이 망가졌을 때 Go-Back-N과 선택적 재전송이 다시 보내는 것 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 44
X0, STEP, BW, BH = 18, 9.9, 8.6, 5.2
GAP = 1.8  # 처음 보낸 묶음과 다시 보낸 묶음 사이를 더 띄우는 폭
LANES = [
    # (이름, 처음 보낸 것, 다시 보낸 것, 받는 쪽이 한 일)
    ("Go-Back-N", [0, 1, 2, 3, 4], [2, 3, 4], ["받음", "받음", "망가짐", "버림", "버림", "받음", "받음", "받음"], 23.6),
    ("선택적 재전송", [0, 1, 2, 3, 4], [2], ["받음", "받음", "망가짐", "보관", "보관", "받음"], 2.4),
]


def draw(d):
    P, ax = d.P, d.ax
    d.text(X0 + STEP * 2.5 - 0.6, YMAX - 2.0, "이어 보낸 프레임", size=10.5, color=P["dim"])
    d.text(X0 + STEP * 6.5 - 0.6 + GAP, YMAX - 2.0, "다시 보낸 프레임", size=10.5, color=P["dim"])
    split = X0 + STEP * 5 + (GAP - (STEP - BW)) / 2
    ax.plot([split, split], [1.0, YMAX - 4.0], color=P["edge"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    for name, first, again, got, y in LANES:
        d.text(1, y + 13.6, name, size=12, weight="bold", ha="left")
        d.text(1, y + 8.9, "보내는 쪽", size=10.5, ha="left", color=P["dim"])
        d.text(1, y + 2.6, "받는 쪽", size=10.5, ha="left", color=P["dim"])
        for i, n in enumerate(first + again):
            resent, bad = i >= len(first), got[i] == "망가짐"
            x = X0 + i * STEP + (GAP if resent else 0)
            d.box(x, y + 6.3, BW, BH, P["brown" if bad else "blue"],
                  ec=P["accent"] if resent else (P["orange"] if bad else None), lw=2.4 if resent or bad else 1.3)
            d.text(x + BW / 2, y + 6.3 + BH / 2, str(n), size=12)
            d.text(x + BW / 2, y + 2.6, got[i], size=10.5, color=P["orange"] if got[i] in ("망가짐", "버림") else P["text"])


diagram("43-arq", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
