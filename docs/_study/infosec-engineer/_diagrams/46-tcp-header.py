"""CH46 2절 TCP 헤더의 칸. 플래그 여덟 개는 1비트씩이다 (light/dark PNG)."""
from _common import fields

FLAGS = ["CWR", "ECE", "URG", "ACK", "PSH", "RST", "SYN", "FIN"]

fields("46-tcp-header", [
    [("출발지 포트", 16), ("목적지 포트", 16)],
    [("순서 번호", 32, "accent")],
    [("확인 번호", 32, "accent")],
    [("헤더\n길이", 4), ("예약", 4)] + [("\n".join(f), 1, "accent") for f in FLAGS] + [("윈도", 16, "accent")],
    [("체크섬", 16), ("긴급 포인터", 16)],
    [("옵션 (0~40바이트)", 32, "gray")],
], w=9.5, marks=(0, 4, 8, 15, 16, 31), tall={3: 1.25}, side=["0바이트", "4", "8", "12", "16", "20"])
