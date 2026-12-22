"""CH12 1절 JWT 한 줄을 점에서 자르면 나오는 세 조각 (light/dark PNG)."""
from _common import diagram

PARTS = [
    ("헤더", "eyJhbGciOiJSUzI1NiIs…", "chip",
     '"alg": "RS256"\n"typ": "JWT"\n"kid": "ceFx507Y…"', "JSON이 나온다"),
    ("페이로드", "eyJleHAiOjE3OTc5MDMx…", "chip",
     '"iss": "http://localhost…"\n"aud": ["farm-api", …]\n"sub": "f31b85b0…"\n"exp": 1797903162', "JSON이 나온다"),
    ("서명", "utM6AFvvDc34NKqeN_Zz…", "purple",
     "256바이트", "JSON이 아니다"),
]


def draw(d):
    P = d.P
    w, gap = 30.0, 3.8
    for i, (name, enc, color, dec, kind) in enumerate(PARTS):
        x = 1.2 + i * (w + gap)
        cx = x + w / 2
        d.text(cx, 32.4, name, size=12)
        d.box(x, 24.2, w, 6.0, P[color], ec=P["accent"], lw=1.6)
        d.text(cx, 27.2, enc, size=10.5)
        if i < 2:
            d.ax.plot([x + w + gap / 2], [25.4], marker="o", ms=6, color=P["orange"])
        d.arrow(cx, 23.6, cx, 17.4)
        d.box(x, 1.4, w, 15.4, P[color])
        d.text(cx, 10.4, dec, size=10.5)
        d.text(cx, 3.8, kind, size=9.8)
    d.text(1.2 + w / 2 + 1.2, 20.6, "base64url을 푼다", size=9.8, color=P["dim"], ha="left")


diagram("12-three-parts", draw, w=11, h=3.9, ymax=35)
