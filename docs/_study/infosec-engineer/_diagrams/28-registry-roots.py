"""CH28 2절 레지스트리의 루트 키 다섯과 하이브 파일 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    heads = [(13.5, "바로 가기"), (47, "실제로 저장되는 루트 키"), (84.5, "디스크의 하이브 파일")]
    for x, s in heads:
        d.text(x, 41.6, s, size=11.5, color=P["dim"])

    alias = [("HKCC", "지금의 하드웨어 구성", 30.4), ("HKCR", "확장자와 프로그램", 17.4), ("HKCU", "지금 로그인한 사용자", 4.4)]
    for name, role, y in alias:
        d.box(1, y, 25, 8, P["gray"])
        d.text(13.5, y + 5.5, name, size=12)
        d.text(13.5, y + 2.3, role, size=10.5)

    d.box(35, 23.9, 24, 12, P["blue"], ec=P["accent"], lw=2.4)
    d.text(47, 31.6, "HKLM", size=13)
    d.text(47, 27.4, "컴퓨터 전체의 설정", size=10.5)
    d.box(35, 4.4, 24, 12, P["blue"], ec=P["accent"], lw=2.4)
    d.text(47, 12.1, "HKU", size=13)
    d.text(47, 7.9, "사용자마다의 설정", size=10.5)

    d.box(70, 21.9, 29, 16, P["green"])
    d.text(84.5, 33.6, "System32\\config", size=11)
    d.text(84.5, 27.2, "SAM   SECURITY\nSOFTWARE   SYSTEM", size=11)
    d.box(70, 5.4, 29, 10, P["green"])
    d.text(84.5, 12.3, "사용자 폴더", size=11)
    d.text(84.5, 8.3, "NTUSER.DAT", size=11)

    d.arrow(26.4, 34.0, 34.6, 32.4)
    d.arrow(26.4, 22.6, 34.6, 27.0)
    d.arrow(26.4, 20.2, 34.6, 13.4)
    d.arrow(26.4, 8.4, 34.6, 9.4)
    d.arrow(59.4, 29.9, 69.6, 29.9, color=P["dim"], ls="--")
    d.arrow(59.4, 10.4, 69.6, 10.4, color=P["dim"], ls="--")


diagram("28-registry-roots", draw, w=11, h=4.8, ymax=44)
