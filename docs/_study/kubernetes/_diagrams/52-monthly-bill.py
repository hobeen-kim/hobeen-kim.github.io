"""52장 5절: 가장 작은 EKS 클러스터의 한 달 값(서울 리전, 2026년 12월 가격표, 730시간) (light/dark PNG)."""
from _common import diagram

HOURS = 730
ITEMS = [  # 이름, 한 달 값(달러). 단가는 본문의 표와 같다
    ("노드 t3.medium 두 대", 0.052 * HOURS * 2),
    ("컨트롤 플레인", 0.10 * HOURS),
    ("NAT 게이트웨이 하나", 0.059 * HOURS),
    ("로드밸런서(ALB) 하나", 0.0225 * HOURS),
    ("공인 주소 셋", 0.005 * HOURS * 3),
    ("디스크(gp3) 40GB", 0.0912 * 40),
]


def draw(d):
    P = d.P
    ax = d.chart("한 달 값(달러)", rect=(0.215, 0.13, 0.75, 0.85), xlim=(0, 90), ylim=(-0.6, 5.6), yticks=[])
    ax.set_xticks([0, 20, 40, 60, 80])
    for i, (name, value) in enumerate(ITEMS):
        y = len(ITEMS) - 1 - i
        ax.barh(y, value, height=0.46, color=P["accent"] if name == "컨트롤 플레인" else P["edge"], zorder=3)
        ax.text(-1.2, y, name, fontsize=11, color=P["text"], ha="right", va="center")
        ax.text(value + 1, y, f"${value:.0f}", fontsize=11, color=P["text"], ha="left", va="center")
    print(f"  합계 ${sum(v for _, v in ITEMS):.0f}")


diagram("52-monthly-bill", draw, w=10, h=4.2)
