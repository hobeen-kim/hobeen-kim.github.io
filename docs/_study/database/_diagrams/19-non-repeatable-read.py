"""19장: Non-Repeatable Read. 같은 행을 두 번 읽는 사이 B가 UPDATE하고 커밋한다."""
from _d09_timeline import timeline

steps = [
    (0, "A", "START TRANSACTION\n(READ COMMITTED)", "plain"),
    (1, "A", "SELECT price FROM products\nWHERE id = 1   → 10000", "plain"),
    (2, "B", "UPDATE products SET price = 15000\nWHERE id = 1", "write"),
    (3, "B", "COMMIT", "end"),
    (4, "A", "SELECT price FROM products\nWHERE id = 1   → 15000", "bad"),
]
links = [(3, "B", 4, "A", "커밋된 새 값이 보인다")]

timeline("19-non-repeatable-read", steps, links)
