"""같은 문자를 받은 두 회사: 속은 사람은 양쪽에 있었고, 보안 키가 남아 있던 쪽은 첫 고리에서 멈췄다 (light/dark PNG)."""
from _common import diagram

COLS = ((11.5, 19.5), (34.5, 19.5), (57.5, 18.5), (79.5, 19))
TITLES = ("사람이 한 일", "들어온다", "옮겨 다닌다", "이득을 얻는다")
H = 6.4


def draw(d):
    P, ax = d.P, d.ax
    for (x, w), t in zip(COLS, TITLES):
        d.text(x + w / 2, 21.4, t, size=10.8, weight="bold")

    def lane(y, name, steps):
        cy = y + H / 2
        d.text(5.4, cy, name, size=10.8, weight="bold")
        for i, ((x, w), label) in enumerate(zip(COLS, steps)):
            d.box(x, y, w, H, P["brown"])
            d.text(x + w / 2, cy, label, size=10.2)
            if i:
                px, pw = COLS[i - 1]
                d.arrow(px + pw + 0.3, cy, x - 0.4, cy, color=P["orange"])
        return cy

    lane(12.0, "Twilio", (
        "몇 사람이\n로그인 정보를 적는다",
        "적어 준 정보로\n로그인한다",
        "사내 관리 도구를\n연다",
        "고객 209곳의\n자료를 본다",
    ))
    cy = lane(1.6, "Cloudflare", (
        "세 사람이\n비밀번호를 적는다",
        "맞는 비밀번호로\n로그인을 시도한다",
    ))
    # 첫 고리에서 멈춘다: 다음 칸으로 넘어가지 못한다
    x, w = COLS[1]
    d.arrow(x + w + 0.3, cy, x + w + 3.0, cy, color=P["orange"])
    ax.plot([x + w + 4.0] * 2, [cy - 3.0, cy + 3.0], color=P["accent"], lw=4.0, solid_capstyle="round", zorder=6)
    d.text(x + w + 5.6, cy, "보안 키를 내지 못해\n여기서 멈춘다", size=10.2, ha="left")


diagram("07-two-companies", draw, w=10.6, h=2.35, ymax=23.5)
