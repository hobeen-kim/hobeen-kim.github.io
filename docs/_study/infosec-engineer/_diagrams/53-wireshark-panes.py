"""CH53 5절 Wireshark 화면의 세 칸. 값은 실습에서 뜬 cap.pcap의 첫 패킷들이다 (light/dark PNG)."""
from _common import diagram

LIST = [
    ("1", "0.000", "198.51.100.77", "192.168.10.10", "TCP", "40080 → 443 [SYN]"),
    ("2", "1.010", "198.51.100.77", "192.168.10.10", "TCP", "[TCP Retransmission] 40080 → 443 [SYN]"),
    ("3", "2.034", "198.51.100.77", "192.168.10.10", "TCP", "[TCP Retransmission] 40080 → 443 [SYN]"),
    ("4", "2.414", "198.51.100.140", "192.168.10.10", "TCP", "39896 → 443 [SYN]"),
]
COLS = [(14.5, "번호"), (20, "시각"), (28, "보낸 곳"), (43, "받는 곳"), (57.5, "종류"), (64.5, "요약")]
DETAIL = [
    (0, "Internet Protocol Version 4, Src: 198.51.100.77, Dst: 192.168.10.10"),
    (0, "Transmission Control Protocol, Src Port: 40080, Dst Port: 443"),
    (1, "Sequence Number (raw): 1164629422"),
    (1, "Flags: 0x002 (SYN)"),
]
# 같은 패킷의 0x0020번째 바이트부터. Flags 줄을 고르면 두 바이트(a0 02)가 표시된다
BYTES = [("0020", "0a 0a 9c 90 01 bb 45 6a d5 ae 00 00 00 00 a0 02"),
         ("0030", "fa f0 f5 61 00 00 02 04 05 b4 04 02 08 0a 27 ba")]
MONO = "Menlo"


def draw(d):
    P, ax = d.P, d.ax

    def pane(y, h, name):
        d.box(12, y, 87, h, P["chip"])
        d.text(6.0, y + h / 2, name, size=11.5)

    def mark(x, y, w, h):
        d.box(x, y, w, h, P["blue"], ec=P["accent"], lw=1.6, r=0.015)

    # 목록
    pane(34, 18.6, "패킷 목록")
    for x, name in COLS:
        d.text(x, 50.2, name, size=10, color=P["dim"], ha="left")
    mark(13, 45.0, 85, 3.2)
    for i, row in enumerate(LIST):
        for (x, _), value in zip(COLS, row):
            d.text(x, 46.6 - i * 3.5, value, size=10, ha="left")

    # 상세
    pane(14.6, 16.6, "패킷 상세")
    mark(16.5, 15.9, 21, 3.2)
    for i, (depth, line) in enumerate(DETAIL):
        d.text(14.5 + depth * 3, 28.6 - i * 3.7, line, size=10, ha="left")

    # 바이트
    pane(2.4, 9.4, "패킷 바이트")
    step = 2.9
    for r, (offset, line) in enumerate(BYTES):
        y = 9.2 - r * 3.9
        ax.text(14.5, y, offset, fontsize=10, family=MONO, color=P["dim"], va="center", zorder=5)
        for i, b in enumerate(line.split()):
            x = 22 + i * step + (1.4 if i > 7 else 0)
            if (r, i) == (0, 14):
                mark(x - 0.5, y - 1.6, 5.9, 3.2)
            ax.text(x, y, b, fontsize=10, family=MONO, color=P["text"], va="center", zorder=5)

    # 한 칸에서 고르면 다음 칸이 따라간다
    d.arrow(6.0, 40.6, 6.0, 25.4, lw=1.6)
    d.arrow(6.0, 20.4, 6.0, 9.4, lw=1.6)


diagram("53-wireshark-panes", draw, w=11, h=6.0, ymax=54)
