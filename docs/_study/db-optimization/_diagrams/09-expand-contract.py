"""9장: expand-contract (넓히기 → 옮기기 → 좁히기) 세 단계와 롤백 가능 구간."""
from _common import diagram

PHASES = [
    ("1 넓히기 (expand)", "blue",
     ["새 컬럼·테이블을 추가만 한다", "NULL 허용 또는 기본값", "옛 코드: 그대로 동작", "새 코드: 아직 배포 전"]),
    ("2 옮기기 (migrate)", "green",
     ["새 코드 배포 (새 컬럼에도 쓰기)", "기존 행 채우기 (백필)", "읽기를 새 컬럼으로 전환",
      "옛 코드와 새 코드가 섞여도 안전"]),
    ("3 좁히기 (contract)", "brown",
     ["아무도 안 쓰는 옛 컬럼 삭제", "NOT NULL 같은 제약 추가", "옛 코드는 더 이상 없음"]),
]


def draw(d):
    P = d.P
    xs = [2, 35, 68]
    for (title, color, lines), x in zip(PHASES, xs):
        d.box(x, 13, 30, 28, P[color])
        d.text(x + 15, 37.3, title, size=12, weight="bold")
        for i, line in enumerate(lines):
            d.text(x + 15, 31.2 - i * 4.6, line, size=10)
    d.arrow(32.2, 27, 34.8, 27, color=P["accent"], lw=2.0)
    d.arrow(65.2, 27, 67.8, 27, color=P["accent"], lw=2.0)

    # 롤백 가능 구간
    d.box(2, 3.5, 63, 6.5, P["chip"], ec=P["accent"], lw=1.6)
    d.text(33.5, 6.75, "여기까지는 코드만 되돌리면 롤백이 끝난다 (스키마는 그대로 둬도 된다)",
           size=10, color=P["accent"])
    d.box(68, 3.5, 30, 6.5, P["chip"], ec=P["orange"], lw=1.6)
    d.text(83, 6.75, "데이터가 사라진다: 백업 후 실행", size=10, color=P["orange"])


diagram("09-expand-contract", draw, w=12, h=5.4, xmax=100, ymax=45)
