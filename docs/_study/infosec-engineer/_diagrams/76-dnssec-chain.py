"""CH76 4절 DNSSEC의 신뢰 사슬: 위 존의 DS가 아래 존의 공개키를 보증한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 50.5, 98, 7.6, P["gray"])
    d.text(50, 54.3, "재귀 서버가 처음부터 가진 것: 루트의 공개키 (신뢰 앵커)", size=11.5)
    zones = [(34.5, "루트 존 ( . )", "DS\n(example의 키 지문)"),
             (18.5, "example 존", "DS\n(saessak.example의 키 지문)"),
             (2.5, "saessak.example 존", "A  www = 203.0.113.10")]
    for y, name, bottom in zones:
        d.box(1, y, 98, 12.6, P["chip"])
        d.text(3, y + 6.3, name, size=11.5, color=P["accent"], ha="left", weight="bold")
        d.box(27, y + 2.2, 20, 8.2, P["purple"])
        d.text(37, y + 6.3, "DNSKEY\n(이 존의 공개키)", size=11)
        green = name.startswith("saessak")
        d.box(56, y + 2.2, 26, 8.2, P["green" if green else "blue"])
        d.text(69, y + 6.3, bottom, size=11)
        d.box(84.5, y + 2.2, 13, 8.2, P["purple"])
        d.text(91, y + 6.3, "RRSIG\n(서명)", size=11)
        d.arrow(47.4, y + 6.3, 55.6, y + 6.3)
    d.path([(37, 50.2), (37, 45.2)])
    d.path([(69, 36.4), (69, 32.6), (37, 32.6), (37, 29.2)])
    d.path([(69, 20.4), (69, 16.6), (37, 16.6), (37, 13.2)])
    d.text(51.5, 42.9, "확인", size=10, color=P["dim"])
    d.text(51.5, 26.9, "확인", size=10, color=P["dim"])
    d.text(51.5, 10.9, "확인", size=10, color=P["dim"])


diagram("76-dnssec-chain", draw, w=11, h=6.4, ymax=59)
