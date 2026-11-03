"""19장: Phantom Read. 같은 조건으로 두 번 조회하는 사이 B가 새 행을 넣고 커밋한다."""
from _d09_timeline import timeline

steps = [
    (0, "A", "START TRANSACTION\n(READ COMMITTED)", "plain"),
    (1, "A", "SELECT * FROM orders\nWHERE status = 'PENDING'   → 3건", "plain"),
    (2, "B", "INSERT INTO orders (status)\nVALUES ('PENDING')", "write"),
    (3, "B", "COMMIT", "end"),
    (4, "A", "SELECT * FROM orders\nWHERE status = 'PENDING'   → 4건", "bad"),
]
links = [(3, "B", 4, "A", "새 행(팬텀 행)이 보인다")]

timeline("19-phantom-read", steps, links)
