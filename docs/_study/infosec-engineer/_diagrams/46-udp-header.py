"""CH46 1절 UDP 헤더 8바이트의 네 칸 (light/dark PNG)."""
from _common import fields

fields("46-udp-header", [
    [("출발지 포트", 16, "accent"), ("목적지 포트", 16, "accent")],
    [("길이 (헤더 + 데이터)", 16), ("체크섬", 16)],
], w=9.5, marks=(0, 15, 16, 31), side=["0바이트", "4"])
