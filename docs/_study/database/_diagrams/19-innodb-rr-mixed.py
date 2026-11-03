"""19장: InnoDB REPEATABLE READ에서 일반 SELECT(스냅샷)와 잠금 읽기·UPDATE(최신 행)를 섞을 때."""
from _d09_timeline import timeline

steps = [
    (0, "A", "START TRANSACTION\n(REPEATABLE READ)", "plain"),
    (1, "A", "일반 SELECT ... 'PENDING'\n→ 3건 (1, 3, 4)", "plain"),
    (2, "B", "INSERT INTO orders (status)\nVALUES ('PENDING')   → id 6, 커밋", "write"),
    (3, "A", "일반 SELECT 다시\n→ 3건 (스냅샷이라 6이 안 보인다)", "good"),
    (4, "A", "SELECT ... FOR UPDATE\n→ 4건 (1, 3, 4, 6)", "bad"),
    (5, "A", "UPDATE ... SET status = 'PROCESSING'\n→ 4행 변경", "bad"),
    (6, "A", "일반 SELECT ... 'PROCESSING'\n→ 4건 (6도 보인다)", "bad"),
]
links = [(2, "B", 4, "A", "잠금 읽기는 최신 행을 읽는다")]

timeline("19-innodb-rr-mixed", steps, links)
