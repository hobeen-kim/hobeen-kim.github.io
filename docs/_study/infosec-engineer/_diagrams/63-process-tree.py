"""CH63 2절 구매 담당의 PC에서 EDR이 이어 보여 주는 프로세스의 부모와 자식 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 36


def draw(d):
    P = d.P
    # PC 한 대
    d.box(1, 1.2, 75, 33.6, P["chip"])
    d.text(3, 32.2, "구매 담당의 PC (pc21, 192.168.30.21)", size=SIZE, color=P["dim"], ha="left")

    # 윗줄: 부모가 자식을 띄운 차례
    d.box(3, 17.6, 15.5, 9.0, P["gray"])
    d.text(10.75, 22.1, "outlook.exe\n메일 프로그램", size=SIZE)
    d.box(28, 17.6, 15.5, 9.0, P["gray"])
    d.text(35.75, 22.1, "winword.exe\n견적서를 엶", size=SIZE)
    d.box(54.5, 17.6, 17, 9.0, P["brown"])
    d.text(63, 22.1, "powershell.exe\n명령 실행기", size=SIZE)
    d.box(85, 17.6, 14, 9.0, P["brown"])
    d.text(92, 22.1, "바깥 서버\n198.51.100.23", size=SIZE)

    d.arrow(18.7, 22.1, 27.8, 22.1)
    d.text(23.2, 24.0, "09:12:03", size=SIZE - 1)
    d.arrow(43.7, 22.1, 54.3, 22.1, color=P["orange"], lw=2.4)
    d.text(49, 24.0, "09:12:41", size=SIZE - 1)
    d.text(49, 28.6, "여기부터 이상하다", size=SIZE, color=P["orange"], weight="bold")
    d.arrow(71.7, 22.1, 84.8, 22.1, color=P["orange"], lw=2.0)
    d.text(80.2, 24.0, "09:12:44", size=SIZE - 1)

    # 아랫줄: 파워셸이 남긴 것
    d.box(35, 3.4, 16.5, 8.0, P["brown"])
    d.text(43.25, 7.4, "updater.exe\n받아 온 파일", size=SIZE)
    d.box(56.5, 3.4, 17, 8.0, P["brown"])
    d.text(65, 7.4, "예약 작업\n로그인할 때 실행", size=SIZE)
    d.path([(58, 17.4), (58, 14.4), (43.25, 14.4), (43.25, 11.6)], color=P["orange"], lw=2.0)
    d.text(50.6, 15.8, "09:12:58", size=SIZE - 1)
    d.arrow(66, 17.6, 66, 11.2, color=P["orange"], lw=2.0)
    d.text(70.4, 14.6, "09:13:10", size=SIZE - 1)


diagram("63-process-tree", draw, w=11, h=YMAX * 0.108, ymax=YMAX)
