"""CH51 3절 안드로이드가 앱마다 다른 UID로 폴더를 가르는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11
APPS = [
    ("새싹농장 작업 앱", "UID 10187", "example.saessak.work", 8),
    ("은행 앱", "UID 10153", "example.bank.app", 8),
    ("게임", "UID 10190", "example.fun.game", 22),
]


def draw(d):
    P = d.P
    for i, (name, uid, folder, lane) in enumerate(APPS):
        x = 2 + i * 33
        d.box(x, 27, 30, 9, P["gray"])
        d.text(x + 15, 33, name, size=SIZE + 0.5)
        d.text(x + 15, 29.7, uid, size=SIZE)
        d.box(x, 9.4, 30, 8.2, P["green"])
        d.text(x + 15, 15, "/data/data/", size=SIZE - 1)
        d.text(x + 15, 12, folder, size=SIZE)
        d.arrow(x + lane, 26.8, x + lane, 18)
    # 게임이 은행 앱의 폴더를 넘본다
    d.box(49, 20.4, 14.6, 4.2, P["bg"], ec=P["orange"], lw=2)
    d.text(56.3, 22.5, "커널이 거절", size=SIZE)
    d.path([(76, 26.8), (76, 22.5), (64.2, 22.5)], color=P["orange"], ls="--")
    d.box(2, 1, 96, 6, P["chip"], ec=P["accent"], lw=2)
    d.text(50, 4, "리눅스 커널: 폴더마다 주인의 UID만 열어 준다", size=SIZE)


diagram("51-app-sandbox", draw, w=11, h=4.2, ymax=37.6)
