"""CH43 2절 이더넷 프레임의 칸과, ARP를 담았을 때 최소 크기를 채우는 모습 (light/dark PNG).

폭은 바이트에 비례하지 않는다. 크기는 이름 아래에 적었다.
"""
from _common import fields

fields("43-frame", [
    [("프리앰블, SFD\n8", 15, "gray"), ("목적지 MAC\n6", 15, "accent"), ("출발지 MAC\n6", 15, "accent"),
     ("타입\n2", 9, "accent"), ("데이터\n46~1500", 34, "green"), ("FCS\n4", 12)],
    [("프리앰블, SFD\n8", 15, "gray"), ("ff:ff:ff:ff:ff:ff\n6", 15, "accent"), ("PC의 MAC\n6", 15, "accent"),
     ("0x0806\n2", 9, "accent"), ("ARP\n28", 20, "green"), ("채움\n18", 14, "gray"), ("FCS\n4", 12)],
], bits=100, w=11, size=10.5, ruler=False, tall={0: 1.25, 1: 1.25}, side=["프레임의 칸", "ARP를 담으면"])
