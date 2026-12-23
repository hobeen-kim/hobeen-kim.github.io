"""CH51 4절 네 방법에서 회사가 다루는 범위 (light/dark PNG)."""
from _common import diagram

SIZE = 11


def draw(d):
    P = d.P
    top = 41

    def cell(x, y, w, h, label, mine):
        d.box(x, y, w, h, P["blue"] if mine else P["gray"], ec=P["accent"] if mine else None, lw=2.4 if mine else 1.3)
        d.text(x + w / 2, y + h / 2, label, size=SIZE)

    phones = [(1, "MDM"), (26, "MAM"), (51, "컨테이너화"), (76, "모바일 가상화")]
    for x, title in phones:
        whole = title == "MDM"
        d.text(x + 11.5, top + 3.4, title, size=SIZE + 1.5, weight="bold")
        d.box(x, 6, 23, top - 6, P["blue"] if whole else P["chip"], ec=P["accent"] if whole else None, lw=2.6 if whole else 1.6)

    # MDM: 기기 전체
    x = 1
    for i, label in enumerate(["개인 앱과 사진", "업무 앱과 자료", "설정, 카메라, 잠금"]):
        d.box(x + 1.6, 30.4 - i * 9.2, 19.8, 7.6, P["bg"])
        d.text(x + 11.5, 34.2 - i * 9.2, label, size=SIZE)
    # MAM: 업무 앱만
    x = 26
    cell(x + 1.6, 30.4, 19.8, 7.6, "개인 앱과 사진", False)
    cell(x + 1.6, 21.2, 19.8, 7.6, "업무 앱과 자료", True)
    cell(x + 1.6, 12, 19.8, 7.6, "설정, 카메라, 잠금", False)
    # 컨테이너: 업무 공간
    x = 51
    cell(x + 1.6, 30.4, 19.8, 7.6, "개인 앱과 사진", False)
    d.box(x + 1.2, 12, 20.6, 17, P["blue"], ec=P["accent"], lw=2.4)
    d.text(x + 11.5, 26.6, "업무 공간 (암호화)", size=SIZE)
    for i, label in enumerate(["메일", "문서"]):
        d.box(x + 2.4 + i * 9.4, 14, 8.8, 9, P["bg"])
        d.text(x + 6.8 + i * 9.4, 18.5, label, size=SIZE)
    # 가상화: 운영체제 둘
    x = 76
    cell(x + 1.2, 12, 9.8, 26, "개인용\n운영체제", False)
    cell(x + 12, 12, 9.8, 26, "업무용\n운영체제", True)
    for x, label in ((51, "운영체제 하나"), (26, "운영체제 하나"), (76, "운영체제 둘")):
        d.text(x + 11.5, 9, label, size=SIZE - 1, color=P["dim"])
    d.text(12.5, 9, "운영체제 하나", size=SIZE - 1, color=P["text"])

    d.box(30, 0.8, 3, 2.6, P["blue"], ec=P["accent"], lw=2)
    d.text(34.2, 2.1, "회사가 다루고 지울 수 있는 범위", size=SIZE - 0.5, color=P["dim"], ha="left")


diagram("51-byod-scope", draw, w=11.5, h=5.2, ymax=47)
