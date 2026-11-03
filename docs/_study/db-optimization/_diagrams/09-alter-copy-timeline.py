"""9장: ALGORITHM=COPY ALTER 도중의 SELECT와 UPDATE (MySQL 8.4.13 실측, 30만 행)."""
from _common import diagram

T0 = 21.0      # t=0초의 x 좌표
SCALE = 4.85   # 1초당 x 길이


def tx(t):
    return T0 + t * SCALE


def draw(d):
    P = d.P
    lanes = [("ALTER TABLE\n(ALGORITHM=COPY)", 34.5),
             ("SELECT\n(id = 10)", 21.5),
             ("UPDATE\n(id = 10)", 9.5)]
    for label, y in lanes:
        d.text(10, y, label, size=10.5, weight="bold")

    # ALTER: 0 ~ 15.07초 동안 새 테이블로 복사
    d.box(tx(0), 31.5, tx(15.07) - tx(0), 6, P["blue"])
    d.text((tx(0) + tx(15.07)) / 2, 34.5, "copy to tmp table: 30만 행을 새 테이블로 복사 (15.07초)", size=10.5)
    d.text(tx(0), 28.6, "ALTER가 쥔 락: SHARED_NO_WRITE (읽기는 허용, 쓰기는 막음)",
           size=9.5, color=P["dim"], ha="left")

    # SELECT: 0.96초에 시작해 0.003초 만에 끝
    d.box(tx(0.96), 19.6, 1.0, 3.8, P["green"], ec=P["accent"])
    d.text(tx(0.96) + 2.5, 21.5, "0.96초에 시작, 0.003초 만에 끝 (읽기는 통과)", size=10,
           ha="left", color=P["accent"])

    # UPDATE: 0.97초에 시작, ALTER가 끝날 때까지 대기
    d.box(tx(0.97), 7.0, tx(15.08) - tx(0.97), 5, P["gray"], ec=P["orange"], lw=1.6)
    d.text((tx(0.97) + tx(15.08)) / 2, 9.5,
           "Waiting for table metadata lock (SHARED_WRITE 대기, 14.1초)", size=10, color=P["orange"])
    d.box(tx(15.08) + 0.4, 7.0, 2.2, 5, P["green"], ec=P["accent"])

    # 시간 축
    d.ax.plot([tx(0), tx(16)], [3.2, 3.2], color=P["edge"], lw=1.2)
    for t in (0, 5, 10, 15):
        d.ax.plot([tx(t), tx(t)], [2.6, 3.8], color=P["edge"], lw=1.2)
        d.text(tx(t), 1.0, f"{t}초", size=9.5, color=P["dim"])
    # ALTER 끝 시점 점선
    d.ax.plot([tx(15.07), tx(15.07)], [3.8, 40], color=P["dim"], lw=1.0, ls=":")
    d.text(tx(15.07), 41.5, "ALTER 끝", size=9.5, color=P["dim"])


diagram("09-alter-copy-timeline", draw, w=12, h=5.4, xmax=100, ymax=45)
