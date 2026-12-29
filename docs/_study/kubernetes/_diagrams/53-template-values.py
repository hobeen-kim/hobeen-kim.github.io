"""CH53 1절 차트 하나와 값 두 벌 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 값 파일 둘
    d.box(2, 31, 25, 11, P["gray"])
    d.text(14.5, 38.7, "values-test.yaml", size=11, weight="bold")
    d.text(14.5, 34.2, "인사말만", size=10, color=P["dim"])
    d.box(2, 4, 25, 11, P["gray"])
    d.text(14.5, 11.7, "values-prod.yaml", size=11, weight="bold")
    d.text(14.5, 7.2, "파드 셋, 판 1.0, PDB", size=10, color=P["dim"])

    # 차트
    d.box(36, 11, 24, 24, P["purple"], ec=P["accent"], lw=2)
    d.text(48, 31, "차트 farm-api", size=12, weight="bold")
    d.box(38.5, 21.5, 19, 6, P["chip"])
    d.text(48, 24.5, "templates/", size=10.5)
    d.box(38.5, 13.5, 19, 6, P["chip"])
    d.text(48, 16.5, "values.yaml(기본값)", size=10.5)

    # 릴리스 둘
    for y, ns, tag, n in ((30, "farm-test", "farm-api:2.0", 1), (3, "farm", "farm-api:1.0", 3)):
        d.box(70, y, 28, 13, P["chip"])
        d.text(84, y + 10.3, f"네임스페이스 {ns}", size=10.5, color=P["dim"])
        w = 7.6
        x0 = 84 - (n * w + (n - 1) * 0.8) / 2
        for i in range(n):
            d.box(x0 + i * (w + 0.8), y + 4.2, w, 3.8, P["blue"])
            d.text(x0 + i * (w + 0.8) + w / 2, y + 6.1, "파드", size=9.5)
        d.text(84, y + 1.9, tag, size=10)

    # 화살표
    d.arrow(27.6, 36.5, 35.6, 28.5)
    d.arrow(27.6, 9.5, 35.6, 17.5)
    d.arrow(60.5, 28.5, 69.4, 36.5)
    d.arrow(60.5, 17.5, 69.4, 9.5)
    d.text(65, 23, "릴리스\n둘", size=10.5, color=P["dim"])


diagram("53-template-values", draw, w=11, h=5.2, ymax=46)
