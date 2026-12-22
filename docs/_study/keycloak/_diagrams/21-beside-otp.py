"""CH21 5절 사번을 OTP 옆에 Alternative로 두면 OTP를 건너뛰는 길이 생기는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax

    def step(x, y, w, title, requirement, color):
        d.box(x, y - 3.4, w, 6.8, P[color])
        d.text(x + w / 2, y + (1.3 if requirement else 0), title, size=10.4)
        if requirement:
            d.text(x + w / 2, y - 1.6, requirement, size=9, color=P["dim"])

    # 위: 나란히 놓았다
    d.text(1.5, 41.5, "OTP 옆에 Alternative로 놓으면", size=10.8, ha="left")
    step(2, 29, 17, "비밀번호", None, "purple")
    d.box(29, 19.2, 31, 19.6, "none", lw=1.2)
    ax.patches[-1].set_linestyle((0, (4, 3)))
    step(33, 33.6, 23, "OTP Form", "Alternative", "purple")
    step(33, 24.4, 23, "사번 확인", "Alternative", "blue")
    step(78, 29, 20, "로그인 끝", None, "gray")
    d.arrow(19.8, 30, 32.4, 33.6, color=P["edge"])
    d.arrow(19.8, 28, 32.4, 24.4, color=P["orange"], lw=2.4)
    d.arrow(56.8, 33.6, 77.4, 30, color=P["edge"])
    d.arrow(56.8, 24.4, 77.4, 28, color=P["orange"], lw=2.4)
    d.text(67.5, 21.6, "명찰의 번호만으로 통과", size=9.8, color=P["orange"])

    ax.plot([1, 99], [15.6, 15.6], color=P["edge"], lw=1.0, ls=":")

    # 아래: 차례로 놓았다
    d.text(1.5, 12.6, "따로 Required로 놓으면", size=10.8, ha="left")
    step(2, 5, 17, "비밀번호", None, "purple")
    step(27, 5, 20, "OTP Form", None, "purple")
    step(55, 5, 15, "사번 확인", None, "blue")
    step(78, 5, 20, "로그인 끝", None, "gray")
    for a, b in ((19.8, 26.4), (47.8, 54.4), (70.8, 77.4)):
        d.arrow(a, 5, b, 5)


diagram("21-beside-otp", draw, w=10.5, h=4.5, ymax=44)
