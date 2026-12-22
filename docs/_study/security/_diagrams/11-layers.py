"""쓰는 것이 놓인 세 층과, 층마다 목록을 뽑는 방법 (light/dark PNG). 개수는 본문에서 세어 본 값이다."""
from _common import diagram


def draw(d):
    P = d.P
    # 바깥 층: 서버와 주소
    d.box(1.5, 1.2, 60, 38.4, P["chip"])
    d.text(31.5, 36.9, "인터넷에서 닿는 서버와 주소", size=11)
    d.box(46.2, 4.0, 13, 7.4, P["brown"], ec=P["orange"], lw=2)
    d.text(52.7, 7.7, "빠뜨린\n서버", size=10.4)
    # 가운데 층: 이미지. 앱이 JDK 위에, JDK가 운영체제 위에 얹힌다
    d.box(4, 4.0, 39.4, 29.8, P["gray"])
    d.text(23.7, 31.2, "컨테이너 이미지", size=11)
    for y, t, color, hot in ((21.6, "우리 앱 (라이브러리 79개)", "blue", False),
                             (13.8, "JDK", "brown", True),
                             (6.0, "운영체제 꾸러미", "bg", False)):
        d.box(6.4, y, 34.6, 6.8, P[color], ec=P["orange"] if hot else None, lw=2 if hot else 1.4)
        d.text(23.7, y + 3.4, t, size=10.6)
    # 오른쪽: 층마다 목록을 뽑는 방법. 선은 그 목록이 닿는 층에서 나온다
    ways = (
        (21.8, 25.0, 41.0, "Gradle의 의존성 목록"),
        (14.0, 17.2, 43.4, "Syft로 이미지를 읽은 목록"),
        (4.5, 7.7, 61.5, "DNS 기록과\n로드밸런서 목록"),
    )
    for y, ly, lx, t in ways:
        d.box(71, y, 27.6, 6.4, P["bg"], ec=P["accent"], lw=1.7)
        d.text(84.8, y + 3.2, t, size=10.4)
        d.ax.plot([lx, 71], [ly, ly], color=P["accent"], lw=1.6, zorder=6)


diagram("11-layers", draw, w=10.2, h=4.1, ymax=41)
