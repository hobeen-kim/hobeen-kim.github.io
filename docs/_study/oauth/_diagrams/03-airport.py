"""CH03 3절 공항과 새싹농장에서 인증과 인가가 놓인 자리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    top, bottom, h = 23.6, 7.2, 8.2

    # 두 검문을 세로로 묶는 기둥
    for x, title, color in ((28, "인증: 누구인가", "purple"), (56, "인가: 해도 되는가", "green")):
        d.box(x, 1.4, 24, 37.6, P[color])
        d.text(x + 12, 36.0, title, size=11.5)

    def lane(y, name, start, first, second, end, fail1, fail2):
        cy = y + h / 2
        d.text(4.4, cy, name, size=10.5, color=P["dim"])
        d.box(9, y, 13.5, h, P["gray"])
        d.text(15.75, cy, start, size=10)
        for x, label, fail in ((30, first, fail1), (58, second, fail2)):
            d.box(x, y, 20, h, P["bg"])
            d.text(x + 10, cy, label, size=10)
            d.text(x + 10, y - 2.4, fail, size=9.8, color=P["orange"])
        d.box(86, y, 12, h, P["gray"])
        d.text(92, cy, end, size=10)
        for x1, x2 in ((22.8, 29.7), (50.3, 57.7), (78.3, 85.7)):
            d.arrow(x1, cy, x2, cy)

    lane(top, "공항", "민지", "출발장 입구\n(신분증과 얼굴)", "탑승구\n(탑승권)", "비행기",
         "막힘: 신분증이 없다", "막힘: 다른 비행기의 표다")
    lane(bottom, "새싹\n농장", "준호의\n요청", "로그인한\n사람인가", "작업자가\n해도 되는 일인가", "처리",
         "막힘: 401", "막힘: 403")


diagram("03-airport", draw, w=10.5, h=4.2, ymax=40)
