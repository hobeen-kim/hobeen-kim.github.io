"""CH12 3절 인가 서버가 서명하고 API가 공개 키로 확인하는 과정 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def node(cx, y, label, w=22, ec=None):
        d.box(cx - w / 2, y, w, 5.4, P["bg"], ec=ec)
        d.text(cx, y + 2.7, label, size=10.5)

    # 인가 서버: 서명
    d.box(1.5, 2, 30, 45, P["purple"])
    d.text(16.5, 43.8, "인가 서버", size=12)
    node(16.5, 34.6, "헤더.페이로드")
    d.arrow(16.5, 34.2, 16.5, 25.4)
    d.text(17.8, 29.9, "SHA-256", size=9.8, ha="left")
    node(16.5, 19.6, "해시")
    d.arrow(16.5, 19.2, 16.5, 10.4)
    d.text(17.8, 14.9, "개인 키로 서명", size=9.8, ha="left")
    node(16.5, 4.6, "서명", ec=P["accent"])

    # 건너가는 것
    d.arrow(32.2, 37.3, 47.4, 37.3)
    d.text(39.8, 39.4, "토큰", size=10.5)
    d.arrow(32.2, 29.9, 59.4, 29.9, color=P["violet"], ls="--")
    d.text(39.8, 32.0, "공개 키", size=10.5)
    d.text(39.8, 27.6, "목록에서 kid로\n찾는다", size=9.2, color=P["dim"], va="top")

    # API: 확인
    d.box(48, 2, 50.5, 45, P["green"])
    d.text(73.2, 43.8, "토큰을 받은 API", size=12)
    node(60.5, 34.6, "서명", ec=P["accent"])
    d.arrow(60.5, 34.2, 60.5, 25.4)
    d.text(61.8, 29.9, "공개 키로 푼다", size=9.8, ha="left")
    node(60.5, 19.6, "서명 속의 해시")
    node(86, 34.6, "헤더.페이로드")
    d.arrow(86, 34.2, 86, 25.4)
    d.text(87.3, 29.9, "SHA-256", size=9.8, ha="left")
    node(86, 19.6, "새로 셈한 해시")
    d.arrow(60.5, 19.2, 68, 10.6)
    d.arrow(86, 19.2, 78.5, 10.6)
    node(73.2, 4.6, "두 해시가 같으면 통과", w=30)


diagram("12-sign-verify", draw, w=11, h=5.4, ymax=49)
