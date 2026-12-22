"""개발자가 고른 업체가 다시 고른 업체에서 키가 새어 작업 기록이 나가기까지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    top, h = 22.4, 7.2
    mid = top + h / 2
    for cx, name in ((10.5, "나"), (47, "내가 고른 업체"), (87.5, "내가 고르지 않은 업체")):
        d.text(cx, 33.4, name, size=11.4, weight="bold")
    d.box(1.5, top, 18, h, P["gray"])
    d.text(10.5, mid, "개발자", size=11)
    d.box(37, top, 20, h, P["chip"])
    d.text(47, mid, "Cursor", size=11)
    d.box(77, top, 21, h, P["chip"])
    d.text(87.5, mid, "Fireworks", size=11)
    d.arrow(20, mid, 36.4, mid)
    d.text(28.2, mid + 2.2, "작업 기록을 맡긴다", size=9.8)
    d.arrow(57.6, mid, 76.4, mid)
    d.text(67, mid + 2.2, "저장소의 키를 준다", size=9.8)

    low, lh = 2.6, 7.2
    lmid = low + lh / 2
    d.box(37, low, 20, lh, P["green"])
    d.text(47, lmid, "작업 기록을\n모아 둔 저장소", size=10.6)
    d.box(77, low, 21, lh, P["brown"])
    d.text(87.5, lmid, "공격자", size=11)
    d.arrow(47, top - 0.5, 47, low + lh + 0.6)
    d.text(48.4, 16.1, "쌓아 둔다", size=9.8, ha="left")
    d.arrow(87.5, top - 0.5, 87.5, low + lh + 0.6, color=P["orange"])
    d.text(88.9, 16.1, "키가 샌다", size=9.8, ha="left")
    d.arrow(76.4, lmid, 57.6, lmid, color=P["orange"])
    d.text(67, lmid + 2.2, "그 키로 베껴 간다", size=9.8)


diagram("22-trust-hops", draw, w=10.6, h=3.6, ymax=36)
