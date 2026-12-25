"""13장 5절: 숲 가장자리에서 올려다본 하늘. GPS만 쓸 때와 다섯 체계를 모두 쓸 때 보이는 위성.

북위 36도, 동경 127.5도에서 2026년 12월 24일 오후 1시 반. 궤도는 CelesTrak의 공개 자료, 쓸 수 있는 위성은 일본 내각부와
유럽 GNSS 서비스 센터의 목록을 따랐다. 숲은 동쪽 8 m 앞에 남북으로 길게 뻗은 높이 15 m의 나무로 보았다(눈높이 1.5 m).
한 줄은 체계(G GPS, R GLONASS, E Galileo, C BeiDou, J QZSS), 방위, 앙각, 보이는지다. 지평선 위 10도 아래는 뺐다.
"""
import numpy as np

from _common import diagram

SATS = """
G,3,66,1 G,128,37,0 R,310,29,1 R,305,25,1 E,254,55,1 R,242,27,1 G,207,77,1 R,35,23,0 G,296,29,1 G,68,42,0
G,222,38,1 E,315,23,1 J,85,75,1 J,181,48,1 J,158,18,0 E,340,68,1 E,58,32,0 C,340,69,1 E,67,18,0 E,121,20,0
C,327,60,1 C,76,57,0 C,266,19,1 C,62,41,0 C,194,16,1 C,134,34,0 G,256,44,1 R,13,54,1 C,14,78,1 G,55,19,0
C,194,48,1 C,150,55,1 C,241,25,1 C,207,43,1 R,77,25,0 J,189,28,1 R,114,50,0 G,133,11,0 C,159,46,1 E,186,32,1
E,270,30,1 J,232,33,1 E,295,41,1
"""


def draw(d):
    P, ax = d.P, d.ax
    sats = [(s, float(a), float(e), v == "1") for s, a, e, v in (row.split(",") for row in SATS.split())]
    fw, fh = d.fig.get_size_inches()
    ky = (fw / 100) / (fh / 50)                                     # 가로 한 칸과 세로 한 칸의 길이를 맞춘다
    R = 20.5

    def at(cx, cy, az, el):
        r = R * (90 - el) / 90
        return cx + r * np.sin(np.radians(az)), cy + ky * r * np.cos(np.radians(az))

    def panel(cx, title, pick):
        cy = 22.3
        t = np.linspace(0, 360, 181)
        ax.fill(*at(cx, cy, t, np.zeros_like(t)), facecolor=P["chip"], edgecolor=P["edge"], lw=1.4, zorder=1)
        for ring in (30, 60):
            ax.plot(*at(cx, cy, t, np.full_like(t, ring)), color=P["edge"], lw=0.8, ls=(0, (3, 3)), zorder=3)
        a = np.linspace(0, 180, 120)
        top = np.degrees(np.arctan(13.5 * np.cos(np.radians(a - 90)) / 8))
        x1, y1 = at(cx, cy, a, np.zeros_like(a))
        x2, y2 = at(cx, cy, a[::-1], top[::-1])
        ax.fill(np.r_[x1, x2], np.r_[y1, y2], facecolor=P["green"], edgecolor=P["edge"], lw=1.2, zorder=2)
        seen = 0
        for s, az, el, vis in sats:
            if s not in pick:
                continue
            seen += vis
            x, y = at(cx, cy, az, el)
            color = P["accent" if s == "G" else "violet"]
            ax.plot([x], [y], marker="o", ms=9.5, mfc=color if vis else P["green"], mec=color if vis else P["dim"], mew=1.5, zorder=5)
        for az, name, dy in ((0, "북", 1.7), (180, "남", -1.7)):
            x, y = at(cx, cy, az, 0)
            d.text(x, y + dy, name, size=11, color=P["dim"])
        for az, name, dx in ((90, "동", 1.6), (270, "서", -1.6)):
            x, y = at(cx, cy, az, 0)
            d.text(x + dx, y, name, size=11, color=P["dim"])
        total = sum(s in pick for s, *_ in sats)
        d.text(cx, 47.6, f"{title}: {total}기 가운데 {seen}기", size=13, weight="bold")
        d.text(cx + R * 0.72, cy - ky * R * 0.08, "숲", size=12.5)

    panel(26, "GPS만", "G")
    panel(74, "다섯 체계 모두", "GRECJ")


diagram("13-forest-sky", draw, w=11, h=5.7)
