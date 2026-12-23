"""CH60 4절 구역 사이에 허락한 접속. 번호는 5절 정책표의 번호와 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 58
ZONES = [
    (1, 47.0, 98, 9.6, "바깥", "손님, 다른 회사의 서버, 공격자"),
    (1, 23.0, 31, 12.4, "DMZ", "web, mail, ns, ftp"),
    (68, 23.0, 31, 12.4, "사무실", "직원 PC, 소라의 PC"),
    (1, 1.0, 31, 11.4, "농장 현장", "무선 공유기, 센서, 카메라"),
    (68, 1.0, 31, 11.4, "내부 서버망", "dc, db, file, log"),
]


def draw(d):
    P = d.P
    for x, y, w, h, name, inside in ZONES:
        d.box(x, y, w, h, P["chip"])
        d.text(x + w / 2, y + h - 3.4, name, size=SIZE + 0.5, weight="bold")
        d.text(x + w / 2, y + h - 7.2, inside, size=SIZE - 0.5)

    def flow(points, label, lx, ly, ok=True, ha="left"):
        color = P["accent"] if ok else P["orange"]
        if ok:
            d.path(points, color=color, lw=2.2)
        else:                               # 촉까지 점선이 되지 않게 끝 토막만 실선으로 그린다
            (x1, y1), (x2, y2) = points
            d.ax.plot([x1, x2 - 2.2], [y1, y2], color=color, lw=2.2, ls=(0, (4, 3)), zorder=4)
            d.path([(x2 - 2.0, y2), (x2, y2)], color=color, lw=2.2)
        d.text(lx, ly, label, size=SIZE + 0.5, color=color, weight="bold", ha=ha)

    flow([(9, 46.8), (9, 35.7)], "1~4", 10.4, 41.4)
    flow([(23, 35.6), (23, 46.7)], "7, 8", 24.4, 41.4)
    flow([(83.5, 35.6), (83.5, 46.7)], "9", 84.9, 41.4)
    flow([(67.8, 31.4), (32.3, 31.4)], "1, 2, 10, 12", 50, 33.7, ha="center")
    flow([(32.2, 26.4), (50, 26.4), (50, 8.6), (67.7, 8.6)], "5, 6", 51.4, 18.0)
    flow([(83.5, 22.8), (83.5, 12.7)], "11, 12", 84.9, 17.8)
    flow([(16.5, 12.6), (16.5, 22.7)], "1, 2", 17.9, 17.8)
    flow([(32.2, 3.8), (67.7, 3.8)], "13에서 막힘", 41, 6.0, ok=False, ha="center")


diagram("60-zone-flows", draw, w=10.4, h=YMAX * 0.104, ymax=YMAX)
