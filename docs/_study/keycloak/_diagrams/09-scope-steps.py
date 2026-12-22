"""CH09 1절 스코프를 만들고, 붙이고, 불러야 토큰에 값이 실린다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    cols = [(2, 20, "만든다", "Client scopes"), (28, 20, "붙인다", "farm-web"), (54, 20, "부른다", "scope=openid region"), (80, 18, "토큰", None)]
    for x, w, name, sub in cols:
        d.text(x + w / 2, 47.6, name, size=12)
        if sub:
            d.text(x + w / 2, 44, sub, size=10, color=P["dim"])
    rows = [
        ("profile, email", "Default", "적지 않아도 켜진다", "이름, 이메일"),
        ("region", "Optional", "적었다", "지역 코드"),
        ("fields.read", "Optional", "적지 않았다", None),
        ("kc-admin-api", "붙이지 않았다", None, None),
    ]
    for i, (scope, how, asked, claim) in enumerate(rows):
        y = 33.4 - i * 10.4
        cells = [(scope, "purple"), (how, "blue" if how != "붙이지 않았다" else None), (asked, "blue" if claim else None), (claim, "green")]
        for k, (label, color) in enumerate(cells):
            if label is None:
                break
            x, w = cols[k][0], cols[k][1]
            stop = color is None
            d.box(x, y, w, 7.2, P["bg"] if stop else P[color], ec=P["orange"] if stop else None)
            d.text(x + w / 2, y + 3.6, label, size=10.8, color=P["orange"] if stop else None)
            if k:
                px, pw = cols[k - 1][0], cols[k - 1][1]
                d.arrow(px + pw + 0.5, y + 3.6, x - 0.5, y + 3.6, lw=1.5, color=P["orange"] if stop else None)
            if stop:
                break


diagram("09-scope-steps", draw, w=10, h=5.0, ymax=50)
