"""CH36 4절 바깥에서 두드리는 점검과 안에서 읽는 점검이 보는 곳 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 44


def draw(d):
    P = d.P
    d.box(1, 21.5, 25, 13, P["gray"], ec=P["accent"], lw=2.2)
    d.text(13.5, 30.2, "네트워크 기반 도구", size=SIZE, weight="bold")
    d.text(13.5, 26.0, "Nessus, OpenVAS, Nikto", size=SIZE - 1.5, color=P["dim"])

    d.box(50, 1.5, 49, 41, P["chip"])
    d.text(74.5, 39.8, "점검할 서버", size=SIZE, color=P["dim"])
    d.box(52, 21.5, 16, 13, P["blue"])
    d.text(60, 28, "열린 포트와\n서비스의 대답", size=SIZE - 1)
    d.box(74, 21.5, 23, 13, P["green"])
    d.text(85.5, 28, "설정 파일, 권한,\n설치된 패키지", size=SIZE - 1)
    d.box(74, 4.0, 23, 10.5, P["gray"], ec=P["accent"], lw=2.2)
    d.text(85.5, 11.2, "호스트 기반 도구", size=SIZE, weight="bold")
    d.text(85.5, 7.2, "COPS, Lynis", size=SIZE - 1.5, color=P["dim"])

    d.arrow(26.6, 30.6, 51.4, 30.6)
    d.text(38.4, 33.0, "두드리고", size=SIZE - 1.5, color=P["accent"])
    d.arrow(51.4, 25.4, 26.6, 25.4, ls="--")
    d.text(38.4, 27.6, "대답을 본다", size=SIZE - 1.5, color=P["accent"])
    d.arrow(85.5, 15.0, 85.5, 21.0)
    d.text(87.2, 17.9, "직접 읽는다", size=SIZE - 1.5, color=P["accent"], ha="left")
    d.path([(13.5, 21.0), (13.5, 18.0), (71.0, 18.0), (71.0, 28.0), (73.6, 28.0)], color=P["violet"])
    d.text(31.5, 15.6, "서버의 계정을 주면 안까지 읽는다(인증 점검)", size=SIZE - 1.5, color=P["violet"])


diagram("36-scan-views", draw, w=11, h=4.8, ymax=YMAX)
