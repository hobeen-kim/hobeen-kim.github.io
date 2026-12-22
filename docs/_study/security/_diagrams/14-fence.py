"""역할을 나누고 울타리를 두른 뒤: 같은 토큰이 새도 배포 역할에서 멈춘다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 울타리(SCP)가 걸린 운영 계정
    d.box(27, 2.4, 71, 33.2, P["bg"], ec=P["accent"], lw=2.4)
    d.text(62.5, 33.0, "운영 계정 (울타리: 새 역할은 farm-infra가 만든다)", size=10.8, weight="bold")
    # 관리 계정
    d.box(2, 2.4, 20, 9.6, P["chip"])
    d.text(12, 7.2, "관리 계정\n(울타리 밖. 서비스를\n두지 않는다)", size=9.8)
    # 공격자가 쥔 것
    d.box(2, 20.4, 20, 7.6, P["brown"])
    d.text(12, 24.2, "새어 나간 토큰", size=10.4)
    # 배포 역할
    d.box(32, 20.4, 23, 7.6, P["purple"])
    d.text(43.5, 24.2, "farm-deploy\n(이미지 올리기)", size=10.4)
    d.arrow(22.4, 24.2, 31.6, 24.2, color=P["orange"])
    # 할 수 있는 일
    d.box(72, 20.4, 22, 7.6, P["green"])
    d.text(83, 24.2, "farm-api의\n이미지 저장소", size=10.4)
    d.arrow(55.4, 24.2, 71.6, 24.2, color=P["orange"])
    d.text(63.4, 26.4, "이것만 된다", size=9.8)
    # 막힌 길
    d.box(72, 5.6, 22, 7.6, P["gray"])
    d.text(83, 9.4, "새 역할 만들기", size=10.4)
    d.arrow(50.5, 20.0, 60.4, 14.2, color=P["orange"], ls="--")
    d.text(62.2, 13.0, "x", size=15, color=P["orange"], weight="bold")
    # 인프라 역할
    d.box(32, 5.6, 23, 7.6, P["purple"])
    d.text(43.5, 9.4, "farm-infra\n(리뷰를 거친 변경)", size=10.4)
    d.arrow(55.4, 9.0, 71.6, 9.0)


diagram("14-fence", draw, w=10.2, h=3.8, ymax=38)
