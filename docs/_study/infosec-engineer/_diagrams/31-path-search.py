"""CH31 5절 PATH를 앞에서부터 뒤지다 지금 폴더의 ls를 먼저 만나는 모습 (light/dark PNG)."""
from _common import diagram

DIRS = [("점(.)\n/srv/drop", 15), ("/usr/local/sbin", 16.5), ("/usr/local/bin", 16), ("/usr/sbin", 12), ("/usr/bin", 12)]


def draw(d):
    P = d.P
    d.box(1, 18, 11.5, 9, P["gray"])
    d.text(6.75, 22.5, "root의 셸\nls", size=11.5)
    gap = 2.6
    x = 17
    mids = []
    d.arrow(12.8, 22.5, 16.7, 22.5, color=P["orange"])
    for i, (name, w) in enumerate(DIRS):
        first = i == 0
        d.box(x, 18, w, 9, P["blue"] if first else P["chip"], ec=P["orange"] if first else None,
              lw=2.4 if first else 1.2)
        d.text(x + w / 2, 22.5, name, size=11.5, color=P["text"] if first else P["dim"])
        d.text(x + w / 2, 29.4, str(i + 1), size=11, color=P["dim"])
        mids.append(x + w / 2)
        if i < len(DIRS) - 1:
            d.arrow(x + w + 0.2, 22.5, x + w + gap - 0.2, 22.5, color=P["edge"], lw=1.2, ls="--")
        x += w + gap

    d.box(mids[0] - 7.5, 2.4, 15, 7.6, P["brown"], ec=P["orange"], lw=2.2)
    d.text(mids[0], 6.2, "준호의 ls", size=11.5)
    d.arrow(mids[0], 17.7, mids[0], 10.3, color=P["orange"])
    d.text(mids[0] + 1.6, 14, "여기서 찾아 실행", size=10.5, color=P["orange"], ha="left")

    d.box(mids[-1] - 6, 2.4, 12, 7.6, P["gray"])
    d.text(mids[-1], 6.2, "진짜 ls", size=11.5)
    d.arrow(mids[-1], 17.7, mids[-1], 10.3, color=P["edge"], lw=1.2, ls="--")
    d.text(mids[-1] - 1.6, 14, "여기까지 오지 않는다", size=10.5, color=P["dim"], ha="right")


diagram("31-path-search", draw, w=11.5, h=3.7, ymax=32)
