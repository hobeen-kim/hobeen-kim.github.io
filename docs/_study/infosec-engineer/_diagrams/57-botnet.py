"""CH57 1절 분산 서비스 거부 공격의 구조: 공격자, 명령 제어 서버, 봇, 피해자와 교재의 옛 이름 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 44
BOTS = ["PC", "PC", "카메라", "공유기", "카메라", "PC"]
BOT_H, BOT_STEP, BOT_TOP = 4.2, 5.5, 29.6


def draw(d):
    P = d.P

    def head(cx, name, old):
        d.text(cx, 41.0, name, size=SIZE + 0.5, color=P["accent"])
        d.text(cx, 37.6, old, size=SIZE - 1, color=P["dim"])

    head(7.5, "공격자", "")
    head(31, "명령 제어 서버(C2)", "옛 이름: 마스터, 핸들러")
    head(60, "봇", "옛 이름: 에이전트, 좀비")
    head(92, "피해자", "")

    mid = BOT_TOP + BOT_H / 2 - BOT_STEP * 2.5
    d.box(1, mid - 4.5, 13, 9, P["brown"])
    d.text(7.5, mid, "공격자", size=SIZE)

    servers = [mid + BOT_STEP * 1.5, mid - BOT_STEP * 1.5]
    for y in servers:
        d.box(24, y - 3.4, 14, 6.8, P["brown"])
        d.text(31, y, "명령 제어 서버", size=SIZE)
        d.arrow(14.4, mid + (y - mid) * 0.12, 23.6, y, color=P["dim"], ls="--", lw=1.5)

    for i, name in enumerate(BOTS):
        y = BOT_TOP - i * BOT_STEP
        cy = y + BOT_H / 2
        d.box(53, y, 14, BOT_H, P["gray"], ec=P["orange"], lw=1.6)
        d.text(60, cy, name, size=SIZE)
        src = servers[i // 3]
        d.arrow(38.4, src + (cy - src) * 0.2, 52.6, cy, color=P["dim"], ls="--", lw=1.5)
        d.arrow(67.4, cy, 85.6, mid + (cy - mid) * 0.22, color=P["orange"], lw=1.7)

    d.box(86, mid - 5, 13, 10, P["blue"])
    d.text(92.5, mid, "web", size=SIZE)
    d.text(19, mid + 10.6, "명령", size=SIZE - 0.5, color=P["dim"])
    d.text(45.5, mid + 14.6, "명령", size=SIZE - 0.5, color=P["dim"])
    d.text(77.5, mid + 12.6, "공격", size=SIZE - 0.5, color=P["orange"])


diagram("57-botnet", draw, w=10.6, h=4.7, ymax=YMAX)
