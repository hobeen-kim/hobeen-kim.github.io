"""19장: Lost Update. 두 트랜잭션이 같은 값을 읽고 각자 계산해 덮어쓴다."""
from _d09_timeline import timeline

steps = [
    (0, "A", "START TRANSACTION\nSELECT stock → 10", "plain"),
    (1, "B", "START TRANSACTION\nSELECT stock → 10", "plain"),
    (2, "A", "UPDATE products SET stock = 9\n(앱이 10 - 1을 계산)", "write"),
    (3, "A", "COMMIT", "end"),
    (4, "B", "UPDATE products SET stock = 9\n(앱이 10 - 1을 계산)", "write"),
    (5, "B", "COMMIT → 최종 stock = 9\n(두 개 팔렸으니 8이어야 한다)", "bad"),
]
links = [(2, "A", 4, "B", "A가 쓴 9를 덮어쓴다")]

timeline("19-lost-update", steps, links)
