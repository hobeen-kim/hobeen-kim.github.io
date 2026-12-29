"""소개 페이지의 학습 로드맵: 62장을 열한 부로 (light/dark PNG)."""
from _common import diagram

BW, TITLE_H, PITCH, PAD = 21.4, 7.4, 3.0, 1.2
XS = [1.6, 26.7, 51.8, 76.9]
GAP = 8.4

PARTS = {
    "box": ("컨테이너", "1~10장", "blue", ["네임스페이스와 cgroup", "이미지 굽기", "네트워크와 볼륨", "컴포즈"]),
    "first": ("쿠버네티스 첫걸음", "11~16장", "blue", ["첫 배포", "클러스터의 부품", "매니페스트", "조정 루프"]),
    "app": ("앱 돌리기", "17~24장", "blue", ["파드와 프로브", "디플로이먼트", "설정과 비밀값", "스테이트풀셋과 잡"]),
    "res": ("자원과 자리", "25~30장", "green", ["요청과 한도", "스케줄러", "자동으로 늘리기"]),
    "net": ("네트워크", "31~38장", "green", ["서비스와 DNS", "게이트웨이 API", "네트워크 폴리시"]),
    "disk": ("저장소", "39~42장", "green", ["볼륨과 PVC", "스냅샷", "DB를 돌릴까"]),
    "sec": ("보안", "43~47장", "green", ["인증과 RBAC", "파드를 단단하게", "이미지와 비밀값"]),
    "ops": ("클러스터 돌보기", "48~52장", "brown", ["kubeadm", "판 올리기", "etcd 되살리기"]),
    "ship": ("배포와 관찰", "53~57장", "brown", ["헬름과 Kustomize", "GitOps", "문제 해결"]),
    "ext": ("쿠버네티스 넓히기", "58~61장", "brown", ["CRD와 오퍼레이터", "서비스 메시", "여러 클러스터"]),
    "all": ("종합", "62장", "gray", ["빈 클러스터에", "새싹농장 올리기"]),
}


def box_h(key):
    return TITLE_H + len(PARTS[key][3]) * PITCH + PAD


H1, H2, H3 = box_h("box"), box_h("res"), box_h("ops")
YMAX = 1.0 + H3 + GAP + H2 + GAP + H1 + 1.0


def group(d, key, x, mid):
    title, chapters, color, lines = PARTS[key]
    P, h = d.P, box_h(key)
    top = mid + h / 2
    d.box(x, top - h, BW, h, P[color])
    d.text(x + BW / 2, top - 2.3, title, size=12.3, weight="bold")
    d.text(x + BW / 2, top - 5.1, chapters, size=10.5, color=P["accent"])
    for i, s in enumerate(lines):
        d.text(x + BW / 2, top - TITLE_H - PITCH * (i + 0.5), s, size=10.6)


def draw(d):
    P = d.P
    m3 = 1.0 + H3 / 2
    m2 = 1.0 + H3 + GAP + H2 / 2
    m1 = 1.0 + H3 + GAP + H2 + GAP + H1 / 2
    mid_x = [(XS[0] + XS[1]) / 2, (XS[1] + XS[2]) / 2, (XS[2] + XS[3]) / 2]
    # 1~3부는 가운데로 모아 놓는다
    for k, x in zip(("box", "first", "app"), mid_x):
        group(d, k, x, m1)
    for a, b in zip(mid_x, mid_x[1:]):
        d.arrow(a + BW + 0.2, m1, b - 0.2, m1)
    for k, x in zip(("res", "net", "disk", "sec"), XS):
        group(d, k, x, m2)
    for k, x in zip(("ops", "ship", "ext", "all"), XS):
        group(d, k, x, m3)
    # 4~7부를 묶는 테두리
    pad = 1.0
    x0, x1 = XS[0] - pad, XS[3] + BW + pad
    y0, y1 = m2 - H2 / 2 - pad, m2 + H2 / 2 + pad
    d.ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=P["dim"], lw=1.2, ls=(0, (5, 4)), zorder=1)
    app_x = mid_x[2] + BW / 2
    d.arrow(app_x, m1 - H1 / 2 - 0.4, app_x, y1 + 0.2)
    d.text(x0 + 0.4, y1 + 1.7, "순서를 바꿔 읽어도 되는 네 부", size=11, color=P["dim"], ha="left")
    ops_x = XS[0] + BW / 2
    d.arrow(ops_x, y0 - 0.2, ops_x, m3 + H3 / 2 + 0.4)
    for a, b in zip(XS, XS[1:]):
        d.arrow(a + BW + 0.2, m3, b - 0.2, m3)


diagram("readme-roadmap", draw, w=9.8, h=YMAX * 0.128, ymax=YMAX)
