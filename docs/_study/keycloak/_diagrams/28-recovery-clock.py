"""CH28 6절 백업 간격이 잃는 양을, 되살리는 속도가 멈춘 시간을 정하는 시간표 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def lane(y, title, backup_x, lost_label):
        d.text(1.5, y + 8.6, title, size=10.6, ha="left")
        d.ax.plot([4, 97], [y, y], color=P["edge"], lw=1.6, zorder=1)
        crash, back = 72, 86
        d.box(backup_x, y - 1.6, crash - backup_x, 3.2, P["brown"], ec=P["orange"], lw=1.6)
        d.box(crash, y - 1.6, back - crash, 3.2, P["purple"], ec=P["accent"], lw=1.6)
        d.text((backup_x + crash) / 2 if crash - backup_x > 12 else backup_x - 1.2, y + 4.2,
               lost_label, size=9.8, color=P["orange"], ha="center" if crash - backup_x > 12 else "right")
        d.text((crash + back) / 2, y + 4.2, "멈춘 시간 (RTO) 40분", size=9.8, color=P["accent"])
        for x, label in ((crash, "17:00\n사고"), (back, "17:40\n다시 로그인된다")):
            d.ax.plot([x, x], [y - 3, y + 1.6], color=P["text"], lw=1.2, zorder=6)
            d.text(x, y - 5.6, label, size=9.4, color=P["dim"])

    lane(29, "하루 한 번 덤프", 14, "잃는 기록 (RPO) 14시간")
    d.ax.plot([14, 14], [26, 30.6], color=P["text"], lw=1.2, zorder=6)
    d.text(14, 23.4, "03:00\n덤프", size=9.4, color=P["dim"])
    lane(8.6, "파일째 복사한 백업에 변경 기록까지 보관", 69.5, "잃는 기록 (RPO) 몇 분")
    for i in range(20):
        x = 10 + i * 3.1
        d.ax.plot([x, x], [7.6, 9.6], color=P["accent"], lw=1.4, zorder=5)
    d.text(38, 3.2, "바뀐 것을 그때그때 다른 곳에 복사", size=9.4, color=P["dim"])


diagram("28-recovery-clock", draw, w=10, h=4.2, ymax=40)
