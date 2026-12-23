"""CH80 1절 토요일 새벽의 공격 단계와 알아챈 때. 시각은 79장 3절의 시간표와 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 20.5
STAGES = [("정찰", "02:12", "포트를 두드림"), ("전달", "02:16", "파일을 올림"), ("설치", "02:16", "웹셸이 실행됨"),
          ("명령 제어", "02:23", "웹셸에 명령"), ("목적 달성", "02:26", "주문을 빼냄")]
W, STEP, Y, H = 11.6, 13.2, 5.0, 6.4


def draw(d):
    P = d.P
    mid = Y + H / 2
    for i, (name, clock, what) in enumerate(STAGES):
        x = 1.0 + i * STEP
        last = i == len(STAGES) - 1
        d.box(x, Y, W, H, P["brown"], ec=P["orange"] if last else None, lw=2.2 if last else 1.4)
        d.text(x + W / 2, mid, name, size=SIZE + 0.5, weight="bold")
        d.text(x + W / 2, Y + H + 2.2, clock, size=SIZE, color=P["orange"], weight="bold")
        d.text(x + W / 2, Y - 2.4, what, size=SIZE - 0.5, color=P["dim"])
        if i:
            d.arrow(x - STEP + W + 0.1, mid, x - 0.1, mid, color=P["orange"])
    end = 1.0 + 4 * STEP + W
    d.arrow(end + 0.6, mid, 86.0, mid, color=P["edge"])
    d.text((end + 86.4) / 2, mid + 2.2, "5시간 14분", size=SIZE + 0.5, weight="bold")
    d.box(86.6, Y, 12.4, H, P["bg"], ec=P["accent"], lw=2.2)
    d.text(92.8, mid, "알아챔", size=SIZE + 0.5, weight="bold", color=P["accent"])
    d.text(92.8, Y + H + 2.2, "07:40", size=SIZE, color=P["accent"], weight="bold")
    d.text(92.8, Y - 2.4, "소라가 경보를 봄", size=SIZE - 0.5, color=P["dim"])
    d.ax.plot([1.0, end], [16.0, 16.0], color=P["orange"], lw=1.6)
    d.text((1.0 + end) / 2, 18.0, "14분", size=SIZE + 0.5, weight="bold")


diagram("80-attack-stages", draw, w=11.4, h=YMAX * 0.114, ymax=YMAX)
