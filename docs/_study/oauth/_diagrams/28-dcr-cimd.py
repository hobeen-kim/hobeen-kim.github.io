"""CH28 3절 앱이 찾아가 등록하는 DCR과 인가 서버가 앱의 문서를 읽어 가는 CIMD (light/dark PNG)."""
from _common import diagram

WHO = ("민지", "준호", "소라")


def draw(d):
    P = d.P

    def apps(x):
        for i, who in enumerate(WHO):
            y = 27.6 - i * 11.4
            d.box(x + 2, y, 12.5, 8, P["blue"])
            d.text(x + 8.2, y + 4, f"AI 비서\n({who})", size=9.6)

    # 왼쪽: 설치된 곳마다 등록해서 이름이 쌓인다
    d.box(1.5, 1.5, 47, 42.5, P["chip"])
    d.text(25, 41, "앱이 찾아가 등록한다 (DCR)", size=11)
    apps(1.5)
    d.box(28, 3.4, 18.5, 34, P["purple"])
    d.text(37.2, 34.4, "인가 서버의 앱 목록", size=9.6)
    for i, cid in enumerate(("edc6972c-…", "b56f2a77-…", "883c1264-…")):
        y = 24.6 - i * 9.6
        d.box(29.6, y, 15.3, 7.2, P["bg"], ec=P["orange"])
        d.text(37.2, y + 3.6, f"AI 비서\n{cid}", size=9)
        d.arrow(16.6, 31.6 - i * 11.4, 29, y + 3.6)
    d.text(22.4, 34.6, "등록 요청", size=9, color=P["dim"])

    # 오른쪽: 앱의 주소가 곧 이름이고, 인가 서버가 문서를 읽는다
    d.box(51.5, 1.5, 47, 42.5, P["chip"])
    d.text(75, 41, "인가 서버가 문서를 읽어 간다 (CIMD)", size=11)
    apps(51.5)
    d.box(78, 3.4, 18.5, 14.4, P["purple"])
    d.text(87.2, 10.6, "인가 서버\n(목록에 쌓지 않는다)", size=9.4)
    d.box(78, 26.6, 18.5, 10.8, P["bg"], ec=P["accent"])
    d.text(87.2, 32, "assistant.example에\n올려 둔 앱의 소개", size=9.4)
    d.arrow(87.2, 18.4, 87.2, 26, color=P["violet"])
    d.text(91.6, 22.2, "읽는다", size=9, color=P["dim"])
    for i in range(3):
        d.arrow(66.6, 31.6 - i * 11.4, 77.6, 14.4 - i * 3.6)
    d.text(74.2, 27.2, "client_id =\n앱의 주소", size=9, color=P["dim"])


diagram("28-dcr-cimd", draw, w=10.5, h=4.7, ymax=45.5)
