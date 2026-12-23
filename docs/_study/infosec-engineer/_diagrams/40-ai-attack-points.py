"""CH40 1절 모델을 가르칠 때와 쓸 때, 공격이 건드리는 세 자리 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 46
W, H = 22, 8.4


def draw(d):
    P = d.P
    # 배울 때와 쓸 때
    d.ax.plot([35, 35], [2.5, 43.5], color=P["edge"], lw=1.2, ls=(0, (4, 4)), zorder=1)
    d.text(15, 43.2, "가르칠 때", size=SIZE, color=P["dim"])
    d.text(68, 43.2, "쓸 때", size=SIZE, color=P["dim"])

    d.box(3, 20, W, H, P["green"])
    d.text(14, 24.2, "학습 자료\n(사진과 이름표)", size=SIZE)
    d.box(41, 20, W, H, P["blue"])
    d.text(52, 24.2, "모델", size=SIZE + 1, weight="bold")
    d.box(41, 32.4, W, H, P["gray"])
    d.text(52, 36.6, "입력\n(새로 찍은 사진)", size=SIZE)
    d.box(75, 20, W, H, P["gray"])
    d.text(86, 24.2, "답\n(건강 97%)", size=SIZE)
    d.arrow(25.4, 24.2, 40.6, 24.2)
    d.text(30.4, 26.4, "배운다", size=SIZE - 1.5, color=P["dim"])
    d.arrow(52, 32.0, 52, 28.8)
    d.arrow(63.4, 24.2, 74.6, 24.2)

    # 공격 셋
    d.box(3, 3.6, W, H, P["brown"])
    d.text(14, 7.8, "데이터 중독\n자료에 거짓을 섞는다", size=SIZE - 0.5)
    d.arrow(14, 12.4, 14, 19.6, color=P["orange"])
    d.box(75, 32.4, W, H, P["brown"])
    d.text(86, 36.6, "회피\n입력을 조금 비튼다", size=SIZE - 0.5)
    d.arrow(74.6, 36.6, 63.4, 36.6, color=P["orange"])
    d.box(75, 3.6, W, H, P["brown"])
    d.text(86, 7.8, "모델 추출, 역추론\n답을 모아 되짚는다", size=SIZE - 0.5)
    d.arrow(86, 12.4, 86, 19.6, color=P["orange"])


diagram("40-ai-attack-points", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
