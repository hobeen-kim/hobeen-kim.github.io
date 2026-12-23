"""CH81 3절 해시값으로 보이는 무결성과 기록으로 보이는 연계보관성 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 43.0


def draw(d):
    P = d.P
    # 위: 이미지를 뜨는 길과 해시값
    d.box(0.8, 17.6, 98.4, 24.6, P["chip"])
    d.text(2.8, 39.6, "무결성: 해시값이 모두 같다", size=SIZE + 0.5, weight="bold", ha="left", color=P["accent"])
    y, h, w = 28.6, 7.6, 17.0
    xs = [4.0, 29.0, 54.0, 79.0]
    names = [("원본 디스크", "green", None), ("쓰기 방지 장치", "gray", P["accent"]), ("이미지\n(보관용)", "green", None), ("사본\n(분석용)", "green", None)]
    for x, (name, fc, ec) in zip(xs, names):
        d.box(x, y, w, h, P[fc], ec=ec, lw=2.2 if ec else 1.4)
        d.text(x + w / 2, y + h / 2, name, size=SIZE + 0.5)
    for a, b in zip(xs, xs[1:]):
        d.arrow(a + w + 0.2, y + h / 2, b - 0.2, y + h / 2)
    for x, label in ((xs[0], "뜨기 전과 뜬 뒤"), (xs[2], "뜬 직후"), (xs[3], "분석하기 전")):
        d.text(x + w / 2, 25.6, label, size=SIZE - 0.5, color=P["dim"])
        d.box(x + 0.6, 19.4, w - 1.2, 4.2, P["bg"])
        d.text(x + w / 2, 21.5, "e791…32ca", size=SIZE)
    # 아래: 누가 가지고 있었는지의 기록
    d.box(0.8, 0.8, 98.4, 15.2, P["chip"])
    d.text(2.8, 13.4, "연계보관성: 누가 언제 다뤘는지가 끊기지 않는다", size=SIZE + 0.5, weight="bold", ha="left", color=P["accent"])
    steps = ["획득", "이송", "보관", "분석", "제출"]
    sw, gap = 13.6, 6.0
    for i, s in enumerate(steps):
        x = 4.0 + i * (sw + gap)
        d.box(x, 3.0, sw, 6.4, P["gray"])
        d.text(x + sw / 2, 6.2, s, size=SIZE + 0.5)
        if i:
            d.arrow(x - gap + 0.2, 6.2, x - 0.2, 6.2)


diagram("81-hash-chain", draw, w=11, h=YMAX * 0.115, ymax=YMAX)
