"""취약점 하나를 받았을 때 며칠 안에 고칠지 고르는 순서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    qx, qw, rx, rw, h = 2, 47, 63, 35, 6.4
    rows = (
        (33.6, "우리가 그것을 쓰나?", "아니오", "할 일이 없다", "gray", None),
        (23.0, "인터넷에 열려 있고\n실제로 악용되고 있나?", "예", "3일 안에 고치고\n이미 들어왔는지도 본다", "chip", "orange"),
        (12.4, "열려 있고, 공격을 자동화할 수 있고,\n뚫리면 완전히 넘어가나?", "예", "3일 안에 고친다", "chip", "orange"),
    )
    for i, (y, q, ans, res, color, edge) in enumerate(rows):
        d.box(qx, y, qw, h, P["purple"])
        d.text(qx + qw / 2, y + h / 2, q, size=10.6)
        d.arrow(qx + qw + 0.5, y + h / 2, rx - 0.5, y + h / 2, color=P["dim"])
        d.text((qx + qw + rx) / 2, y + h / 2 + 1.5, ans, size=10)
        d.box(rx, y, rw, h, P[color], ec=P[edge] if edge else None, lw=2 if edge else 1.4)
        d.text(rx + rw / 2, y + h / 2, res, size=10.6)
        d.arrow(qx + qw / 2, y - 0.3, qx + qw / 2, y - 3.9, color=P["dim"])
        d.text(qx + qw / 2 + 2.0, y - 2.1, "예" if i == 0 else "아니오", size=10, ha="left")
    y = 1.8
    d.box(qx, y, rx + rw - qx, h, P["green"])
    d.text((qx + rx + rw) / 2, y + h / 2, "기한 표에서 칸을 찾고, 같은 칸 안에서는 EPSS가 높은 것부터 고친다", size=10.6)


diagram("11-what-first", draw, w=9.6, h=4.15, ymax=41.5)
