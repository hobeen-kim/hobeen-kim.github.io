"""19장: Dirty Read. 세션 B의 커밋 전 값(0)을 세션 A가 읽는다."""
from _d09_timeline import timeline

steps = [
    (0, "A", "START TRANSACTION\n(READ UNCOMMITTED)", "plain"),
    (1, "B", "UPDATE accounts SET balance = 0\nWHERE id = 1   (커밋 전)", "write"),
    (2, "A", "SELECT balance FROM accounts\nWHERE id = 1   → 0", "bad"),
    (3, "B", "ROLLBACK\n(balance는 다시 10000)", "end"),
    (4, "A", "0원을 근거로 계속 처리\n(한 번도 확정된 적 없는 값)", "bad"),
]
links = [(1, "B", 2, "A", "커밋 전 값이 보인다")]

timeline("19-dirty-read", steps, links)
