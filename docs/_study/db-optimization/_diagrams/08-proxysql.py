"""CH8 7절 ProxySQL이 쿼리 규칙으로 쓰기는 프라이머리, 읽기는 레플리카로 보내는 구조 (light/dark PNG)."""
from _common import diagram


def node(d, x, y, w, h, title, sub, fc):
    P = d.P
    d.box(x, y, w, h, P[fc])
    d.text(x + w / 2, y + h * 0.64, title, size=10, weight="bold")
    d.text(x + w / 2, y + h * 0.28, sub, size=8.3, color=P["dim"])


def draw(d):
    P = d.P
    node(d, 2, 17, 16, 10, "애플리케이션", "Application", "blue")
    node(d, 30, 15, 18, 14, "ProxySQL", "쿼리 규칙으로 분기", "purple")
    node(d, 72, 30, 24, 10, "MySQL 프라이머리", "hostgroup 10 (쓰기)", "green")
    node(d, 72, 16, 24, 9, "레플리카 1", "hostgroup 20 (읽기)", "gray")
    node(d, 72, 3, 24, 9, "레플리카 2", "hostgroup 20 (읽기)", "gray")

    d.arrow(18, 22, 30, 22)
    d.text(24, 23.8, "모든 쿼리", size=8.4)
    d.arrow(48, 26, 72, 35, color=P["orange"])
    d.text(58, 36.5, "SELECT ... FOR UPDATE\nINSERT/UPDATE/DELETE", size=8.2, color=P["orange"])
    d.arrow(48, 21, 72, 20.5)
    d.text(60, 22.6, "SELECT", size=8.6)
    d.arrow(48, 18, 72, 7.5)
    d.text(57, 11, "SELECT", size=8.6)
    d.arrow(96.5, 30, 96.5, 25, color=P["dim"], lw=1.2, ls="--")
    d.arrow(98.3, 30, 98.3, 12, color=P["dim"], lw=1.2, ls="--")
    d.text(93.6, 27.5, "복제", size=8, color=P["dim"])


diagram("08-proxysql", draw, w=12, h=5.04, xmax=100, ymax=42)
