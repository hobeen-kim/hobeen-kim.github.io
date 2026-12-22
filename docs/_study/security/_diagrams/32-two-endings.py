"""같은 길로 들어온 두 결말: 계획이 없던 때는 끝까지 가고, 계획대로 한 때는 둘째 고리에서 멈춘다 (light/dark PNG)."""
from _common import diagram

COLS = ((13.0, 19.4), (35.0, 19.4), (57.0, 18.4), (78.0, 21.0))
TITLES = ("들어온다", "권한을 키운다", "옮겨 다닌다", "이득을 얻는다")
H = 6.6


def draw(d):
    P, ax = d.P, d.ax
    for (x, w), t in zip(COLS, TITLES):
        d.text(x + w / 2, 27.4, t, size=10.8, weight="bold")

    def lane(y, name, steps):
        cy = y + H / 2
        d.text(6.0, cy, name, size=10.8, weight="bold")
        for i, ((x, w), label) in enumerate(zip(COLS, steps)):
            d.box(x, y, w, H, P["brown"])
            d.text(x + w / 2, cy, label, size=10.2)
            if i:
                px, pw = COLS[i - 1]
                d.arrow(px + pw + 0.3, cy, x - 0.4, cy, color=P["orange"])
        return cy

    lane(17.6, "계획이\n없던 때", (
        "남이 띄운 코드를 넣어\nGitHub이 열린다",
        "저장소에 적힌 키로\nAWS 관리자가 된다",
        "운영 DB와\n백업에 닿는다",
        "모든 농장의 기록을 빼내고\n백업까지 지운다",
    ))
    cy = lane(7.0, "계획대로\n한 때", (
        "남이 띄운 코드를 넣어\nGitHub이 열린다",
        "적힌 키가 없어\n배포 역할을 빌리려 한다",
    ))
    # 둘째 고리에서 멈춘다: 거절이 곧 알림이 된다
    x, w = COLS[1]
    d.arrow(x + w + 0.3, cy, x + w + 2.6, cy, color=P["orange"])
    ax.plot([x + w + 3.6] * 2, [cy - 3.1, cy + 3.1], color=P["accent"], lw=4.0, solid_capstyle="round", zorder=6)
    d.box(x + w + 5.2, 7.0, 25.0, H, P["bg"], ec=P["accent"], lw=1.7)
    d.text(x + w + 17.7, cy, "거절된 요청이 알림을 울려\n32분 만에 연결을 끊는다", size=10.2)
    # 막지 못한 것
    d.arrow(22.7, 6.6, 22.7, 4.6, color=P["orange"])
    d.box(13.0, 1.0, 30.4, 3.4, P["bg"], ec=P["orange"], lw=1.5)
    d.text(28.2, 2.7, "저장소 넷의 코드와 시험 자료는 나갔다", size=10.0)


diagram("32-two-endings", draw, w=11.2, h=3.3, ymax=29.4)
