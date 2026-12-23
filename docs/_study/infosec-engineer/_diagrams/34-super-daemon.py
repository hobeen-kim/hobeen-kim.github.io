"""CH34 2절 단독 데몬과 슈퍼 데몬이 포트를 지키는 방법 (light/dark PNG)."""
from _common import diagram

SERVERS = [("23", "in.telnetd", 24.4), ("79", "in.fingerd", 14.2), ("513", "in.rlogind", 4)]


def draw(d):
    P = d.P
    d.text(8, 47, "접속", size=11.5, color=P["dim"])
    d.text(43, 47, "늘 떠 있는 데몬", size=11.5, color=P["dim"])
    d.text(85, 47, "접속이 올 때만 뜨는 서버", size=11.5, color=P["dim"])

    d.box(1, 35, 14, 8.4, P["gray"])
    d.text(8, 39.2, "22번", size=12)
    d.box(32, 35, 22, 8.4, P["blue"])
    d.text(43, 39.2, "sshd (단독)", size=12)
    d.arrow(15.4, 39.2, 31.6, 39.2)

    d.box(32, 4, 22, 28.8, P["blue"], ec=P["accent"], lw=2.2)
    d.text(43, 18.4, "xinetd\n(슈퍼 데몬)", size=12)
    for port, server, y in SERVERS:
        mid = y + 4.2
        d.box(1, y, 14, 8.4, P["gray"])
        d.text(8, mid, f"{port}번", size=12)
        d.arrow(15.4, mid, 31.6, mid)
        d.arrow(54.4, mid, 74.6, mid, ls="--")
        d.ax.add_patch(d_box(d, 75, y, 20, 8.4))
        d.text(85, mid, server, size=12)


def d_box(d, x, y, w, h):
    """점선 테두리 상자. 늘 떠 있지 않은 서버를 나타낸다."""
    from matplotlib.patches import FancyBboxPatch
    return FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4,
                          linestyle="--", edgecolor=d.P["edge"], facecolor=d.P["chip"])


diagram("34-super-daemon", draw, w=11, h=5.1, ymax=50)
