"""CH53 4절 tcpdump 한 줄의 칸. 실습 서버에서 뜬 SYN+ACK 한 줄이다 (light/dark PNG)."""
from _common import diagram

ROWS = [
    [("16:44:46.737738", "시각", 21), ("IP", "프로토콜", 10), ("192.168.10.10.443", "보낸 주소와 포트", 27),
     ("198.51.100.140.39896", "받는 주소와 포트", 31)],
    [("Flags [S.]", "플래그", 15), ("seq 2071475199", "순서 번호", 21), ("ack 723930963", "확인 번호", 20),
     ("win 65160", "윈도", 15), ("length 0", "데이터 길이", 15)],
]
HOT = {"플래그"}


def draw(d):
    P = d.P
    for row, y in zip(ROWS, (22.4, 6.2)):
        gap = 3.0
        x = 1.0
        for i, (value, label, w) in enumerate(row):
            hot = label in HOT
            d.box(x, y, w, 6.6, P["blue"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
            d.text(x + w / 2, y + 3.3, value, size=12)
            d.text(x + w / 2, y - 2.6, label, size=11, color=P["text"])
            if label == "보낸 주소와 포트":
                d.text(x + w + gap / 2, y + 3.3, ">", size=14, color=P["dim"])
            x += w + gap


diagram("53-tcpdump-line", draw, w=11, h=3.6, ymax=32)
