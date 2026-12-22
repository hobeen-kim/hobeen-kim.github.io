"""CH26 2절 가짜 주소에서 비밀번호는 넘어가고 Passkey는 멈추는 까닭 (light/dark PNG)."""
from _common import diagram

HEAD = [(17, "연 화면"), (50, "주소를 견주는 쪽"), (86.5, "인가 서버")]


def draw(d):
    P = d.P
    for x, s in HEAD:
        d.text(x, 45.6, s, size=10.5, color=P["dim"])
    rows = [
        (36.4, "가짜 화면에\n비밀번호와 번호", "brown", "민지의 눈\n(알아보지 못했다)", "gray", "통과", "orange"),
        (22.0, "가짜 화면에서\nPasskey", "brown", "브라우저\n(이 주소의 열쇠가 없다)", "chip", None, None),
        (7.6, "진짜 화면에서\nPasskey", "purple", "브라우저\n(주소를 적어 서명을 받는다)", "chip", "통과", "accent"),
    ]
    for y, a, ca, b, cb, c, cc in rows:
        d.box(3, y - 4.8, 28, 9.6, P[ca])
        d.text(17, y, a, size=10.8)
        d.arrow(31.8, y, 36.4, y, color=P[cc] if cc else P["edge"])
        d.box(37, y - 4.8, 28, 9.6, P[cb])
        d.text(51, y, b, size=10.8)
        if c:
            d.arrow(65.8, y, 77.2, y, color=P[cc])
            d.box(78, y - 4.0, 17, 8.0, P["bg"], ec=P[cc], lw=2.0)
            d.text(86.5, y, c, size=11.5, color=P[cc])
        else:
            d.arrow(65.8, y, 71.4, y, color=P["edge"], ls="--", style="-")
            d.text(73.0, y, "x", size=15, color=P["dim"])
            d.text(86.5, y, "아무것도\n오지 않는다", size=10.5, color=P["dim"])


diagram("26-address", draw, w=10, h=4.8, ymax=48)
