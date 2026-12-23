"""CH69 4절 TLS 1.2와 1.3의 연결 과정을 나란히: 왕복 수와 암호화가 시작되는 곳 (light/dark PNG)."""
from _common import diagram

SIZE = 10
CHIP, STEP, FLIGHT = 3.0, 3.6, 4.4        # 메시지 상자의 높이, 상자 사이의 간격, 화살표 사이의 여백
TOP = 66
# (보내는 쪽, [(메시지, 암호화했나)])
TLS12 = [
    ("c", [("ClientHello", 0)]),
    ("s", [("ServerHello", 0), ("Certificate", 0), ("ServerKeyExchange", 0), ("ServerHelloDone", 0)]),
    ("c", [("ClientKeyExchange", 0), ("ChangeCipherSpec", 0), ("Finished", 1)]),
    ("s", [("ChangeCipherSpec", 0), ("Finished", 1)]),
    ("c", [("HTTP 요청", 1)]),
]
TLS13 = [
    ("c", [("ClientHello + 키 교환 값", 0)]),
    ("s", [("ServerHello + 키 교환 값", 0), ("EncryptedExtensions", 1), ("Certificate", 1),
           ("CertificateVerify", 1), ("Finished", 1)]),
    ("c", [("Finished", 1), ("HTTP 요청", 1)]),
]


def draw(d):
    P, ax = d.P, d.ax

    def panel(x0, title, trips, flights):
        cx, sx = x0 + 6.5, x0 + 41.5
        d.text(x0 + 24, TOP + 7.2, title, size=SIZE + 3, weight="bold")
        for x, name, color in ((cx, "브라우저", "gray"), (sx, "서버", "blue")):
            d.box(x - 5.5, TOP, 11, 4.4, P[color])
            d.text(x, TOP + 2.2, name, size=SIZE + 0.5)
        y = TOP - 2.2
        for who, chips in flights:
            for label, enc in chips:
                d.box(x0 + 9.5, y - CHIP, 29, CHIP, P["purple" if enc else "chip"], lw=1.1, r=0.02)
                d.text(x0 + 24, y - CHIP / 2, label, size=SIZE)
                y -= STEP
            y -= 0.5
            a, b = (cx, sx) if who == "c" else (sx, cx)
            d.arrow(a, y, b, y, lw=1.8)
            y -= FLIGHT - 2.4
        for x in (cx, sx):
            ax.plot([x, x], [y + 0.4, TOP], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
        d.text(x0 + 24, y - 2.0, trips, size=SIZE + 1, color=P["accent"])

    panel(1, "TLS 1.2", "요청을 보내기까지 왕복 두 번", TLS12)
    panel(51, "TLS 1.3", "요청을 보내기까지 왕복 한 번", TLS13)
    ax.plot([50, 50], [6, TOP + 9], color=P["edge"], lw=1.0, ls=":", zorder=1)

    for x, color, label in ((33, "chip", "그대로 보이는 메시지"), (57, "purple", "암호화한 메시지")):
        d.box(x, 1.2, 3.2, 2.4, P[color], lw=1.1, r=0.02)
        d.text(x + 4.2, 2.4, label, size=SIZE, ha="left")


diagram("69-tls-compare", draw, w=11.4, h=8.7, ymax=76)
