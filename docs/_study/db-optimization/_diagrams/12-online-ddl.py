"""12장: Online DDL 알고리즘 세 가지가 하는 일과 그동안의 DML."""
from _common import diagram

ROWS = [
    ("INSTANT", "데이터 사전(메타데이터)만 고친다", "테이블 데이터는 건드리지 않는다",
     "DML 계속 가능", "거의 바로 끝난다", "ok"),
    ("INPLACE", "엔진 안에서 테이블을 고치거나 다시 만든다", "도중의 DML은 따로 모았다가 끝에 반영한다",
     "DML 계속 가능", "시작·끝에만 잠깐 락", "ok"),
    ("COPY", "새 테이블을 만들어 행을 전부 복사한다", "다 옮기면 옛 테이블과 바꿔치기한다",
     "쓰기 막힘", "LOCK=SHARED면 읽기만", "bad"),
]


def draw(d):
    P = d.P
    for i, (name, l1, l2, s1, s2, kind) in enumerate(ROWS):
        y = 31 - i * 14
        d.box(2, y, 18, 10, P["blue"])
        d.text(11, y + 5, name, size=11, weight="bold")
        d.box(24, y, 60, 10, P["gray"])
        d.text(54, y + 6.6, l1, size=9.6, weight="bold")
        d.text(54, y + 3.0, l2, size=8.6, color=P["dim"])
        d.arrow(20.3, y + 5, 23.7, y + 5, color=P["edge"], lw=1.2)
        fc = P["green"] if kind == "ok" else P["brown"]
        tc = P["accent"] if kind == "ok" else P["orange"]
        d.box(88, y, 30, 10, fc)
        d.text(103, y + 6.6, s1, size=9.6, weight="bold", color=tc)
        d.text(103, y + 3.0, s2, size=8.6)
    d.text(54, 44.2, "하는 일", size=9, color=P["dim"])
    d.text(103, 44.2, "그동안 서비스 쿼리", size=9, color=P["dim"])
    d.text(11, 44.2, "ALGORITHM", size=9, color=P["dim"])


diagram("12-online-ddl", draw, w=12, h=4.7, xmax=120, ymax=47)
