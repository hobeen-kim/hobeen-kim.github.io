"""35장 3절: ndots 5에서 바깥 이름 하나를 풀 때의 헛걸음 (light/dark PNG)."""
from _common import diagram

ROWS = [("www.kubernetes.io", ".farm.svc.cluster.local"), ("www.kubernetes.io", ".svc.cluster.local"),
        ("www.kubernetes.io", ".cluster.local"), ("www.kubernetes.io", "")]


def draw(d):
    P = d.P
    d.box(1, 4, 15, 36, P["blue"])
    d.text(8.5, 22, "farm-api\n파드", size=11)
    d.box(82, 4, 17, 36, P["green"])
    d.text(90.5, 22, "CoreDNS", size=11)
    for i, (name, tail) in enumerate(ROWS):
        y = 35.5 - i * 9.5
        ok = tail == ""
        color = P["accent"] if ok else P["orange"]
        d.arrow(16.6, y, 81.4, y, color=color)
        d.text(18, y + 2.2, f"{i + 1}. {name}{tail}", size=10.2, ha="left")
        d.text(80, y + 2.2, "주소를 얻는다" if ok else "없는 이름", size=10.2, ha="right",
               color=P["accent"] if ok else P["orange"])
        d.text(80, y - 2.2, "A, AAAA 두 번", size=9, ha="right", color=P["dim"])


diagram("35-ndots", draw, w=10.5, h=4.4, ymax=42)
