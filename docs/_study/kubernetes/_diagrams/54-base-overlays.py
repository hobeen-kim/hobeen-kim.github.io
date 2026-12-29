"""CH54 1절 바탕과 덧씌우기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 14, 24, 18, P["blue"])
    d.text(14, 28.3, "base", size=12.5, weight="bold")
    d.text(14, 23.6, "farm-api.yaml", size=10.5)
    d.text(14, 20.4, "farm-config.yaml", size=10.5)
    d.text(14, 16.8, "어디서나 같은 줄", size=9.5, color=P["dim"])

    rows = (
        (26.5, "overlays/test", ["네임스페이스 farm-test", "파드 하나"], "farm-test", "파드 1, farm-api:2.0"),
        (3.5, "overlays/prod", ["네임스페이스 farm, 판 1.0", "PDB 더하기"], "farm", "파드 3, farm-api:1.0, PDB"),
    )
    for y, name, lines, ns, out in rows:
        d.box(37, y, 26, 16, P["brown"])
        d.text(50, y + 12.6, name, size=11.5, weight="bold")
        d.text(50, y + 8.1, lines[0], size=10.5)
        d.text(50, y + 4.6, lines[1], size=10.5)
        d.box(74, y + 2, 24, 12, P["gray"])
        d.text(86, y + 10.2, f"{ns}의 매니페스트", size=11)
        d.text(86, y + 5.8, out, size=9.8, color=P["dim"])
        d.arrow(63.6, y + 8, 73.4, y + 8)
    d.arrow(26.6, 26, 36.4, 33)
    d.arrow(26.6, 20, 36.4, 13)
    d.text(50, 23, "그 환경에서만 다른 줄", size=9.5, color=P["dim"])
    d.text(68.5, 23, "kubectl kustomize", size=9.5, color=P["dim"])


diagram("54-base-overlays", draw, w=11, h=5, ymax=46)
