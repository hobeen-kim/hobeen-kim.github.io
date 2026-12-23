"""CH57 4절 공격 넷이 숫자 넷에 남기는 모양. 세로축은 평소를 1로 놓은 보기 값이고 열여섯 칸이 같은 눈금이다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 59
LEFT, COL_W, COL_GAP = 21.0, 17.4, 2.6
TOP, ROW_H, ROW_GAP = 49.6, 9.6, 2.6
PEAK = 9.0                       # 모든 칸이 함께 쓰는 눈금의 끝(평소의 9배)
METRICS = ["bps", "pps", "동시 연결 수", "1초 요청 수"]
# (공격, 때, [평소를 1로 놓았을 때 공격 중의 값])
# 평소 110Mbps, 3만 pps에서 셈한다. 월: 3,000바이트 답(패킷 셋)으로 990Mbps, 화: 60바이트 SYN이 1초에 15만 개,
# 수: 요청이 1초에 333개(요청 하나에 패킷 14개쯤), 금: 연결 50개이던 것이 한도인 400개. 자리가 다 차서 손님에게 나갈 답이 끊기니 나머지는 평소보다 준다
ROWS = [
    ("반사와 증폭", "월요일", [9.0, 4.6, 1.0, 1.0]),
    ("SYN 플러딩", "56장의 화요일", [1.7, 6.0, 1.0, 1.0]),
    ("GET 플러딩", "수요일", [1.1, 1.1, 7.0, 8.5]),
    ("느린 요청", "금요일", [0.1, 0.1, 8.0, 0.1]),
]
HOT = 4.0                        # 이 값을 넘게 뛴 칸만 색을 준다


def draw(d):
    P, ax = d.P, d.ax

    for j, name in enumerate(METRICS):
        d.text(LEFT + j * (COL_W + COL_GAP) + COL_W / 2, YMAX - 3.0, name, size=SIZE + 0.5, color=P["accent"])

    for i, (name, when, values) in enumerate(ROWS):
        base = TOP - i * (ROW_H + ROW_GAP) - ROW_H + 4.0
        d.text(1, base + ROW_H / 2 + 1.6, name, size=SIZE + 0.5, ha="left")
        d.text(1, base + ROW_H / 2 - 1.8, when, size=SIZE - 1, color=P["dim"], ha="left")
        for j, v in enumerate(values):
            x = LEFT + j * (COL_W + COL_GAP)

            def at(value):
                return base + (ROW_H - 0.8) * value / PEAK

            hot = v >= HOT
            ink = P["orange"] if hot else P["dim"]
            start, rise = x + COL_W * 0.34, x + COL_W * 0.42
            ax.plot([x, x + COL_W], [base, base], color=P["edge"], lw=1.0, zorder=2)
            xs = [x, start, rise, x + COL_W]
            ys = [at(1), at(1), at(v), at(v)]
            if hot:
                ax.fill_between(xs, [base] * 4, ys, color=P["orange"], alpha=0.14, lw=0, zorder=2)
            ax.plot(xs, ys, color=ink, lw=2.2, solid_capstyle="round", solid_joinstyle="round", zorder=4)
            label = f"{v:g}배" if v > 1 else "줄어듦" if v < 1 else "늘지 않음"
            d.text(x + COL_W * 0.72, at(v) - 2.6 if hot else at(v) + 2.0, label, size=SIZE - 0.5,
                   color=P["text"] if hot else P["dim"])

    d.text(LEFT, 1.6, "세로는 평소를 1로 놓은 보기 값이고, 선이 꺾이는 곳에서 공격이 시작된다", size=SIZE - 1,
           color=P["dim"], ha="left")


diagram("57-four-graphs", draw, w=10.6, h=5.6, ymax=YMAX)
