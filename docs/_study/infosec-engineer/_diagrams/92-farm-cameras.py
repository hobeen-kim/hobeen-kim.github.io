"""CH92 4절 농장 현장의 네 곳과 저마다 걸리는 규칙 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 56


def camera(d, x, y, w, name, addr):
    P = d.P
    d.box(x, y, w, 8.2, P["gray"])
    d.text(x + w / 2, y + 5.7, name, size=SIZE - 0.5)
    d.text(x + w / 2, y + 2.4, addr, size=SIZE - 0.5, color=P["dim"])


def draw(d):
    P = d.P
    # 밭과 옆길
    d.box(1, 41, 98, 14, P["green"])
    d.text(4, 48, "밭과 옆길", size=SIZE + 0.5, weight="bold", ha="left")
    d.box(24, 43.9, 16, 8.2, P["gray"])
    d.text(32, 48, "드론", size=SIZE)
    d.text(44, 50.2, "이동형, 제25조의2", size=SIZE, color=P["accent"], weight="bold", ha="left")
    d.text(44, 45.8, "찍는다고 알리고, 거부하면 찍지 않는다", size=SIZE, ha="left")

    # 손님 주차장
    d.box(1, 1.2, 33, 36.6, P["chip"])
    d.text(17.5, 34.0, "손님 주차장", size=SIZE + 0.5, weight="bold")
    d.text(17.5, 29.8, "누구나 드나든다", size=SIZE)
    camera(d, 3.4, 18.4, 28.2, "카메라", "192.168.40.31")
    d.box(3.4, 11.2, 28.2, 5.4, P["bg"], ec=P["accent"], lw=2)
    d.text(17.5, 13.9, "안내판", size=SIZE)
    d.text(17.5, 7.6, "고정형, 제25조", size=SIZE, color=P["accent"], weight="bold")
    d.text(17.5, 3.8, "여섯 경우에만", size=SIZE)

    # 선별장
    d.box(37, 1.2, 33, 36.6, P["blue"])
    d.text(53.5, 34.0, "선별장", size=SIZE + 0.5, weight="bold")
    d.text(53.5, 29.8, "카드를 가진 직원만", size=SIZE)
    camera(d, 39.4, 18.4, 28.2, "카메라", "192.168.40.32")
    d.text(53.5, 7.6, "제15조", size=SIZE, color=P["accent"], weight="bold")
    d.text(53.5, 3.8, "직원의 동의 같은 근거", size=SIZE)

    # 탈의실
    d.box(73, 1.2, 26, 36.6, P["brown"], ec=P["orange"], lw=1.8)
    d.text(86, 34.0, "손님 탈의실", size=SIZE + 0.5, weight="bold")
    d.text(86, 22.4, "x", size=SIZE + 14, color=P["orange"], weight="bold")
    d.text(86, 7.6, "금지", size=SIZE, color=P["orange"], weight="bold")
    d.text(86, 3.8, "안을 비출 수 없다", size=SIZE)


diagram("92-farm-cameras", draw, w=9.4, h=YMAX * 0.1, ymax=YMAX)
