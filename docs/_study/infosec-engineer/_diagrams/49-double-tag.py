"""CH49 3절 이중 태깅. 첫 스위치가 바깥 태그를 떼면 안쪽 태그가 드러난다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def frame(cx, y, tags):
        """tags: [(글자, 색)]. 뒤에 프레임 몸통을 붙여 가운데를 cx에 맞춘다."""
        w_tag, w_body = 6.4, 7.2
        x = cx - (len(tags) * w_tag + w_body) / 2
        for label, color in tags:
            d.box(x, y, w_tag, 4.6, P["bg"], ec=color, lw=2.0)
            d.text(x + w_tag / 2, y + 2.3, label, size=SIZE, color=color)
            x += w_tag
        d.box(x, y, w_body, 4.6, P["gray"])
        d.text(x + w_body / 2, y + 2.3, "프레임", size=SIZE - 1)

    def node(x, w, title, sub, fc, ec=None):
        d.box(x, 2, w, 9.6, fc, ec=ec, lw=2.0 if ec else 1.4)
        d.text(x + w / 2, 8.6, title, size=SIZE)
        d.text(x + w / 2, 4.9, sub, size=SIZE - 1, color=P["text"])

    node(1, 16, "공격자", "VLAN 1의 포트", P["brown"])
    node(31, 15, "첫 스위치", "바깥 1을 뗀다", P["bg"], P["accent"])
    node(60, 15, "둘째 스위치", "30을 보고 보낸다", P["bg"], P["accent"])
    node(85, 14, "소라의 PC", "VLAN 30", P["gray"])

    d.arrow(17.6, 6.8, 30.4, 6.8, color=P["orange"])
    d.arrow(46.6, 6.8, 59.4, 6.8, color=P["orange"])
    d.arrow(75.6, 6.8, 84.4, 6.8, color=P["orange"])
    d.text(53, 9.4, "트렁크", size=SIZE - 1, color=P["dim"])
    d.text(53, 4.4, "네이티브 1", size=SIZE - 1, color=P["dim"])

    frame(24, 15.6, [("1", P["dim"]), ("30", P["orange"])])
    frame(53, 15.6, [("30", P["orange"])])
    frame(80, 15.6, [])


diagram("49-double-tag", draw, w=10.8, h=2.4, ymax=22)
