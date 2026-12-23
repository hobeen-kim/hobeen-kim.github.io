"""CH71 4절 같은 입력이 어느 해석기로 들어가느냐에 따라 달라지는 이름 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("DBMS", "SQL 인젝션"),
    ("셸", "운영체제 명령 인젝션"),
    ("XML 파서", "XXE"),
    ("PHP의 include", "파일 포함(LFI, RFI)"),
    ("디렉터리 서버", "LDAP 인젝션"),
    ("웹 서버의 SSI", "SSI 인젝션"),
]


def draw(d):
    P = d.P
    d.box(1, 18, 15, 11, P["gray"])
    d.text(8.5, 23.5, "손님의 입력", size=12)
    d.box(26, 18, 16, 11, P["blue"])
    d.text(34, 23.5, "앱이\n이어 붙인다", size=12)
    d.arrow(16.4, 23.5, 25.6, 23.5)
    top, step, h = 40.4, 7.6, 5.8
    for i, (engine, name) in enumerate(ROWS):
        y = top - i * step
        d.box(54, y, 19, h, P["green"])
        d.text(63.5, y + h / 2, engine, size=11.5)
        d.box(78, y, 21, h, P["brown"])
        d.text(88.5, y + h / 2, name, size=11.5)
        d.arrow(42.4, 23.5, 53.6, y + h / 2, lw=1.4)
        d.arrow(73.4, y + h / 2, 77.6, y + h / 2, color=P["orange"], lw=1.4)
    d.text(63.5, 47.6, "명령으로 읽는 해석기", size=11, color=P["dim"])
    d.text(88.5, 47.6, "공격의 이름", size=11, color=P["dim"])


diagram("71-interpreters", draw, w=11, h=5.2, ymax=49)
