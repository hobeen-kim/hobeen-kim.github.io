"""CH48 4절 uRPF. R1이 출발지를 라우팅 테이블에서 되짚어 들어온 자리와 견준다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P
    d.box(37, 3, 26, 27, P["bg"], ec=P["accent"], lw=2.2)
    d.text(50, 27.2, "R1의 라우팅 테이블", size=SIZE)
    rows = [("0.0.0.0/0", "Gi0/0로"), ("192.168.0.0/16", "Gi0/1로"), ("203.0.113.0/24", "Gi0/1로")]
    for i, (net, out) in enumerate(rows):
        y = 21.0 - i * 5.4
        d.box(38.6, y, 22.8, 4.2, P["chip"])
        d.text(40, y + 2.1, net, size=SIZE - 0.5, ha="left")
        d.text(60, y + 2.1, out, size=SIZE - 0.5, color=P["accent"], ha="right")
    d.text(38.4, 5.4, "Gi0/0 (통신사)", size=SIZE - 1, color=P["dim"], ha="left")
    d.text(61.6, 5.4, "Gi0/1 (방화벽)", size=SIZE - 1, color=P["dim"], ha="right")

    def packet(side, y, src, note, ok):
        x = 1 if side == "l" else 76
        d.box(x, y, 23, 6.6, P["gray"] if ok else P["brown"])
        d.text(x + 11.5, y + 4.6, src, size=SIZE)
        d.text(x + 11.5, y + 1.9, note, size=SIZE - 1, color=P["text"])
        color = P["accent"] if ok else P["orange"]
        x1, x2 = (24.6, 36.2) if side == "l" else (75.4, 63.8)
        d.arrow(x1, y + 3.3, x2, y + 3.3, color=color, ls="-" if ok else "--")
        d.text((x1 + x2) / 2, y + 5.4, "통과" if ok else "버림", size=SIZE - 0.5, color=color)

    packet("l", 20.4, "출발지 198.51.100.77", "길은 Gi0/0, 온 곳도 Gi0/0", True)
    packet("l", 8.4, "출발지 192.168.30.11", "길은 Gi0/1, 온 곳은 Gi0/0", False)
    packet("r", 20.4, "출발지 203.0.113.2", "길은 Gi0/1, 온 곳도 Gi0/1", True)
    packet("r", 8.4, "출발지 198.51.100.200", "길은 Gi0/0, 온 곳은 Gi0/1", False)


diagram("48-urpf", draw, w=11, h=3.5, ymax=31.8)
