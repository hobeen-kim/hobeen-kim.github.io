"""17장: 대량 DELETE를 한 트랜잭션으로 할 때와 1,000행씩 나눠 커밋할 때의 락 보유 시간 비교 (시간 축)."""
from _common import diagram


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    T0, T1 = 24, 116

    # 시간 축
    d.arrow(T0, 2.5, T1, 2.5, color=P["dim"], lw=1.2)
    d.text(T1 - 1, 0.6, "시간", size=8.6, color=P["dim"], ha="right")

    # ---- 한 번에 ----
    d.text(2, 41.5, "한 번에 지우기", size=10.5, weight="bold", ha="left")
    d.text(2, 37.4, "DELETE 세션", size=8.8, color=P["dim"], ha="left")
    d.box(T0, 35, 78, 5, P["brown"], ec=O, lw=1.6)
    d.text(T0 + 39, 37.5, "DELETE 66,293행: 커밋할 때까지 락을 쥐고 있다", size=9, weight="bold")
    d.text(2, 31.4, "다른 세션", size=8.8, color=P["dim"], ha="left")
    d.box(T0 + 4, 29.2, 74, 4.4, P["bg"], ec=O, lw=1.2)
    d.text(T0 + 41, 31.4, "같은 행을 고치려면 기다린다", size=8.8, color=O)
    d.box(T0 + 78.6, 29.2, 13, 4.4, P["green"])
    d.text(T0 + 85.1, 31.4, "실행", size=8.8)

    # ---- 나눠서 ----
    d.text(2, 20.5, "1,000행씩 나눠 지우기", size=10.5, weight="bold", ha="left")
    d.text(2, 16.4, "DELETE 세션", size=8.8, color=P["dim"], ha="left")
    w, gap = 8.0, 3.6
    for i in range(8):
        x = T0 + i * (w + gap)
        d.box(x, 14, w, 5, P["blue"], ec=A, lw=1.4)
        d.text(x + w / 2, 16.5, "1,000", size=8.2, weight="bold")
        d.text(x + w + gap / 2, 19.9, "커밋", size=7.4, color=A) if i < 7 else None
    d.text(2, 10.4, "다른 세션", size=8.8, color=P["dim"], ha="left")
    for i in range(7):
        x = T0 + i * (w + gap) + w + 0.3
        d.box(x, 8.2, gap - 0.6, 4.4, P["green"])
    d.text(T0 + 46, 5.4, "묶음 사이사이에 다른 작업이 끼어든다", size=8.8, color=A)


diagram("17-batch-delete", draw, w=11.5, h=4.6, xmax=120, ymax=45)
