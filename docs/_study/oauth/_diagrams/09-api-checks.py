"""CH09 3절 API가 토큰을 받으면 확인할 여섯 가지 (light/dark PNG)."""
from _common import diagram

CHECKS = [
    ("서명", "", "바뀐 글자가\n없는가"),
    ("발급자", "iss", "믿는 곳이\n내주었나"),
    ("대상", "aud", "나에게 쓰라고\n나왔나"),
    ("만료", "exp", "아직 쓸 수\n있는가"),
    ("스코프", "scope", "이 일까지\n허락받았나"),
    ("주인", "sub", "이 사용자의\n자료인가"),
]


def draw(d):
    P = d.P
    w = 13.8
    xs = [2.8 + i * (w + 1.4) for i in range(5)] + [83.0]

    # 무엇을 보고 확인하나
    d.box(xs[0] - 1.3, 17.6, xs[4] + w + 2.6 - xs[0], 21.6, P["chip"])
    d.text((xs[0] + xs[4] + w) / 2, 36.5, "토큰만 보고 확인한다", size=10.5)
    d.box(xs[5] - 1.3, 17.6, w + 2.6, 21.6, P["chip"])
    d.text(xs[5] + w / 2, 36.5, "데이터베이스와 견준다", size=10.5)

    for x, (name, claim, q) in zip(xs, CHECKS):
        d.box(x, 19.4, w, 14.4, P["green"])
        d.text(x + w / 2, 30.8, name, size=12)
        d.text(x + w / 2, 27.6, claim, size=9.8)
        d.text(x + w / 2, 23.0, q, size=9.8)

    # 어긋났을 때의 응답
    def exit_box(i, j, label):
        lo, hi = xs[i], xs[j] + w
        for k in range(i, j + 1):
            d.arrow(xs[k] + w / 2, 19.0, xs[k] + w / 2, 9.2, color=P["orange"], lw=1.4)
        d.box(lo, 2.2, hi - lo, 6.6, P["bg"], ec=P["orange"])
        d.text((lo + hi) / 2, 5.5, label, size=10.5)

    exit_box(0, 3, "401  invalid_token")
    exit_box(4, 4, "403\ninsufficient_scope")
    exit_box(5, 5, "403 또는 404")
    d.text(xs[0], 13.6, "어긋나면", size=9.8, color=P["orange"], ha="left")


diagram("09-api-checks", draw, w=11, h=4.5, ymax=41)
