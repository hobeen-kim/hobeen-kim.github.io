"""CH46 3절 연결 하나의 일생: 오간 패킷과 양쪽의 상태. 번호는 셈하기 쉽게 고른 값이다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 84
C, S = 31, 69                 # 휴대폰과 web의 세로줄
SLOPE = 2.2                   # 패킷이 가는 동안 내려가는 높이

# 번호를 여기서 셈해 라벨에 쓴다
ISN_C, ISN_S, DATA = 100, 300, 20
c, s = ISN_C + 1, ISN_S + 1   # SYN이 번호 하나를 쓴다
fin_c = c + DATA
assert (c, s, fin_c, fin_c + 1, s + 1) == (101, 301, 121, 122, 302)

MSGS = [                      # (보내는 쪽, 떠난 높이, 글자)
    ("c", 71.0, f"SYN  순서 {ISN_C}"),
    ("s", 66.0, f"SYN+ACK  순서 {ISN_S}, 확인 {c}"),
    ("c", 61.0, f"ACK  순서 {c}, 확인 {s}"),
    ("c", 51.6, f"{DATA}바이트  순서 {c}, 확인 {s}"),
    ("s", 46.6, f"ACK  확인 {fin_c}"),
    ("c", 37.2, f"FIN+ACK  순서 {fin_c}, 확인 {s}"),
    ("s", 32.2, f"ACK  확인 {fin_c + 1}"),
    ("s", 23.6, f"FIN+ACK  순서 {s}, 확인 {fin_c + 1}"),
    ("c", 18.6, f"ACK  확인 {s + 1}"),
]
CLIENT = [("CLOSED", 76.0, 71.0), ("SYN_SENT", 71.0, 63.8), ("ESTABLISHED", 63.8, 37.2), ("FIN_WAIT1", 37.2, 30.0),
          ("FIN_WAIT2", 30.0, 21.4), ("TIME_WAIT", 21.4, 6.4), ("CLOSED", 6.4, 1.4)]
SERVER = [("LISTEN", 76.0, 68.8), ("SYN_RECV", 68.8, 58.8), ("ESTABLISHED", 58.8, 35.0), ("CLOSE_WAIT", 35.0, 23.6),
          ("LAST_ACK", 23.6, 16.4), ("CLOSED", 16.4, 1.4)]
HOT = {"SYN_RECV", "CLOSE_WAIT", "TIME_WAIT"}
PHASES = [(74.4, "3단계 연결"), (54.9, "데이터"), (40.6, "4단계 종료")]


def draw(d):
    P, ax = d.P, d.ax
    for x, name, color in ((C, "민지의 휴대폰", "gray"), (S, "web", "blue")):
        d.box(x - 10, 77.4, 20, 5.4, P[color])
        d.text(x, 80.1, name, size=SIZE + 1, weight="bold")
        ax.plot([x, x], [1.4, 77.2], color=P["edge"], lw=1.2, zorder=1)

    def states(items, x, w):
        for name, top, bottom in items:
            hot = name in HOT
            d.box(x, bottom + 0.35, w, top - bottom - 0.7, P["chip" if name in ("CLOSED",) else "gray" if x < 50 else "blue"],
                  ec=P["accent"] if hot else None, lw=2.4 if hot else 1.1)
            d.text(x + w / 2, (top + bottom) / 2, name, size=SIZE, weight="bold" if hot else "normal")

    states(CLIENT, 6, 19)
    states(SERVER, 75, 19)

    for y, name in PHASES:
        d.text((C + S) / 2, y, name, size=SIZE, color=P["dim"])
    for who, y, label in MSGS:
        x1, x2 = (C, S) if who == "c" else (S, C)
        d.arrow(x1, y, x2, y - SLOPE, lw=1.6)
        ax.text((C + S) / 2, y - SLOPE / 2 + 1.7, label, fontsize=SIZE, color=P["text"], ha="center", va="center",
                zorder=6, bbox=dict(boxstyle="square,pad=0.1", fc=P["bg"], ec="none"))
    d.text(15.5, 10.4, "2MSL을 기다린다", size=SIZE - 1, color=P["dim"])


diagram("46-tcp-states", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
