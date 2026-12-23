"""CH42 3절 캡슐화: 민지의 요청 85바이트가 프레임이 되기까지. 크기는 본문에서 뜬 패킷과 같다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 48.8
H, STEP = 6.4, 9.6
# 칸마다 (이름, 바이트, 그리는 폭). 폭은 비례가 아니다
CELLS = {"eth": ("이더넷 헤더", 14, 13.5), "ip": ("IP 헤더", 20, 10.5), "tcp": ("TCP 헤더", 32, 11.5),
         "data": ("요청", 85, 15.5), "fcs": ("FCS", 4, 7)}
ORDER = ["eth", "ip", "tcp", "data", "fcs"]
LEFT = 21.5
# (층, PDU, 칸, 새로 붙은 칸)
ROWS = [("응용, 표현, 세션", "데이터", ["data"], []),
        ("전송", "세그먼트", ["tcp", "data"], ["tcp"]),
        ("네트워크", "패킷", ["ip", "tcp", "data"], ["ip"]),
        ("데이터 링크", "프레임", ORDER, ["eth", "fcs"])]


def draw(d):
    P = d.P
    xs, x = {}, LEFT
    for k in ORDER:
        xs[k] = x
        x += CELLS[k][2]
    for r, (layer, pdu, cells, new) in enumerate(ROWS):
        y = YMAX - 8.6 - r * STEP
        d.text(1, y + H / 2, layer, size=11.5, ha="left")
        for k in cells:
            name, size, w = CELLS[k]
            hot = k in new
            d.box(xs[k], y, w, H, P["green" if k == "data" else "blue"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.3, r=0.01)
            d.ax.patches[-1].set_zorder(3 if hot else 2)
            d.text(xs[k] + w / 2, y + H / 2, f"{name}\n{size}", size=10.5)
        total = sum(CELLS[k][1] for k in cells)
        d.text(83, y + H / 2, pdu, size=12, weight="bold", ha="left")
        d.text(99, y + H / 2, f"{total}바이트", size=10.5, color=P["dim"], ha="right")
    y = YMAX - 8.6 - 4 * STEP
    d.text(1, y + H / 2, "물리", size=11.5, ha="left")
    d.box(LEFT, y, x - LEFT, H, P["gray"], r=0.01)
    d.text((LEFT + x) / 2, y + H / 2, "0000 0000  0000 0000  0101 1110  0000 0000  0101 0011 ...", size=10.5)
    d.text(83, y + H / 2, "비트", size=12, weight="bold", ha="left")
    assert [sum(CELLS[k][1] for k in row[2]) for row in ROWS] == [85, 117, 137, 155]


diagram("42-encapsulation", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
