"""45장 1, 2절: 컨테이너의 0번은 노드의 0번이라 노드의 파일을 지우고, 10001번으로 띄우면 막힌다 (light/dark PNG)."""
from _common import diagram


def panel(d, x, pod, number, result, ok):
    P = d.P
    d.box(x, 1.5, 46, 28, P["chip"])
    d.text(x + 2.5, 26.6, "노드 saessak-worker", size=10.5, ha="left")
    d.box(x + 3, 10.5, 15.5, 12.5, P["blue"])
    d.text(x + 10.75, 19, pod, size=10.5)
    d.text(x + 10.75, 14.4, f"사용자 {number}번", size=10.5)
    d.box(x + 28.5, 10.5, 14.5, 12.5, P["brown"])
    d.text(x + 35.75, 19, "/var/log/farm", size=10)
    d.text(x + 35.75, 14.4, "주인 0번", size=10.5)
    c = P["orange"] if ok else P["edge"]
    d.arrow(x + 18.9, 16.75, x + 28.1, 16.75, color=c, ls="-" if ok else "--")
    d.text(x + 23.5, 19.6, result, size=10, color=P["orange"] if ok else P["dim"])
    d.text(x + 23, 5.6, "커널에게는 같은 사용자" if ok else "커널에게는 남", size=10, color=P["dim"])


def draw(d):
    panel(d, 1.5, "log-cleaner", "0", "지워진다", True)
    panel(d, 52.5, "log-cleaner", "10001", "거절", False)
    d.arrow(48, 16.75, 52, 16.75)


diagram("45-same-number", draw, w=11, h=3.4, ymax=31)
