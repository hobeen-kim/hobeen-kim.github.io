"""2장: status NOT IN ('CANCELED', NULL, 'DELETED')를 행 하나씩 평가하면 TRUE가 나올 수 없다."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(50.0, 47.0, "status NOT IN ('CANCELED', NULL, 'DELETED')", size=11, weight="bold")
    d.text(50.0, 43.4, "=  status <> 'CANCELED'   AND   status <> NULL   AND   status <> 'DELETED'",
           size=10, color=P["dim"])

    cols = [("<> 'CANCELED'", 30.0), ("<> NULL", 45.0), ("<> 'DELETED'", 60.0), ("AND 결과", 76.0), ("WHERE", 91.0)]
    for label, x in cols:
        d.text(x, 37.6, label, size=9.5, color=P["dim"])

    rows = [
        ("PENDING", ["TRUE", "UNKNOWN", "TRUE"], "UNKNOWN"),
        ("COMPLETED", ["TRUE", "UNKNOWN", "TRUE"], "UNKNOWN"),
        ("CANCELED", ["FALSE", "UNKNOWN", "TRUE"], "FALSE"),
        ("DELETED", ["TRUE", "UNKNOWN", "FALSE"], "FALSE"),
    ]
    fill = {"TRUE": P["green"], "FALSE": P["brown"], "UNKNOWN": P["purple"]}
    for i, (status, vals, res) in enumerate(rows):
        y = 31.0 - i * 7.6
        d.box(2.0, y - 2.4, 16.0, 4.8, P["chip"], lw=1.0)
        d.text(10.0, y, status, size=9.8)
        for (label, x), v in zip(cols[:3], vals):
            d.box(x - 6.2, y - 2.0, 12.4, 4.0, fill[v], lw=0.9)
            d.text(x, y, v, size=9)
        d.arrow(67.0, y, 69.6, y, color=P["edge"], lw=1.2)
        d.box(70.0, y - 2.2, 12.0, 4.4, fill[res], lw=1.4, ec=P["orange"])
        d.text(76.0, y, res, size=9.5, weight="bold")
        d.arrow(82.6, y, 85.4, y, color=P["edge"], lw=1.2)
        d.text(91.0, y, "제외", size=10, color=P["orange"], weight="bold")



diagram("02-not-in-null", draw, w=12.5, h=5.2, xmax=100, ymax=50)
