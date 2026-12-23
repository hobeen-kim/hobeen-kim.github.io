"""CH62 3절 AH와 ESP가 전송 모드와 터널 모드에서 인증하고 암호화하는 범위 (light/dark PNG)."""
from _common import fields

W = 60                        # 한 줄의 폭. 실제 크기가 아니라 보기 좋게 정한 값이다
NEW, IP, H, TCP, TAIL, ICV = 10, 10, 9, 8, 8, 7


def span(before, label, width, color):
    """앞을 비우고 범위 하나만 칠한 줄."""
    after = W - before - width
    row = [("", before, "bg")] if before else []
    row.append((label, width, color))
    return row + ([("", after, "bg")] if after else [])


GAP = [("", W, "bg")]
data = W - IP - H - TCP
ah_transport = [("원래\nIP 헤더", IP), ("AH", H), ("TCP\n헤더", TCP), ("데이터", data)]
ah_tunnel = [("새\nIP 헤더", NEW), ("AH", H), ("원래\nIP 헤더", IP), ("TCP\n헤더", TCP), ("데이터", W - NEW - H - IP - TCP)]
inner = W - IP - H - ICV
esp_transport = [("원래\nIP 헤더", IP), ("ESP\n헤더", H), ("TCP\n헤더", TCP), ("데이터", inner - TCP - TAIL),
                 ("ESP\n트레일러", TAIL), ("ESP\n인증값", ICV)]
esp_tunnel = [("새\nIP 헤더", NEW), ("ESP\n헤더", H), ("원래\nIP 헤더", IP), ("TCP\n헤더", TCP),
              ("데이터", inner - IP - TCP - TAIL), ("ESP\n트레일러", TAIL), ("ESP\n인증값", ICV)]

rows = [
    ah_transport, span(0, "인증 (IP 헤더의 바뀌는 칸은 뺀다)", W, "green"), GAP,
    ah_tunnel, span(0, "인증 (새 IP 헤더의 바뀌는 칸은 뺀다)", W, "green"), GAP,
    esp_transport, span(IP + H, "암호화", inner, "purple"), span(IP, "인증", H + inner, "green"), GAP,
    esp_tunnel, span(NEW + H, "암호화", inner, "purple"), span(NEW, "인증", H + inner, "green"),
]
side = ["AH 전송 모드", "", "", "AH 터널 모드", "", "", "ESP 전송 모드", "", "", "", "ESP 터널 모드", "", ""]
tall = {i: 0.7 for i in (1, 4, 7, 8, 11, 12)} | {i: 0.35 for i in (2, 5, 9)}

fields("62-protect-scope", rows, bits=W, w=10.4, ruler=False, tall=tall, side=side)
