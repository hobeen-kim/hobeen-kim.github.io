"""CH15 1절 해시로 이은 세 블록과, 2번 블록만 고쳤을 때 어긋나는 자리 (light/dark PNG).

해시는 본문의 build()와 같은 방법으로 여기서 다시 계산한다.
"""
import hashlib

from _common import diagram

W, YMAX = 11.6, 41
RECORDS = ["농가 출하 상추 120상자", "운송 중 온도 13도", "마트 인수 118상자"]
FAKE = "운송 중 온도 3도"
XS, BW, BH = [2, 35.5, 69], 22, 12


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def chain(records):
    prev, out = "0" * 64, []
    for record in records:
        cur = sha(prev + record)
        out.append((prev[:8], record, cur[:8]))
        prev = cur
    return out


GOOD = chain(RECORDS)
NEW2 = sha(sha("0" * 64 + RECORDS[0]) + FAKE)[:8]
assert [b[2] for b in GOOD] == ["f8b6e290", "01a3867f", "59ac4616"] and NEW2 == "0eccf1ab"


def draw(d):
    P = d.P

    def row(y, title, blocks, broken):
        d.text(2, y + BH + 2.6, title, size=12, ha="left", weight="bold")
        for i, (x, (prev, record, cur)) in enumerate(zip(XS, blocks)):
            bad_text, bad_prev = broken and i == 1, broken and i == 2
            d.box(x, y, BW, BH, P["chip"])
            d.text(x + 1.4, y + BH - 1.9, f"{i + 1}번 블록", size=10.5, ha="left", color=P["dim"])
            d.box(x + 1.2, y + 5.0, BW - 2.4, 3.2, P["blue"], ec=P["orange"] if bad_prev else None, lw=2.4 if bad_prev else 1.2)
            d.text(x + BW / 2, y + 6.6, f"앞 해시값  {prev}", size=10.5)
            d.box(x + 1.2, y + 1.0, BW - 2.4, 3.2, P["brown"] if bad_text else P["green"],
                  ec=P["orange"] if bad_text else None, lw=2.4 if bad_text else 1.2)
            d.text(x + BW / 2, y + 2.6, record, size=10.5)
            hot = broken and i == 1
            end = XS[i + 1] if i < 2 else x + BW + 8.4
            d.arrow(x + BW + 0.4, y + 6.6, end - 0.3, y + 6.6, color=P["orange"] if hot else None)
            d.text((x + BW + end) / 2, y + 8.4, cur, size=10.5, color=P["orange"] if hot else P["text"])
            if hot:
                d.text((x + BW + end) / 2, y + 4.6, "다르다", size=10.5, color=P["orange"])

    row(23, "처음 적은 장부", GOOD, False)
    row(2, "2번 블록만 고친 장부", [GOOD[0], (GOOD[0][2], FAKE, NEW2), GOOD[2]], True)


diagram("15-hash-chain", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
