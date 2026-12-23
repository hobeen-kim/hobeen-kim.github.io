"""CH36 2절 잘못의 종류(CWE), 제품의 취약점(CVE), 심각도(CVSS), 악용 확인(KEV)이 이어지는 모양 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 40
COLS = [(1, 25, "CWE", "잘못의 종류"), (33, 25, "CVE", "제품의 취약점 하나"),
        (65, 14, "CVSS 3.1", "심각도"), (85, 14, "KEV", "악용 확인")]
ROWS = [
    ("CWE-364\n신호 처리의 레이스 컨디션", "CVE-2024-6387\nOpenSSH", "8.1\n높음", "없음"),
    ("CWE-125\n범위 밖 읽기", "CVE-2014-0160\nOpenSSL, 하트블리드", "7.5\n높음", "있음"),
    ("CWE-502\n신뢰할 수 없는 자료의 역직렬화", "CVE-2021-44228\nLog4j, Log4Shell", "10.0\n심각", "있음"),
]
H = 7.6


def draw(d):
    P = d.P
    for x, w, name, sub in COLS:
        d.text(x + w / 2, 38.2, name, size=SIZE + 0.5, color=P["accent"], weight="bold")
        d.text(x + w / 2, 35.4, sub, size=SIZE - 1, color=P["dim"])
    for i, row in enumerate(ROWS):
        y = 24.6 - i * 11.2
        for (x, w, name, _), label in zip(COLS, row):
            color = {"CWE": P["gray"], "CVE": P["blue"], "CVSS 3.1": P["chip"], "KEV": P["chip"]}[name]
            edge = None
            if label == "있음":
                color, edge = P["brown"], P["orange"]
            d.box(x, y, w, H, color, ec=edge)
            d.text(x + w / 2, y + H / 2, label, size=SIZE - 0.5)
        for (x, w, *_), (nx, *_) in zip(COLS, COLS[1:]):
            d.arrow(x + w + 0.5, y + H / 2, nx - 0.5, y + H / 2, lw=1.6)


diagram("36-names-map", draw, w=11, h=4.4, ymax=YMAX)
