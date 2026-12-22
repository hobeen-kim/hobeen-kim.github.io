"""CH16 1절 aud가 넓은 토큰과 좁은 토큰이 샜을 때 통하는 곳 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title, aud, opened):
        d.box(x, 1.5, 46, 34, P["chip"])
        d.text(x + 23, 32.4, title, size=11)
        d.box(x + 2, 9.9, 16, 12.6, P["brown"])
        d.text(x + 10, 16.2, f"공격자가 주운\n민지의 토큰\n(aud: {aud})", size=9.4)
        for name, cy in (("새싹농장 API", 25.6), ("계정 관리 API", 16.2), ("알림 API", 6.8)):
            ok = name in opened
            d.box(x + 29, cy - 3.5, 15, 7, P["green"] if ok else P["gray"])
            d.text(x + 36.5, cy + 1.2, name, size=10)
            d.text(x + 36.5, cy - 1.5, "통한다" if ok else "거절한다", size=9, color=P["orange"] if ok else P["text"])
            d.arrow(x + 18.4, 16.2 + (cy - 16.2) * 0.42, x + 28.6, cy, color=P["orange"] if ok else P["edge"],
                    ls="-" if ok else "--")

    panel(1.5, "쓸 곳이 넓은 토큰", "farm-api,\naccount", ("새싹농장 API", "계정 관리 API"))
    panel(52.5, "쓸 곳이 하나인 토큰", "farm-api", ("새싹농장 API",))


diagram("16-audience", draw, w=10.5, h=3.9, ymax=37)
