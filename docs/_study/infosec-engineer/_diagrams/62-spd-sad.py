"""CH62 4절 패킷 하나를 내보낼 때 SPD와 SAD와 IKE가 하는 일 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def node(x, y, w, h, label, color, **kw):
        d.box(x, y, w, h, P[color], **kw)
        d.text(x + w / 2, y + h / 2, label, size=SIZE)

    node(1, 16, 15, 9, "안쪽에서\n나가는 패킷", "gray")
    node(26, 14.5, 19, 12, "SPD\n이 통신을\n어떻게 할까", "green")
    node(26, 33, 19, 7, "그냥 보낸다\n(BYPASS)", "chip")
    node(26, 1, 19, 7, "버린다\n(DISCARD)", "chip")
    node(58, 14.5, 18, 12, "SAD\n맺어 둔 SA가\n있나", "green")
    node(84.5, 16, 14.5, 9, "감싸서\n내보낸다", "blue", ec=P["accent"], lw=2.2)
    node(54, 1, 26, 7, "IKE가 상대와 SA를 맺는다", "purple")

    d.arrow(16.2, 20.5, 25.7, 20.5)
    d.arrow(35.5, 26.8, 35.5, 32.7, color=P["edge"])
    d.arrow(35.5, 14.2, 35.5, 8.3, color=P["edge"])
    d.arrow(45.2, 20.5, 57.7, 20.5)
    d.text(51.4, 24.0, "보호한다\n(PROTECT)", size=SIZE - 0.5)
    d.arrow(76.2, 20.5, 84.2, 20.5)
    d.text(80.2, 22.4, "있음", size=SIZE - 0.5)
    d.arrow(63, 14.2, 63, 8.3)
    d.text(59.4, 11.3, "없음", size=SIZE - 0.5)
    d.arrow(71, 8.3, 71, 14.2)
    d.text(77.6, 11.3, "SA를 적는다", size=SIZE - 0.5)


diagram("62-spd-sad", draw, w=11, h=4.6, ymax=41)
