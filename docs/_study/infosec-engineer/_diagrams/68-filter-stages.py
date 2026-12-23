"""CH68 3절 스팸이 걸러지는 네 단계 (light/dark PNG)."""
from _common import diagram

STAGES = [
    ("접속", ["RBL", "sendmail access"]),
    ("봉투", ["SPF", "회색 목록"]),
    ("본문", ["DKIM, DMARC", "SpamAssassin"]),
    ("배달", ["Procmail"]),
]


def draw(d):
    P = d.P
    d.box(1, 9.5, 11, 9, P["gray"])
    d.text(6.5, 14, "들어온\n메일", size=11)
    x, w, gap = 16.5, 15.2, 3.4
    d.arrow(12.3, 14, x - 0.3, 14)
    for i, (name, tools) in enumerate(STAGES):
        d.box(x, 4, w, 20, P["bg"], ec=P["accent"], lw=2.0)
        d.text(x + w / 2, 21, name, size=12, color=P["accent"], weight="bold")
        for k, tool in enumerate(tools):
            y = 12.2 - k * 6.4 if len(tools) == 2 else 9.0
            d.box(x + 1, y, w - 2, 5.2, P["purple"])
            d.text(x + w / 2, y + 2.6, tool, size=10)
        if i < len(STAGES) - 1:
            d.arrow(x + w + 0.3, 14, x + w + gap - 0.3, 14)
        x += w + gap
    d.arrow(x - gap + 0.3, 14, 90.2, 14)
    d.box(90.5, 9.5, 8.7, 9, P["green"])
    d.text(94.85, 14, "편지함", size=11)


diagram("68-filter-stages", draw, w=11.5, h=3.0, ymax=26)
