"""12장: 버퍼 풀에서 페이지를 찾는 과정 (캐시 히트와 캐시 미스)."""
from _common import diagram


def draw(d):
    P = d.P
    # 쿼리
    d.box(2, 20, 20, 12, P["purple"])
    d.text(12, 28.3, "쿼리", size=11.5, weight="bold")
    d.text(12, 23.8, "id = 300 행이 필요", size=9, color=P["dim"])

    # 판단
    d.box(30, 18.5, 26, 15, P["gray"], ec=P["accent"], lw=1.8)
    d.text(43, 28.5, "버퍼 풀에", size=10.5, weight="bold")
    d.text(43, 24.2, "페이지 2가 있나?", size=10.5, weight="bold")
    d.arrow(22.3, 26, 29.7, 26)

    # 히트
    d.box(66, 36, 30, 12, P["green"])
    d.text(81, 44.3, "캐시 히트", size=11, weight="bold", color=P["accent"])
    d.text(81, 39.8, "메모리에서 바로 돌려준다", size=9.2)
    d.arrow(56.3, 30.5, 65.7, 41, color=P["accent"])
    d.text(58.5, 38, "있다", size=9.5, color=P["accent"], weight="bold")

    # 미스
    d.box(66, 4, 30, 12, P["brown"])
    d.text(81, 12.3, "캐시 미스", size=11, weight="bold", color=P["orange"])
    d.text(81, 7.8, "디스크에서 페이지 2를 읽는다", size=9.2)
    d.arrow(56.3, 21.5, 65.7, 11, color=P["orange"])
    d.text(58.5, 14, "없다", size=9.5, color=P["orange"], weight="bold")

    # 디스크
    d.box(103, 3, 15, 14, P["chip"])
    d.text(110.5, 12, "디스크", size=10.5, weight="bold")
    d.text(110.5, 7.8, "데이터 파일", size=8.5, color=P["dim"])
    d.arrow(102.7, 10, 96.3, 10, color=P["orange"])

    # 미스 뒤: 버퍼 풀에 올린다
    d.arrow(81, 16.3, 81, 35.7, color=P["orange"], ls="--")
    d.text(83, 27.6, "버퍼 풀의 빈 칸에 올린 뒤 돌려준다", size=8.8, ha="left")
    d.text(83, 24.0, "빈 칸이 없으면 오래 안 쓴 페이지를 내보낸다", size=8.8,
           color=P["dim"], ha="left")


diagram("12-buffer-pool-read", draw, w=12, h=5.0, xmax=120, ymax=50)
