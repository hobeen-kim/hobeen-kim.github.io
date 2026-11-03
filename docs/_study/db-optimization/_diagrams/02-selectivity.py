"""2장: 조건에 맞는 행의 비율에 따른 인덱스 경로와 풀 스캔의 비용 (개념도, 숫자 없음)."""
from _common import diagram

X0, X1, Y0, Y1 = 12.0, 94.0, 12.0, 46.0


def px(f):            # 비율(0~1) → 가로 위치
    return X0 + f * (X1 - X0)


def draw(d):
    P = d.P
    # 축
    d.ax.plot([X0, X1 + 1.5], [Y0, Y0], color=P["edge"], lw=1.3)
    d.ax.plot([X0, X0], [Y0, Y1 + 1.5], color=P["edge"], lw=1.3)
    d.text((X0 + X1) / 2, 1.8, "조건에 맞는 행의 비율 (선택도)", size=10, color=P["dim"])
    d.text(X0, Y0 - 2.6, "0%", size=9, color=P["dim"])
    d.text(X1, Y0 - 2.6, "100%", size=9, color=P["dim"])
    d.text(2.0, 30.0, "비용\n(실행 시간)", size=10, color=P["dim"], ha="left")

    # 풀 스캔: 거의 평평
    full_y0, full_y1 = 27.0, 29.5
    d.ax.plot([px(0), px(1)], [full_y0, full_y1], color=P["orange"], lw=2.4)
    d.text(px(1) - 0.5, full_y1 + 2.0, "풀 테이블 스캔 (순차 읽기)", size=9.8, color=P["orange"], ha="right")

    # 인덱스 경로: 가파르게 증가
    idx_y0, idx_slope = 13.0, 90.0
    xs = [0.0, 0.36]
    d.ax.plot([px(f) for f in xs], [idx_y0 + f * idx_slope for f in xs], color=P["accent"], lw=2.4)
    d.text(px(0.36) + 1.0, idx_y0 + 0.36 * idx_slope - 1.0, "인덱스로 찾기\n(행마다 랜덤 읽기)",
           size=9.8, color=P["accent"], ha="left")

    # 갈림길
    fx = (full_y0 - idx_y0) / (idx_slope - (full_y1 - full_y0))
    cy = idx_y0 + fx * idx_slope
    d.ax.plot([px(fx), px(fx)], [Y0, cy], color=P["dim"], lw=1.0, ls="--")
    d.ax.plot([px(fx)], [cy], marker="o", markersize=8, color=P["text"], zorder=6)
    d.text(px(fx) + 2.0, cy - 4.2, "갈림길\n(데이터마다 다르다)", size=9.2, color=P["text"], ha="left")

    # 구간 이름
    d.text((px(0) + px(fx)) / 2, Y0 + 2.2, "인덱스가 유리", size=9.5, color=P["accent"])
    d.text((px(fx) + px(1)) / 2, Y0 + 2.2, "풀 스캔이 유리", size=9.5, color=P["orange"])

    # 예시 위치
    for f, label in ((0.01, "DELETED 1%"), (0.90, "COMPLETED 90%")):
        d.ax.plot([px(f), px(f)], [Y0 - 0.8, Y0 + 0.8], color=P["text"], lw=1.6)
        d.text(px(f), Y0 - 5.6, label, size=8.8, color=P["dim"])


diagram("02-selectivity", draw, w=11, h=5.6, xmax=100, ymax=50)
