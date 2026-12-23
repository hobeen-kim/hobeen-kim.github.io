"""CH40 5절 퍼듀 모델의 단계와, 업무망과 제어망이 만나는 산업용 DMZ (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 56
X, W = 25, 50
# (단계, 있는 것, 색, 아래쪽 y)
LEVELS = [
    ("4", "ERP, 메일, 사무실 PC", "gray", 46.6),
    ("3", "생산 관리(MES), 자료 저장소", "blue", 26.6),
    ("2", "HMI, SCADA, 엔지니어링 워크스테이션", "blue", 18.2),
    ("1", "PLC, RTU", "blue", 9.8),
    ("0", "센서, 액추에이터", "green", 1.4),
]
H = 7.6


def draw(d):
    P = d.P
    for level, what, color, y in LEVELS:
        d.box(X, y, W, H, P[color])
        d.text(X + W / 2, y + H / 2, what, size=SIZE)
        d.text(X - 7, y + H / 2, f"레벨 {level}", size=SIZE)
    d.box(X, 36.6, W, H, P["bg"], ec=P["accent"], lw=2.4)
    d.text(X + W / 2, 40.4, "산업용 DMZ", size=SIZE, color=P["accent"], weight="bold")

    # 업무망과 제어망의 묶음
    bx = 80
    for lo, hi, name in ((46.6, 54.2, "업무망"), (1.4, 34.2, "제어망")):
        d.ax.plot([bx - 1.4, bx, bx, bx - 1.4], [hi, hi, lo, lo], color=P["dim"], lw=1.6)
        d.text(bx + 7, (lo + hi) / 2, name, size=SIZE, color=P["dim"])

    # 제어망에서 업무망으로는 DMZ를 거쳐 올라간다
    d.arrow(X + W * 0.3, 34.5, X + W * 0.3, 36.3)
    d.arrow(X + W * 0.3, 44.5, X + W * 0.3, 46.3)
    # 바로 내려오는 길은 막는다
    d.path([(X - 0.4, 52.6), (5, 52.6), (5, 32.6), (X - 0.4, 32.6)], color=P["orange"], ls="--")
    d.text(12.4, 40.4, "곧바로 잇는\n길은 막는다", size=SIZE - 1, color=P["orange"])


diagram("40-purdue", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
