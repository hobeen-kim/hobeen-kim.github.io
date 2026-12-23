"""CH26 2절 윈도우 실행 파일(PE)의 구조 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X, W = 25, 25
ROWS = [
    ("MZ", "gray", 4.6, "윈도우 실행 파일이 시작하는 두 글자"),
    ("PE 서명과 헤더", "gray", 6.4, "어떤 CPU용인지, 만든 때, 시작 주소"),
    ("섹션 표", "gray", 4.6, "섹션의 이름과 크기와 자리"),
    (".text", "purple", 7.0, "실행할 코드"),
    (".rdata", "green", 5.6, "읽기만 하는 자료"),
    (".data", "green", 5.6, "실행하면서 바뀌는 값"),
    (".idata", "blue", 5.6, "다른 파일에서 가져오는 함수의 목록"),
    (".rsrc", "green", 5.6, "아이콘, 그림, 창에 띄울 글"),
]


def draw(d):
    P = d.P
    y = 46.2
    mid = {}
    for name, color, h, note in ROWS:
        y -= h
        hot = name in (".text", ".idata")
        d.ax.add_patch(Rectangle(
            (X, y), W, h, facecolor=P[color], edgecolor=P["accent" if hot else "edge"],
            lw=2.4 if hot else 1.2, zorder=4 if hot else 3))
        d.text(X + W / 2, y + h / 2, name, size=11.5)
        d.text(X + W + 3, y + h / 2, note, size=11, ha="left", color=P["text"])
        mid[name] = y + h / 2
    # 헤더가 가리키는 두 자리
    d.path([(X, mid["PE 서명과 헤더"] + 1.2), (14, mid["PE 서명과 헤더"] + 1.2), (14, mid[".text"]), (X, mid[".text"])])
    d.text(13, (mid["PE 서명과 헤더"] + mid[".text"]) / 2 + 1, "시작 주소", size=10, color=P["dim"], ha="right")
    d.path([(X, mid["PE 서명과 헤더"] - 1.2), (19, mid["PE 서명과 헤더"] - 1.2), (19, mid[".idata"]), (X, mid[".idata"])],
           color=P["violet"])
    d.text(18, mid[".data"], "가져오기 표", size=10, color=P["dim"], ha="right")


diagram("26-pe-layout", draw, w=10, h=4.6, ymax=47.4)
