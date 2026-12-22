"""pickle에는 할 일이, safetensors에는 숫자와 목록이 적혀 있다. 여는 쪽이 하는 일도 그만큼 다르다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    # pickle: 할 일을 적은 파일
    d.text(24, 43.4, "pickle: 할 일이 적혀 있다", size=11.8, weight="bold")
    d.box(3, 16.4, 42, 23.6, P["bg"], lw=1.8)
    for i, t in enumerate(("1. print를 가져온다", "2. 재료로 '열'을 놓는다", "3. 재료를 넣어 부른다")):
        y = 32.8 - i * 7.2
        d.box(5.4, y, 37.2, 5.6, P["gray"], lw=1.0)
        d.text(24, y + 2.8, t, size=10.8)
    d.arrow(24, 15.8, 24, 10.6, color=P["orange"])
    d.box(3, 2.4, 42, 7.6, P["brown"], ec=P["orange"], lw=2.0)
    d.text(24, 6.2, "여는 쪽이 적힌 함수를 부른다", size=10.8)

    # safetensors: 숫자와 목록
    d.text(76, 43.4, "safetensors: 숫자가 적혀 있다", size=11.8, weight="bold")
    d.box(55, 16.4, 42, 23.6, P["bg"], lw=1.8)
    d.text(57.6, 37.4, "앞머리", size=9.8, color=P["dim"], ha="left")
    for i, t in enumerate(("이름\nweight", "종류\nF32", "모양\n2 x 3", "위치\n0~24")):
        x = 57.4 + i * 9.35
        d.box(x, 27.8, 9.1, 7.6, P["blue"], lw=1.0)
        d.text(x + 4.55, 31.6, t, size=10)
    d.text(57.6, 25.4, "나머지", size=9.8, color=P["dim"], ha="left")
    for i in range(6):
        x = 57.4 + i * 6.23
        d.box(x, 18.2, 6.0, 5.2, P["gray"], lw=1.0)
        d.text(x + 3.0, 20.8, f"{i}.0", size=10.4)
    d.arrow(76, 15.8, 76, 10.6)
    d.box(55, 2.4, 42, 7.6, P["bg"], ec=P["accent"], lw=2.0)
    d.text(76, 6.2, "여는 쪽이 숫자를 옮겨 담는다", size=10.8)


diagram("26-file-formats", draw, w=10.2, h=4.6, ymax=46)
