"""CH09 3절 aud를 보지 않을 때와 볼 때, 같은 토큰을 낸 두 API의 답 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(y, title, answers):
        d.text(2, y + 21.6, title, size=11.4, ha="left")
        d.box(2, y + 5, 26, 11, P["chip"], ec=P["accent"], lw=1.6)
        d.text(15, y + 10.5, "새싹농장 앱의 토큰\naud: farm-api", size=11)
        for k, (name, ok) in enumerate(answers):
            by = y + 11.6 - k * 11
            d.box(66, by, 32, 8.4, P["green"])
            d.text(82, by + 4.2, name, size=11.4)
            color = P["accent"] if ok else P["orange"]
            d.arrow(28.6, y + 10.5, 65.4, by + 4.2, color=color, ls="-" if ok else "--")
            my = (y + 10.5 + by + 4.2) / 2 + (2.6 if k == 0 else -2.6)
            d.text(48, my, "통과" if ok else "거절", size=11, color=color)

    panel(29, "API가 aud를 보지 않는다", [("새싹농장 API", True), ("알림 서비스", True)])
    d.ax.plot([2, 98], [26.4, 26.4], color=P["edge"], lw=1.0, ls=":")
    panel(1, "API가 aud를 본다", [("새싹농장 API", True), ("알림 서비스", False)])


diagram("09-audience", draw, w=10, h=5.3, ymax=53)
