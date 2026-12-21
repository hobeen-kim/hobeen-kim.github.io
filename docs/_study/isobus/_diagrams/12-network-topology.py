"""CH12 §8 전형적 ISO 11783 토폴로지와 CF 주소 (light/dark PNG)."""
from _common import diagram


def node(d, x, y):
    P = d.P
    d.ax.plot([x], [y], marker="o", markersize=6, color=P["text"], zorder=6)


def link(d, x1, x2, y):
    d.ax.plot([x1, x2], [y, y], color=d.P["edge"], lw=1.2, zorder=2)


def draw(d):
    P = d.P
    tbus, ibus = 34, 70

    # 트랙터(장치) 그룹: CF 6개가 트랙터 네트워크에 연결
    d.box(2, 16, 26, 58, P["gray"], ec=P["edge"])
    d.text(15, 70.5, "트랙터", size=10, weight="bold")
    for i, addr in enumerate(["35", "7", "30", "31", "3", "0"]):
        y = 61 - i * 8.6
        d.box(6, y, 18, 6, P["blue"])
        d.text(15, y + 3, f"CF 주소 {addr}", size=8.6)
        link(d, 24, tbus, y + 3)
        node(d, tbus, y + 3)

    # 버스 2개
    d.ax.plot([tbus, tbus], [6, 70], color=P["accent"], lw=2.6, zorder=2)
    d.ax.plot([ibus, ibus], [6, 79], color=P["accent"], lw=2.6, zorder=2)
    d.text(tbus, 74, "트랙터\n네트워크", size=9, weight="bold", color=P["accent"])
    d.text(ibus - 2, 79, "작업기 네트워크", size=9, weight="bold", color=P["accent"], ha="right")

    # TECU: 두 네트워크를 잇는다
    d.box(40, 3, 24, 11, P["brown"], ec=P["accent"], lw=1.6)
    d.text(52, 8.5, "TECU\nECU 7 / 주소 240", size=8.8, weight="bold")
    link(d, tbus, 40, 8.5)
    link(d, 64, ibus, 8.5)
    node(d, tbus, 8.5)
    node(d, ibus, 8.5)

    # VT + 관리 컴퓨터 게이트웨이: 한 ECU에 CF 2개
    d.box(76, 11, 50, 13, P["gray"], ec=P["edge"])
    d.text(101, 21.4, "ECU 6 (트랙터 탑재)", size=8.5, color=P["dim"])
    d.box(79, 13, 21, 6, P["purple"])
    d.text(89.5, 16, "VT 38", size=8.8)
    d.box(102, 13, 21, 6, P["purple"])
    d.text(112.5, 16, "관리 GW 37", size=8.8)
    link(d, ibus, 76, 17.5)
    node(d, ibus, 17.5)

    # TC
    d.box(76, 28, 30, 7, P["purple"])
    d.text(91, 31.5, "TC 247 (ECU 5)", size=8.8)
    link(d, ibus, 76, 31.5)
    node(d, ibus, 31.5)

    # 작업기 1: ECU 3대가 저마다 버스에 붙는다
    d.box(76, 38, 50, 17.5, P["gray"], ec=P["edge"])
    d.text(113, 46.7, "작업기 1", size=9, weight="bold")
    for i, (ecu, a) in enumerate([("ECU 4", "a4"), ("ECU 3", "a3"), ("ECU 2", "a2")]):
        y = 39.3 + i * 5.4
        d.box(79, y, 24, 4.4, P["green"])
        d.text(91, y + 2.2, f"{ecu} / 주소 {a}", size=8.4)
        link(d, ibus, 79, y + 2.2)
        node(d, ibus, y + 2.2)

    # 작업기 2: ECU 1개
    d.box(76, 58, 50, 15, P["gray"], ec=P["edge"])
    d.text(101, 70, "작업기 2", size=9, weight="bold")
    d.box(79, 61, 24, 4.4, P["green"])
    d.text(91, 63.2, "ECU 1 / 주소 a1", size=8.4)
    link(d, ibus, 79, 63.2)
    node(d, ibus, 63.2)

    d.text(114, 63.2, "a1~a4는 128~235\n에서 스스로 고름", size=8, color=P["dim"])


diagram("12-network-topology", draw, w=13, h=8.2, xmax=130, ymax=82)
