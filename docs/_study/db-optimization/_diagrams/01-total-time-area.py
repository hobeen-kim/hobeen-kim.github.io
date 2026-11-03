"""1장: 호출 수(가로) × 평균 시간(세로) = 총 시간(면적). pt-query-digest 출력 예시의 세 쿼리."""
from _common import diagram

X0, Y0 = 10.0, 9.0
CALL_MAX, SEC_MAX = 7000.0, 0.30
KX = (96.0 - X0) / CALL_MAX
KY = (46.0 - Y0) / SEC_MAX


def draw(d):
    P = d.P
    queries = [
        # 이름, 호출 수, 평균(초), 총 시간(초), 순위, 색
        ("SELECT orders", 1523, 0.0842, 128.3, 1, P["blue"]),
        ("SELECT products", 342, 0.2547, 87.1, 2, P["purple"]),
        ("UPDATE user_sessions", 4821, 0.0094, 45.2, 3, P["green"]),
    ]
    gap = 2.0
    x = X0 + 0.6
    boxes = []
    for name, calls, avg, total, rank, fc in queries:
        w = calls * KX
        h = avg * KY
        d.box(x, Y0, w, h, fc, lw=1.4, r=0.005)
        boxes.append((x, w, h))
        x += w + gap

    # 라벨: 1위는 사각형 안, 2위와 3위는 바깥에 둔다
    x1, w1, h1 = boxes[0]
    d.text(x1 + w1 / 2, Y0 + h1 / 2 + 2.0, "SELECT orders", size=10.5, weight="bold")
    d.text(x1 + w1 / 2, Y0 + h1 / 2 - 1.2, "1,523회 × 0.0842초", size=9.5)
    d.text(x1 + w1 / 2, Y0 + h1 + 2.2, "= 128.3초 (1위)", size=10.5, weight="bold", color=P["accent"])

    x2, w2, h2 = boxes[1]
    lx = x2 + w2 + 3.0
    d.text(lx, Y0 + h2 - 1.5, "SELECT products", size=10.5, weight="bold", ha="left")
    d.text(lx, Y0 + h2 - 4.3, "342회 × 0.2547초", size=9.5, ha="left")
    d.text(lx, Y0 + h2 - 7.1, "= 87.1초 (2위)", size=10.5, weight="bold", ha="left", color=P["accent"])
    d.text(lx, Y0 + h2 - 9.9, "평균은 가장 길지만 호출이 적다", size=9, ha="left", color=P["dim"])

    x3, w3, h3 = boxes[2]
    d.text(x3 + w3 / 2, Y0 + h3 + 6.6, "UPDATE user_sessions", size=10.5, weight="bold")
    d.text(x3 + w3 / 2, Y0 + h3 + 3.4, "4,821회 × 0.0094초 = 45.2초 (3위)", size=9.5)
    d.text(x3 + w3 / 2, Y0 + h3 + 0.9, "호출은 가장 많지만 한 번이 짧다", size=9, color=P["dim"])

    # 축
    d.ax.plot([X0, 97.0], [Y0, Y0], color=P["edge"], lw=1.2)
    d.ax.plot([X0, X0], [Y0, 47.0], color=P["edge"], lw=1.2)
    # 사각형을 나란히 놓았으므로 가로축 눈금 대신 길이 막대로 크기를 보인다
    sx = 80.0
    d.ax.plot([sx, sx + 1000 * KX], [Y0 - 3.0, Y0 - 3.0], color=P["dim"], lw=2.0)
    d.ax.plot([sx, sx], [Y0 - 3.7, Y0 - 2.3], color=P["dim"], lw=1.2)
    d.ax.plot([sx + 1000 * KX, sx + 1000 * KX], [Y0 - 3.7, Y0 - 2.3], color=P["dim"], lw=1.2)
    d.text(sx + 1000 * KX + 1.2, Y0 - 3.0, "= 호출 1,000회", size=9, color=P["dim"], ha="left")
    for s in (0.0, 0.1, 0.2, 0.3):
        yy = Y0 + s * KY
        d.ax.plot([X0 - 0.6, X0], [yy, yy], color=P["edge"], lw=1.0)
        d.text(X0 - 1.2, yy, f"{s:.1f}", size=9, color=P["dim"], ha="right")
    d.text(53.0, 3.0, "호출 수 (Calls): 사각형의 가로 길이", size=10, color=P["dim"])
    d.text(1.2, 28.0, "평균 시간\n(R/Call, 초):\n사각형의 높이", size=10, color=P["dim"], ha="left")


diagram("01-total-time-area", draw, w=12, h=6.2, xmax=100, ymax=50)
