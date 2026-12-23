"""CH35 5절 12월 19일 새벽의 침입을 로그 넷에서 모아 시각 순서로 세운 시간표 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 47
AT = {"02:09": 25.0, "02:31": 38.6, "02:33": 52.2, "02:36": 65.8, "02:41": 79.4, "02:47": 93.0}
LANES = [("secure", "grep", 32.0), ("wtmp", "last", 23.0), ("messages", "grep", 14.0), ("pacct", "lastcomm", 5.0)]
Y = {name: y for name, _, y in LANES}
H, W = 7.2, 12.4
STEPS = [
    ("secure", "02:09", "첫 실패"),
    ("secure", "02:31", "준호의\n계정으로 성공"),
    ("wtmp", "02:31", "들어옴"),
    ("messages", "02:33", "su로 root"),
    ("secure", "02:36", "sysmon을\n만듦"),
    ("pacct", "02:41", "SetUID 셸을\n만듦"),
    ("secure", "02:47", "접속 끊김"),
    ("wtmp", "02:47", "나감"),
]


def draw(d):
    P = d.P
    for clock, x in AT.items():
        d.text(x, 44.6, clock, size=SIZE + 0.5, color=P["accent"], weight="bold")
        d.ax.plot([x, x], [2.0, 42.6], color=P["edge"], lw=1, ls=(0, (4, 4)), zorder=1)
    for name, command, y in LANES:
        d.box(1, y, 14.5, H, P["green"])
        d.text(8.2, y + 5.0, name, size=SIZE, weight="bold")
        d.text(8.2, y + 2.1, command, size=SIZE - 1, color=P["dim"])
        d.ax.plot([16, 99.4], [y + H / 2, y + H / 2], color=P["edge"], lw=0.8, zorder=0)
    for lane, clock, label in STEPS:
        d.box(AT[clock] - W / 2, Y[lane], W, H, P["brown"], ec=P["orange"], lw=1.6)
        d.text(AT[clock], Y[lane] + H / 2, label, size=SIZE - 1)


diagram("35-intrusion-timeline", draw, w=11, h=4.9, ymax=YMAX)
