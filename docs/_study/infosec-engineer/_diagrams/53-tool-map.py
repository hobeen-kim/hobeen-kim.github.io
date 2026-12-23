"""CH53 여는 그림: 민지의 노트북에서 web까지, 도구마다 들여다보는 자리 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 46
Y, H = 18.0, 8.0              # 길 위의 장비가 놓인 높이
NODES = [("민지의 노트북\n198.51.100.77", 1, 18, "gray"), ("통신사", 26, 11, "chip"), ("라우터", 43, 11, "bg"),
         ("방화벽", 60, 11, "bg")]
WEB = (76, 23)


def draw(d):
    P, ax = d.P, d.ax
    mid = Y + H / 2

    def tool(x, y, sec, name, ask, ha="center"):
        d.text(x, y + 1.15, name, size=SIZE + 0.5, color=P["accent"], ha=ha)
        d.text(x, y - 1.15, f"{ask} ({sec})", size=SIZE - 0.5, color=P["dim"], ha=ha)

    # 길과 장비
    ax.plot([10, 80], [mid, mid], color=P["edge"], lw=1.8, zorder=1)
    for name, x, w, color in NODES:
        d.box(x, Y, w, H, P[color], ec=P["accent"] if name == "방화벽" else None, lw=2.2 if name == "방화벽" else 1.4)
        d.text(x + w / 2, mid, name, size=SIZE)
    x, w = WEB
    d.box(x, Y - 3.6, w, H + 7.2, P["blue"])
    d.text(86.8, Y + H + 1.4, "web", size=SIZE + 0.5)
    d.text(x + w / 2, Y - 2.1, "192.168.10.10", size=SIZE - 0.5)
    d.box(x + 1.4, Y - 0.6, 7.2, H, P["bg"])
    d.text(x + 5.0, Y - 0.6 + H / 2, "랜카드", size=SIZE)
    d.box(x + 11.4, Y - 0.6, 10.2, H, P["bg"])
    d.text(x + 16.5, Y - 0.6 + H / 2, "443번 포트\n웹 서버", size=SIZE)

    # 이름: DNS 서버
    d.box(22, 36, 19, 6.4, P["purple"])
    d.text(31.5, 39.2, "통신사 DNS 서버", size=SIZE)
    d.path([(9.5, Y + H + 0.4), (9.5, 39.2), (21.6, 39.2)], lw=1.8)
    tool(13.0, 32.2, "3절", "nslookup, dig", "이름이 맞게 풀리나", ha="left")

    # 길: 끝에서 끝까지
    d.arrow(80.5, 7.6, 9.5, 7.6, style="<|-|>", lw=1.8)
    for vx in (9.5, 80.5):
        ax.plot([vx, vx], [8.0, Y - (3.8 if vx > 50 else 0.3)], color=P["accent"], lw=1.0, ls=":", zorder=1)
    tool(40, 4.0, "1절", "ping, traceroute", "길이 이어져 있나")

    # 바로 옆
    d.arrow(76.2, 14.4, 65.5, 14.4, style="<|-|>", lw=1.8)
    tool(61.5, 12.2, "2절", "ip neigh, arp", "옆의 방화벽이 맞나")

    # 서버 안의 문과 랜카드
    d.arrow(81.0, 33.6, 81.0, Y + H - 0.4, lw=1.8)
    tool(74.0, 37.0, "4절, 5절", "tcpdump, Wireshark", "패킷이 오가나")
    d.arrow(92.5, 33.6, 92.5, Y + H - 0.4, lw=1.8)
    tool(92.5, 37.0, "2절", "ss, netstat", "문이 열렸나")


diagram("53-tool-map", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
