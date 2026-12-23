"""CH90 2절 새싹농장이 인증을 받기까지의 걸음과, 받은 뒤 3년 동안의 심사 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 41
STEPS = ["관리체계를 세워\n두 달 이상 운영", "신청", "최초심사\n(서면과 현장)", "결함 보완\n(100일 안)", "인증위원회\n심의"]
WIDTHS = [21, 11, 17.5, 16, 15.5]
YEARS = [("첫해", "사후심사"), ("둘째 해", "사후심사"), ("셋째 해", "갱신심사")]


def draw(d):
    P, ax = d.P, d.ax
    x, y, h, gap = 0.8, 27.6, 9.0, 4.2
    d.text(0.8, 39.0, "인증서를 받기까지", size=SIZE, color=P["dim"], ha="left")
    for i, (label, w) in enumerate(zip(STEPS, WIDTHS)):
        d.box(x, y, w, h, P["purple" if i in (2, 4) else "gray"])
        d.text(x + w / 2, y + h / 2, label, size=SIZE)
        if i < len(STEPS) - 1:
            d.arrow(x + w + 0.4, y + h / 2, x + w + gap - 0.4, y + h / 2)
        x += w + gap

    x1, x2, by, bh = 7.6, 92.0, 7.6, 7.6
    w = (x2 - x1) / 3
    d.text(0.8, 23.4, "받은 뒤 3년", size=SIZE, color=P["dim"], ha="left")
    for i, (year, exam) in enumerate(YEARS):
        d.box(x1 + w * i + 0.3, by, w - 0.6, bh, P["blue"], r=0.015)
        cx = x1 + w * (i + 0.5) - (2.0 if i == 2 else 0)
        d.text(cx, by + bh / 2, f"{year}\n{exam}", size=SIZE)
    for px, day, what in ((x1, "2027-09-01", "인증서를 받음"), (x2, "2030-08-31", "유효기간 끝")):
        ax.plot([px, px], [by - 0.8, by + bh + 0.8], color=P["accent"], lw=2.2, zorder=6)
        d.text(px, by + bh + 4.6, day, size=SIZE)
        d.text(px, by + bh + 2.2, what, size=SIZE, color=P["dim"])
    # 끝나기 석 달 전: 셋째 해의 4분의 3 자리
    px = x1 + w * 2.75
    ax.plot([px, px], [by - 1.6, by + bh], color=P["accent"], lw=2.2, ls=(0, (2, 1.4)), zorder=6)
    d.text(px, 3.0, "2030-05-31까지 갱신심사 신청", size=SIZE, color=P["accent"])


diagram("90-cert-timeline", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
