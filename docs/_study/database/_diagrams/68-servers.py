"""68장 5절: 앱 서버 셋, 프라이머리, 레플리카, 백업을 두는 두 곳과 드나드는 계정 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.ax.set_ylim(2.5, 49)
    for i in range(3):
        y = 31.5 - i * 9.5
        d.box(2, y, 17, 6.6, P["gray"])
        d.text(10.5, y + 3.2, f"앱 서버 {i + 1}\n(풀 둘, 열 개씩)", size=10)
    # 앱에서 나가는 줄 하나로 모으기
    d.ax.plot([19, 24, 24, 19], [34.8, 34.8, 15.8, 15.8], color=P["edge"], lw=1.4, zorder=2)
    d.ax.plot([19, 24], [25.3, 25.3], color=P["edge"], lw=1.4, zorder=2)

    d.box(47, 25.5, 21, 9.5, P["purple"])
    d.text(57.5, 30.2, "프라이머리\n(쓰기는 여기만)", size=10.5)
    d.box(47, 4.5, 21, 9.5, P["purple"])
    d.text(57.5, 9.2, "레플리카\n(읽기 전용)", size=10.5)
    d.box(82, 26.6, 16.5, 7.2, P["brown"])
    d.text(90.2, 30.2, "백업 서버\n(가게 안)", size=10.5)
    d.box(82, 7.2, 16.5, 7.2, P["brown"])
    d.text(90.2, 10.8, "바깥 저장소", size=10.5)

    d.path([(24, 30.2), (47, 30.2)])
    d.text(35.5, 32.9, "주문, 재고, 적립금", size=9.5)
    d.text(35.5, 28.0, "shop_app", size=9, color=P["dim"])
    d.path([(24, 20.5), (30, 20.5), (30, 9.2), (47, 9.2)])
    d.text(38.8, 14.4, "상품 목록,\n지난 주문, 보고서", size=9.5)
    d.arrow(57.5, 25.5, 57.5, 14)
    d.text(59, 19.7, "바이너리 로그", size=9.5, ha="left")
    d.arrow(68, 30.2, 82, 30.2)
    d.text(75, 35.4, "새벽 4시: 전체", size=9.5)
    d.text(75, 32.6, "5분마다: 로그", size=9.5)
    d.arrow(90.2, 26.6, 90.2, 14.4)
    d.text(88.6, 20.5, "한 벌 더", size=9.5, ha="right")

    # 프라이머리에 드나드는 다른 계정
    for x, s, who in ((40, "밤의 프로그램", "shop_batch"), (62, "배포 도구", "shop_deploy")):
        d.box(x, 42.6, 17, 5.0, P["gray"])
        d.text(x + 8.5, 45.0, s, size=10)
    d.path([(52, 42.6), (52, 35)])
    d.text(50.8, 38.8, "shop_batch", size=9, color=P["dim"], ha="right")
    d.path([(65, 42.6), (65, 35)])
    d.text(66.2, 38.8, "shop_deploy", size=9, color=P["dim"], ha="left")


diagram("68-servers", draw, w=10, h=4.65, xmax=100, ymax=49)
