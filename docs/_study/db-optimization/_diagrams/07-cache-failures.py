"""CH7 3절 캐시 관통, 캐시 스탬피드, 캐시 눈사태 비교 (light/dark PNG)."""
from _common import diagram

PANELS = [
    ("캐시 관통", "없는 키를 계속 조회",
     "GET product:-1\n(DB에도 없는 id)", "미스\n(애초에 값이 없음)", "없음\n캐시에 남는 것도 없음",
     "막는 법: 빈 값도 짧게 캐시, 블룸 필터"),
    ("캐시 스탬피드", "인기 키 하나가 만료",
     "GET hot_key\n×1000 동시", "미스\n(TTL 만료 순간)", "같은 쿼리\n1000개 동시",
     "막는 법: 락, 확률적 조기 갱신"),
    ("캐시 눈사태", "많은 키가 한꺼번에 사라짐",
     "GET 여러 키\n×수만", "미스\n(동시 만료 또는 서버 장애)", "모든 쿼리가\n한꺼번에 몰림",
     "막는 법: TTL 지터, 캐시 이중화"),
]


def draw(d):
    P = d.P
    for i, (name, sub, req, cache, db, fix) in enumerate(PANELS):
        x0 = 1 + i * 33.3
        cx = x0 + 14
        d.text(cx, 50.5, name, size=10.8, weight="bold", color=P["orange"])
        d.text(cx, 47, sub, size=8.8, color=P["dim"])
        d.box(x0 + 2, 36, 24, 7.5, P["blue"])
        d.text(cx, 39.75, req, size=8.8)
        d.box(x0 + 2, 22, 24, 7.5, P["brown"])
        d.text(cx, 25.75, cache, size=8.8)
        d.box(x0 + 2, 8, 24, 7.5, P["green"], ec=P["orange"], lw=1.8)
        d.text(cx, 11.75, db, size=8.8, color=P["orange"])
        d.arrow(cx, 36, cx, 29.5)
        d.arrow(cx, 22, cx, 15.5, color=P["orange"], lw=2.4 if i else 1.8)
        d.text(cx, 3.2, fix, size=8.4, color=P["accent"])
        if i == 0:
            d.arrow(x0 + 26.3, 11.75, x0 + 26.3, 39.75, color=P["violet"], rad=0.35, ls="--", lw=1.4)
            d.text(x0 + 29.4, 25.75, "매번\n반복", size=8.2, color=P["violet"])
        if i < 2:
            d.ax.plot([x0 + 32.6, x0 + 32.6], [1, 52], color=P["edge"], lw=0.6, zorder=1)


diagram("07-cache-failures", draw, w=13, h=7.0, xmax=100, ymax=54)
