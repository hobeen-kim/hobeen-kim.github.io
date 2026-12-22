"""CH33 5절 농사 비서 화면에 붙는 두 가지 알림 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 화면 틀
    d.box(20, 1.6, 44, 33.6, P["chip"], r=0.05)
    d.text(42, 33.0, "농사 비서", size=11.4, weight="bold")
    # 미리 알리기
    d.box(22, 26.4, 40, 4.4, P["bg"], ec=P["accent"], lw=1.8)
    d.text(42, 28.6, "이 비서는 생성형 AI로 답합니다", size=10.4)
    # 물음
    d.box(35, 20.0, 27, 4.2, P["gray"])
    d.text(48.5, 22.1, "지난주 3번 밭에서 뭐 했지?", size=10)
    # 답
    d.box(22, 8.6, 31, 9.0, P["blue"])
    d.text(37.5, 14.6, "목요일에 준호 님이\n배수로를 정리했습니다", size=10)
    d.box(23.2, 9.4, 28.6, 2.9, P["bg"], ec=P["accent"], lw=1.6)
    d.text(37.5, 10.85, "AI가 만든 답", size=9.4)
    # 입력칸
    d.box(22, 3.2, 40, 3.4, P["bg"])
    d.text(24, 4.9, "물어보기", size=9.6, color=P["dim"], ha="left")
    # 설명
    d.text(68, 29.7, "쓰기 전에 알린다", size=10.8, weight="bold", ha="left")
    d.text(68, 27.2, "법 제31조 1항", size=9.4, color=P["dim"], ha="left")
    d.arrow(67.2, 28.6, 62.8, 28.6)
    d.text(68, 12.0, "결과물에 표시한다", size=10.8, weight="bold", ha="left")
    d.text(68, 9.5, "법 제31조 2항", size=9.4, color=P["dim"], ha="left")
    d.arrow(67.2, 10.9, 52.8, 10.9)


diagram("31-ai-notice", draw, w=9.6, h=4.0, ymax=36.6)
