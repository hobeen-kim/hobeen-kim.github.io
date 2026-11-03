"""12장: 큰 테이블 DDL이 레플리카 지연을 만드는 과정 (예: DDL이 10분 걸릴 때)."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax
    d.text(2, 35.6, "프라이머리", size=11, weight="bold", ha="left")
    d.text(2, 32.2, "(소스)", size=8.4, color=P["dim"], ha="left")
    d.text(2, 16.6, "레플리카", size=11, weight="bold", ha="left")

    # 프라이머리
    d.box(16, 30, 40, 9, P["blue"])
    d.text(36, 36.2, "ALTER TABLE 실행 (예: 10분)", size=9.6, weight="bold")
    d.text(36, 32.4, "Online DDL이라 DML도 계속 받는다", size=8.4, color=P["dim"])
    d.box(57, 30, 59, 9, P["gray"])
    d.text(86.5, 34.5, "새 트랜잭션이 계속 커밋된다", size=9, color=P["dim"])
    ax.plot([56.5, 56.5], [28.5, 41.5], color=P["accent"], lw=2)
    d.text(56.5, 43.2, "끝나면 binlog에 기록", size=8.6, color=P["accent"])

    # 레플리카
    d.box(16, 12, 40, 9, P["gray"])
    d.text(36, 16.5, "그사이 DML은 평소처럼 따라간다", size=8.8, color=P["dim"])
    d.box(57, 12, 40, 9, P["brown"])
    d.text(77, 18.2, "같은 DDL을 다시 실행 (10분)", size=9.6, weight="bold")
    d.text(77, 14.4, "뒤의 트랜잭션은 끝날 때까지 기다린다", size=8.4)
    d.box(98, 12, 18, 9, P["green"])
    d.text(107, 16.5, "밀린 것 따라잡기", size=8.8)
    d.arrow(56.5, 29.7, 58.5, 21.4, color=P["accent"])
    d.text(59.5, 25.4, "binlog 전송", size=8.4, color=P["accent"], ha="left")

    # 지연 표시
    ax.plot([57, 97], [8.4, 8.4], color=P["orange"], lw=1.6)
    for x in (57, 97):
        ax.plot([x, x], [7.2, 9.6], color=P["orange"], lw=1.6)
    d.text(77, 5.6, "레플리카 지연이 최대 약 10분까지 커진다", size=9.2, color=P["orange"], weight="bold")
    d.arrow(16, 1.6, 117, 1.6, color=P["edge"], lw=1.2)
    d.text(15, 1.6, "시간", size=8.4, color=P["dim"], ha="right")


diagram("12-replica-lag-ddl", draw, w=12, h=4.6, xmax=120, ymax=46)
