"""CH74 4절 같은 요청에서 방화벽과 웹 방화벽이 보는 곳 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y, h = 10.5, 15
    d.box(1, y, 21, h, P["gray"])
    d.text(11.5, y + 11.4, "IP 헤더", size=12.5, weight="bold")
    d.text(11.5, y + 5.6, "출발지 198.51.100.23\n목적지 203.0.113.10", size=11)
    d.box(23, y, 17, h, P["gray"])
    d.text(31.5, y + 11.4, "TCP 헤더", size=12.5, weight="bold")
    d.text(31.5, y + 5.6, "목적지 포트 443", size=11)
    d.box(41, y, 58, h, P["blue"])
    d.text(70, y + 12.6, "HTTP 요청", size=12.5, weight="bold")
    for x, w, name, value in ((42.2, 23.4, "주소", "/orders?order_id=20418'"), (66.6, 15.4, "머리글", "Host, Cookie"),
                              (83, 14.8, "본문", "memo=문 앞에")):
        d.box(x, y + 1.6, w, 8.6, P["bg"])
        d.text(x + w / 2, y + 7.9, name, size=10.5, color=P["dim"])
        d.text(x + w / 2, y + 4.0, value, size=11)
    for x1, x2, name, color in ((1, 40, "방화벽이 보는 곳", "dim"), (41, 99, "웹 방화벽이 보는 곳", "accent")):
        d.ax.plot([x1, x1, x2, x2], [8.3, 6.1, 6.1, 8.3], color=P[color], lw=2.2)
        d.text((x1 + x2) / 2, 2.6, name, size=13, color=P["text"] if color == "dim" else P["accent"], weight="bold")


diagram("74-request-view", draw, w=12, h=3.1, ymax=26.5)
