"""9장: 대량 UPDATE를 한 트랜잭션으로 할 때와 청크마다 COMMIT할 때 (다른 요청의 대기 비교)."""
from _common import diagram


def draw(d):
    P = d.P
    # 위: 한 트랜잭션
    d.text(9.5, 30.5, "한 트랜잭션\n(COMMIT 1번)", size=10.5, weight="bold")
    d.box(20, 29, 72, 5, P["blue"])
    d.text(56, 31.5, "UPDATE 26만 행: 바꾼 행의 락을 커밋까지 쥔다", size=10)
    d.ax.plot([92, 92], [23.5, 35.5], color=P["dim"], lw=1.2)
    d.text(92, 36.8, "COMMIT", size=8.5, color=P["dim"])
    d.box(40, 24.2, 52, 3.4, P["gray"], ec=P["orange"], lw=1.5)
    d.text(66, 25.9, "같은 행을 고치려는 다른 요청: 커밋까지 대기", size=9.2, color=P["orange"])
    d.box(92.6, 24.2, 2.4, 3.4, P["green"], ec=P["accent"])

    # 아래: 청크마다 COMMIT
    d.text(9.5, 12.5, "청크마다\nCOMMIT", size=10.5, weight="bold")
    xs = [20 + i * 12.6 for i in range(6)]
    for x in xs:
        d.box(x, 11, 9, 5, P["blue"])
        d.text(x + 4.5, 13.5, "5천 행", size=9.2)
        d.ax.plot([x + 9.6, x + 9.6], [10.2, 16.8], color=P["dim"], lw=1.0)
    d.text(xs[0] + 9.6, 18.0, "COMMIT", size=8, color=P["dim"])
    # 다른 요청은 청크 사이에 통과
    d.box(41.4, 5.8, 3.4, 3.4, P["green"], ec=P["accent"])
    d.box(66.6, 5.8, 3.4, 3.4, P["green"], ec=P["accent"])
    d.text(56, 2.6, "다른 요청은 청크 사이에 잠깐 기다렸다 지나간다", size=9.2, color=P["accent"])
    d.arrow(50, 3.8, 43.6, 5.6, color=P["accent"], lw=1.2)
    d.arrow(62, 3.8, 67.8, 5.6, color=P["accent"], lw=1.2)


diagram("09-batch-chunks", draw, w=12, h=4.8, xmax=100, ymax=40)
