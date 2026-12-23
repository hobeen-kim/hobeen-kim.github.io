"""CH66 3절 FTP 바운스 공격: 공격자가 서버를 시켜 닿지 못하는 곳에 접속하게 한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 13, 23, 11, P["brown"])
    d.text(12.5, 20.4, "공격자", size=11.5)
    d.text(12.5, 16.4, "198.51.100.23", size=10.5)
    d.box(40, 13, 21, 11, P["blue"])
    d.text(50.5, 20.4, "ftp", size=11.5)
    d.text(50.5, 16.4, "192.168.10.40", size=10.5)
    d.box(77, 13, 22, 11, P["green"])
    d.text(88, 20.4, "db", size=11.5)
    d.text(88, 16.4, "192.168.20.10", size=10.5)
    d.arrow(24.3, 18.5, 39.7, 18.5, color=P["orange"])
    d.text(32, 26.6, "PORT\n192,168,20,10,12,234", size=9.5)
    d.arrow(61.3, 18.5, 76.7, 18.5, color=P["orange"])
    d.text(69, 26.6, "데이터 연결\n(3306번으로)", size=9.5)
    # 바로 가는 길은 방화벽에서 막힌다
    d.path([(12.5, 12.6), (12.5, 5), (48.4, 5)], color=P["orange"])
    d.box(49, 1.4, 14, 7.2, P["bg"], ec=P["accent"], lw=2.4)
    d.text(56, 5, "방화벽", size=11, color=P["accent"])
    d.text(30, 7.4, "바로 가는 길은 막힌다", size=10)


diagram("66-bounce", draw, w=10.5, h=3.3, ymax=31.4)
