"""사고를 연 뒤 처음 한 시간의 순서와 갈림길, 그 아래로 함께 도는 신고 시계 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    y, h = 8.6, 7.2
    mid = y + h / 2

    def step(x, w, label, when, ec=None, fc="bg"):
        d.box(x, y, w, h, P[fc], ec=ec or P["accent"], lw=1.8)
        d.text(x + w / 2, mid, label, size=10.4)
        if when:
            d.text(x + w / 2, y - 1.6, when, size=9.2, color=P["dim"])

    step(1.5, 17.5, "사고로 연다\n정하는 사람 한 명\n따로 둔 통로", "처음 10분")
    step(24.5, 15, "지금도\n나가고 있나?", "다음 10분", ec=P["orange"], fc="brown")
    step(58, 17.5, "자동 삭제를\n멈추고\n사본을 뜬다", "한 시간 안에")
    step(81, 17.5, "열쇠를\n한꺼번에\n끊고 바꾼다", "그날 안에")

    # 갈림길: 나가고 있으면 그 길부터
    ux, uw, uy, uh = 40.5, 15.5, 19.4, 5.2
    d.box(ux, uy, uw, uh, P["bg"], ec=P["orange"], lw=1.8)
    d.text(ux + uw / 2, uy + uh / 2, "그 길만 먼저\n끊는다", size=10.2)
    d.arrow(19.4, mid, 24.1, mid)
    d.arrow(32, y + h + 0.3, 40.1, uy + uh / 2, color=P["orange"], rad=-0.3)
    d.text(29.6, uy + 1.0, "그렇다", size=9.8, color=P["dim"])
    d.arrow(56.4, uy + uh / 2, 66.8, y + h + 0.4, color=P["orange"], rad=-0.3)
    d.arrow(39.9, mid, 57.6, mid)
    d.text(48.6, mid + 1.5, "아니다, 모른다", size=9.8, color=P["dim"])
    d.arrow(75.9, mid, 80.6, mid)

    # 함께 도는 시계
    d.box(1.5, 0.8, 97, 3.6, P["gray"], lw=1.1, r=0.02)
    d.text(50, 2.6, "안 때부터 도는 시계: 24시간 안에 침해사고 신고, 72시간 안에 유출 신고와 이용자에게 알리기", size=10)


diagram("28-first-hour", draw, w=11, h=2.85, ymax=26)
