"""12장: 16GB 서버에서 버퍼 풀에 메모리를 얼마나 주는가 (DB 전용 vs 애플리케이션과 함께)."""
from _common import diagram

X0, X1 = 34, 114          # 0GB ~ 16GB
GB = (X1 - X0) / 16


def gx(gb):
    return X0 + gb * GB


def draw(d):
    P = d.P
    ax = d.ax
    # 1) DB 전용 서버
    d.text(2, 37.2, "DB 전용 서버", size=10.5, weight="bold", ha="left")
    d.text(2, 33.6, "메모리 16GB", size=8.8, color=P["dim"], ha="left")
    d.box(gx(0), 31, gx(12) - gx(0), 9, P["green"])
    d.text((gx(0) + gx(12)) / 2, 36.8, "버퍼 풀 12GB (75%)", size=10, weight="bold")
    d.text((gx(0) + gx(12)) / 2, 33.4, "innodb_buffer_pool_size = 12G", size=8.4, color=P["dim"])
    d.box(gx(12), 31, gx(16) - gx(12), 9, P["gray"])
    d.text((gx(12) + gx(16)) / 2, 36.8, "나머지 4GB", size=9.5, weight="bold")
    d.text((gx(12) + gx(16)) / 2, 33.4, "OS · 커넥션 버퍼 등", size=8.2, color=P["dim"])

    # 2) 애플리케이션과 함께 쓰는 서버
    d.text(2, 16.2, "애플리케이션과", size=10.5, weight="bold", ha="left")
    d.text(2, 12.6, "같은 서버 16GB", size=8.8, color=P["dim"], ha="left")
    d.box(gx(0), 10, gx(8) - gx(0), 9, P["green"])
    d.text((gx(0) + gx(8)) / 2, 15.8, "버퍼 풀 8GB (50%)", size=10, weight="bold")
    d.text((gx(0) + gx(8)) / 2, 12.4, "60%면 약 9.6GB", size=8.4, color=P["dim"])
    d.box(gx(8), 10, gx(16) - gx(8), 9, P["purple"])
    d.text((gx(8) + gx(16)) / 2, 15.8, "애플리케이션 · OS · 커넥션 버퍼 등", size=9.5, weight="bold")
    d.text((gx(8) + gx(16)) / 2, 12.4, "DB 밖의 프로그램도 메모리를 쓴다", size=8.4, color=P["dim"])

    # 눈금
    for gb in (0, 4, 8, 12, 16):
        ax.plot([gx(gb), gx(gb)], [5.0, 6.4], color=P["edge"], lw=1.2)
        d.text(gx(gb), 3.0, f"{gb}GB", size=8.4, color=P["dim"])
    ax.plot([gx(0), gx(16)], [5.7, 5.7], color=P["edge"], lw=1.0)

    # 나머지 메모리 쓰임
    d.text(gx(12) - 1.0, 44.6, "나머지 메모리: OS, 커넥션마다 잡는 정렬·조인 버퍼, 로그 버퍼, 내부 임시 테이블",
           size=8.4, color=P["dim"], ha="right")
    d.arrow(gx(12) - 0.4, 44.6, gx(13.2), 40.4, color=P["edge"], lw=1.2, rad=-0.3)


diagram("12-memory-split", draw, w=12, h=4.8, xmax=120, ymax=48)
