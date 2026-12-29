"""24장 4절: 크론잡은 날마다 잡을 만들고, 잡은 성공할 때까지 파드를 만든다 (light/dark PNG)."""
from _common import diagram

JOBS = [
    ("12월 26일의 잡", [("Completed", True)]),
    ("12월 27일의 잡", [("Error", False), ("Completed", True)]),
    ("12월 28일의 잡", [("Completed", True)]),
]


def draw(d):
    P = d.P
    d.box(1.5, 12.5, 23, 13, P["purple"])
    d.text(13, 19, "크론잡 field-stats\n날마다 새벽 세 시", size=11)
    d.text(31.2, 35.6, "때마다 만든다", size=9.5, color=P["accent"])
    d.text(64.5, 35.6, "성공할 때까지 만든다", size=9.5, color=P["accent"])
    for i, (name, pods) in enumerate(JOBS):
        y = 26 - i * 11.6
        d.box(37.5, y, 20, 7.4, P["purple"])
        d.text(47.5, y + 3.7, name, size=10.5)
        d.arrow(25.2, 19 + (1 - i) * 2.5, 36.8, y + 3.7)
        for k, (status, ok) in enumerate(pods):
            x = 71.5 if len(pods) == 1 else 71.5 + k * 14.2
            w = 13 if len(pods) > 1 else 13
            d.box(x, y, w, 7.4, P["blue"], ec=None if ok else P["orange"], lw=1.4 if ok else 2.2)
            d.text(x + w / 2, y + 3.7, f"파드\n{status}", size=9.5)
        d.arrow(58.2, y + 3.7, 70.8, y + 3.7)


diagram("24-cron-job-pod", draw, w=10, h=3.8, ymax=38)
