"""CH22 3절 파일을 잠갔다 풀어 글자 하나를 흘리는 저장 은닉 채널 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

LETTER = "K"
BITS = f"{ord(LETTER):08b}"
assert BITS == "01001011"


def draw(d):
    P = d.P
    d.box(1.5, 21.5, 26, 9.0, P["brown"])
    d.text(14.5, 26.0, "높은 등급의 프로그램\n(비밀을 읽을 수 있다)", size=11)
    d.box(39.5, 21.5, 21, 9.0, P["green"])
    d.text(50, 26.0, "함께 쓰는\n임시 파일", size=11)
    d.box(72.5, 21.5, 26, 9.0, P["gray"])
    d.text(85.5, 26.0, "낮은 등급의 프로그램\n(비밀을 읽지 못한다)", size=11)
    d.arrow(28, 26.0, 39, 26.0, color=P["orange"])
    d.text(33.5, 28.1, "잠근다, 푼다", size=10.5)
    d.arrow(72, 26.0, 61, 26.0, color=P["orange"])
    d.text(66.5, 28.1, "잠겼나 본다", size=10.5)

    left, step, y, h = 17.0, 8.6, 8.4, 5.4
    d.text(left - 2, 16.4, "시각(초)", size=10.5, color=P["dim"], ha="right")
    d.text(left - 2, y + h / 2, "파일", size=11, ha="right")
    d.text(left - 2, 3.6, "받은 비트", size=11, ha="right")
    for i, b in enumerate(BITS):
        x, locked = left + i * step, b == "1"
        d.text(x + step / 2, 16.4, str(i + 1), size=10.5, color=P["dim"])
        d.ax.add_patch(Rectangle((x, y), step, h, facecolor=P["brown"] if locked else P["chip"],
                                 edgecolor=P["orange"] if locked else P["edge"], lw=1.6 if locked else 1.0,
                                 zorder=4 if locked else 3))
        d.text(x + step / 2, y + h / 2, "잠김" if locked else "풀림", size=11)
        d.text(x + step / 2, 3.6, b, size=13, weight="bold")
    d.text(left + 8 * step + 5.6, 3.6, f"= {LETTER}", size=13, weight="bold", color=P["accent"])


diagram("22-covert-channel", draw, w=11, h=3.6, ymax=32)
