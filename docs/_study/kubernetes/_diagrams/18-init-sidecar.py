"""18장 3절: 초기화 컨테이너, 사이드카, 앱 컨테이너가 도는 때 (light/dark PNG)."""
from _common import diagram

# 이름, 갈래, 시작, 끝, 색
ROWS = [
    ("first", "초기화 컨테이너", 20, 38, "purple", "한 번 돌고 끝난다"),
    ("notice", "사이드카", 38, 95, "green", "5초마다 알림을 새로 적는다"),
    ("web", "앱 컨테이너", 43, 86, "blue", "요청에 답한다"),
]


def draw(d):
    P = d.P
    for i, (name, kind, a, b, color, what) in enumerate(ROWS):
        y = 24 - i * 9
        d.text(8.5, y + 3.9, name, size=11.5)
        d.text(8.5, y + 1.2, kind, size=9, color=P["dim"])
        d.box(a, y, b - a, 5.2, P[color])
        d.text((a + b) / 2, y + 2.6, what, size=10)
    for x, label in ((80, "지우라고 한다"),):
        d.ax.plot([x, x], [4.6, 31.6], color=P["orange"], lw=1.6, ls=(0, (4, 3)), zorder=6)
        d.text(x, 33, label, size=9.5, color=P["orange"])
    d.arrow(20, 2.6, 97, 2.6, color=P["dim"], lw=1.3)
    d.text(16.5, 2.6, "시간", size=9.5, color=P["dim"])


diagram("18-init-sidecar", draw, w=11, h=4, ymax=35)
