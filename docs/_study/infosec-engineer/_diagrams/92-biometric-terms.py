"""CH92 3절 생체정보, 생체인식정보, 원본정보와 특징정보의 포함 관계 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 41


def draw(d):
    P = d.P
    d.box(1, 1.2, 98, 38.6, P["gray"])
    d.text(4, 36.0, "생체정보", size=SIZE + 1, weight="bold", ha="left")
    d.text(16.5, 35.9, "몸과 행동의 특징을 기술로 처리한 정보", size=SIZE, color=P["dim"], ha="left")
    d.box(4, 9.4, 21, 13.6, P["chip"])
    d.text(14.5, 16.2, "웃는 얼굴을\n찾는 카메라", size=SIZE)

    d.box(29, 3.8, 67.4, 28.4, P["blue"])
    d.text(31.6, 28.4, "생체인식정보", size=SIZE + 1, weight="bold", ha="left")
    d.text(48.4, 28.3, "누구인지 확인하려고 쓰는 것", size=SIZE, color=P["dim"], ha="left")

    d.box(31.6, 7.0, 23.4, 16, P["green"])
    d.text(43.3, 18.0, "원본정보", size=SIZE + 0.5, weight="bold")
    d.text(43.3, 12.2, "지문 그림, 얼굴 사진", size=SIZE - 0.5)

    d.box(71, 7.0, 22.8, 16, P["bg"], ec=P["accent"], lw=2.2)
    d.text(82.4, 19.6, "특징정보", size=SIZE + 0.5, weight="bold")
    d.text(82.4, 15.0, "숫자로 적은 특징", size=SIZE - 0.5)
    d.text(82.4, 10.4, "민감정보", size=SIZE, color=P["accent"], weight="bold")

    d.arrow(55.6, 15.0, 70.4, 15.0)
    d.text(63.0, 18.0, "뽑아낸다", size=SIZE)


diagram("92-biometric-terms", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
