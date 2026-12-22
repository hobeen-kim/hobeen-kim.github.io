"""CH13 4절 state, PKCE, nonce가 출발해서 확인되는 자리 (light/dark PNG)."""
from _common import diagram

STOPS = [(26, "인가 요청"), (46, "돌아오는 주소"), (66, "토큰 요청"), (86, "ID 토큰")]
ROWS = [
    ("state", 1, "state", "같은 값", "앱이 확인"),
    ("PKCE", 2, "code_challenge", "code_verifier", "인가 서버가 확인"),
    ("nonce", 3, "nonce", "같은 값", "앱이 확인"),
]


def draw(d):
    P = d.P
    for x, name in STOPS:
        d.box(x - 8, 35.4, 16, 5.4, P["chip"])
        d.text(x, 38.1, name, size=10.8)
        d.ax.plot([x, x], [2.2, 35.0], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
    for a, b in zip(STOPS, STOPS[1:]):
        d.arrow(a[0] + 8.4, 38.1, b[0] - 8.4, 38.1, color=P["edge"], lw=1.4)
    for i, (name, end, sent, back, who) in enumerate(ROWS):
        y = 27.6 - i * 10.6
        color = P["purple"] if name == "PKCE" else P["blue"]
        x1, x2 = STOPS[0][0], STOPS[end][0]
        d.text(8, y, name, size=12)
        d.box(x1 - 7.2, y - 2.5, 14.4, 5.0, P["bg"])
        d.text(x1, y, sent, size=9.8)
        d.arrow(x1 + 7.6, y, x2 - 8.2, y)
        d.box(x2 - 7.8, y - 4.3, 15.6, 8.6, color, ec=P["accent"], lw=1.6)
        d.text(x2, y + 1.7, back, size=9.8)
        d.text(x2, y - 1.7, who, size=9.8)


diagram("13-three-values", draw, w=11, h=4.6, ymax=42)
