"""CH64 1절 NAC이 기기를 알아보고 점검해 업무망, 손님망, 격리망으로 나누는 흐름 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 38


def draw(d):
    P = d.P
    # 들어오는 길
    d.box(1, 24, 13, 10, P["gray"])
    d.text(7.5, 29, "망에 붙은\n기기", size=SIZE)
    d.box(23, 24, 20, 10, P["purple"])
    d.text(33, 29, "알아보기\n누구의 어떤 기기인가", size=SIZE)
    d.box(53, 24, 18, 10, P["purple"])
    d.text(62, 29, "상태 점검\n백신, 패치, 설정", size=SIZE)
    d.box(82, 24, 17, 10, P["blue"])
    d.text(90.5, 29, "업무망\n맡은 일만큼만", size=SIZE)
    d.arrow(14.2, 29, 22.8, 29)
    d.arrow(43.2, 29, 52.8, 29)
    d.text(48, 31, "등록됨", size=SIZE - 0.5)
    d.arrow(71.2, 29, 81.8, 29)
    d.text(76.5, 31, "맞음", size=SIZE - 0.5)

    # 갈라지는 길
    d.box(23, 3, 20, 9, P["chip"])
    d.text(33, 7.5, "손님망\n인터넷만 됨", size=SIZE)
    d.box(53, 3, 18, 9, P["bg"], ec=P["accent"], lw=2.0)
    d.text(62, 7.5, "격리망\n패치 서버만 보임", size=SIZE)
    d.arrow(33, 23.8, 33, 12.2, color=P["orange"], lw=2.0)
    d.text(34.2, 18, "등록 안 됨", size=SIZE - 0.5, ha="left")
    d.arrow(57.5, 23.8, 57.5, 12.2, color=P["orange"], lw=2.0)
    d.text(56.4, 18, "모자람", size=SIZE - 0.5, ha="right")
    d.arrow(66.5, 12.2, 66.5, 23.8)
    d.text(67.6, 18, "고치고 다시", size=SIZE - 0.5, ha="left")
    d.path([(90.5, 23.8), (90.5, 7.5), (71.3, 7.5)], color=P["orange"], lw=2.0)
    d.text(81.5, 9.6, "쓰는 동안 나빠지면", size=SIZE - 0.5)


diagram("64-nac-flow", draw, w=11, h=YMAX * 0.108, ymax=YMAX)
