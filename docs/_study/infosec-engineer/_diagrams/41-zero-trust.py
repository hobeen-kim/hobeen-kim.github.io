"""CH41 5절 제로 트러스트의 정책 결정 지점과 정책 집행 지점 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 47


def draw(d):
    P, ax = d.P, d.ax
    # 두 평면
    d.box(1, 20.6, 98, 25.4, P["chip"])
    d.text(2.6, 43.4, "제어 평면", size=SIZE, color=P["dim"], ha="left")
    d.box(1, 1.0, 98, 15.6, P["chip"])
    d.text(2.6, 14.0, "데이터 평면", size=SIZE, color=P["dim"], ha="left")

    # 판단에 쓰는 정보
    for i, name in enumerate(("신원과 권한", "단말의 상태", "위협 정보, 로그")):
        y = 36.6 - i * 6.2
        d.box(5, y, 18, 4.8, P["gray"])
        d.text(14, y + 2.4, name, size=SIZE - 0.5)
        d.arrow(23.4, y + 2.4, 42.6, 33.4 + (1 - i) * 1.6, color=P["dim"], lw=1.4)

    # 정책 결정 지점
    d.box(40, 23.4, 50, 20.8, P["bg"], ec=P["edge"], lw=1.6)
    d.text(65, 41.6, "정책 결정 지점(PDP)", size=SIZE + 0.5, weight="bold")
    d.box(43, 28.6, 18.5, 9.6, P["purple"])
    d.text(52.2, 33.4, "정책 엔진(PE)\n허락할지 판단", size=SIZE)
    d.box(68.5, 28.6, 18.5, 9.6, P["purple"])
    d.text(77.7, 33.4, "정책 관리자(PA)\n열고 끊게 시킴", size=SIZE)
    d.arrow(61.8, 33.4, 68.2, 33.4, color=P["accent"])

    # 데이터가 지나는 길
    d.box(5, 3.6, 18, 8.2, P["gray"])
    d.text(14, 7.7, "직원과 PC", size=SIZE)
    d.box(41, 3.6, 22, 8.2, P["bg"], ec=P["accent"], lw=2.4)
    d.text(52, 7.7, "정책 집행 지점(PEP)\n열고, 지켜보고, 끊음", size=SIZE)
    d.box(78, 3.6, 18, 8.2, P["green"])
    d.text(87, 7.7, "파일 서버", size=SIZE)
    d.arrow(23.4, 7.7, 40.6, 7.7)
    d.arrow(63.4, 7.7, 77.6, 7.7)
    # 집행 지점이 묻고, 결정 지점이 답을 내려보낸다
    d.arrow(46.5, 12.2, 46.5, 23.0)
    d.text(45.0, 18.6, "열어도 되나", size=SIZE - 0.5, color=P["dim"], ha="right")
    d.path([(77.7, 28.2), (77.7, 18.6), (55.5, 18.6), (55.5, 12.4)], color=P["accent"])
    d.text(79.4, 18.6, "열어라, 끊어라", size=SIZE - 0.5, color=P["dim"], ha="left")


diagram("41-zero-trust", draw, w=11, h=YMAX * 0.108, ymax=YMAX)
