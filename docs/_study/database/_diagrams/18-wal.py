"""18장: WAL. 커밋 때는 로그만 디스크에 순차로 쓰고, 데이터 페이지는 나중에 쓴다."""
from _common import diagram


def draw(d):
    P = d.P
    # 메모리 / 디스크 영역
    d.box(1.5, 31.0, 97.0, 23.0, P["gray"], lw=1.0)
    d.text(3.5, 51.3, "메모리", size=11, weight="bold", ha="left", color=P["dim"])
    d.box(1.5, 1.5, 97.0, 23.0, P["gray"], lw=1.0)
    d.text(3.5, 21.8, "디스크", size=11, weight="bold", ha="left", color=P["dim"])
    # 상자 네 개
    d.box(10, 34.5, 32, 13.0, P["blue"], lw=1.5)
    d.text(26, 41.0, "버퍼 풀\n데이터 페이지 (id 1: 900000)\n= 더티 페이지", size=10.5)
    d.box(58, 34.5, 32, 13.0, P["green"], lw=1.5)
    d.text(74, 41.0, "로그 버퍼\n리두 레코드\n(id 1 → 900000)", size=10.5)
    d.box(10, 5.0, 32, 13.0, P["brown"], lw=1.5)
    d.text(26, 11.5, "데이터 파일\n테이블·인덱스 페이지\n(여기저기 흩어진 위치)", size=10.5)
    d.box(58, 5.0, 32, 13.0, P["purple"], lw=1.5)
    d.text(74, 11.5, "리두 로그 파일 (WAL)\n파일 끝에 이어 쓰기", size=10.5)
    # ① UPDATE
    d.arrow(26, 59.5, 26, 47.8, color=P["text"], lw=1.8)
    d.text(27.5, 57.2, "① UPDATE: 메모리의 페이지를 고친다", size=10, ha="left")
    # ② 기록
    d.arrow(42.3, 41.0, 57.7, 41.0, color=P["text"], lw=1.8)
    d.text(50, 44.2, "② 바꾼 내용 기록", size=10)
    # ③ COMMIT: 로그를 디스크에
    d.arrow(74, 34.2, 74, 18.3, color=P["accent"], lw=2.4)
    d.text(75.6, 28.6, "③ COMMIT 때 로그를\n디스크에 쓴다 (fsync)", size=10, color=P["accent"],
           weight="bold", ha="left")
    # ④ 나중에 페이지를 데이터 파일로
    d.arrow(26, 34.2, 26, 18.3, color=P["orange"], lw=2.0, ls=(0, (4, 2.5)))
    d.text(27.6, 28.6, "④ 나중에 더티 페이지를\n데이터 파일에 쓴다", size=10, color=P["orange"],
           weight="bold", ha="left")
    d.text(50, 26.6, "로그가 먼저 (Write-Ahead)", size=10.5, color=P["accent"], weight="bold")


diagram("18-wal", draw, w=12, h=6.2, xmax=100, ymax=61)
