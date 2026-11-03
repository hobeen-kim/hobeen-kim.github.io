"""CH7 5절 Debezium CDC로 캐시를 무효화하는 흐름 (light/dark PNG)."""
from _common import diagram


def node(d, x, y, w, h, title, sub, fc):
    P = d.P
    d.box(x, y, w, h, P[fc])
    d.text(x + w / 2, y + h * 0.63, title, size=10.2, weight="bold")
    d.text(x + w / 2, y + h * 0.28, sub, size=8.4, color=P["dim"])


def draw(d):
    P = d.P
    node(d, 2, 28, 19, 10, "애플리케이션", "Application", "blue")
    node(d, 41, 28, 19, 10, "DB", "MySQL (binlog)", "green")
    node(d, 79, 28, 19, 10, "Debezium", "CDC 커넥터", "purple")
    node(d, 79, 3, 19, 10, "Kafka", "변경 이벤트 토픽", "gray")
    node(d, 41, 3, 19, 10, "캐시 무효화 소비자", "Cache Invalidator", "purple")
    node(d, 2, 3, 19, 10, "Redis", "캐시", "brown")

    d.arrow(21, 33, 41, 33)
    d.text(31, 37.2, "UPDATE products\nSET price = 9900\nWHERE id = 42", size=8.2)
    d.arrow(60, 33, 79, 33)
    d.text(69.5, 35, "binlog 변경 이벤트", size=8.6)
    d.arrow(88.5, 28, 88.5, 13)
    d.text(87, 20.5, '{table:"products",\nid:42, op:"update"}', size=8.2, ha="right")
    d.arrow(79, 8, 60, 8)
    d.text(69.5, 10, "이벤트 수신", size=8.6)
    d.arrow(41, 8, 21, 8, color=P["orange"])
    d.text(31, 10, "DEL product:42", size=8.8, color=P["orange"])


diagram("07-cdc-invalidation", draw, w=12, h=5.4, xmax=100, ymax=45)
