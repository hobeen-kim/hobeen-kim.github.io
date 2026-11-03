"""9장 2절 뷰는 저장된 SELECT다: 조회할 때마다 정의된 쿼리가 원래 테이블에서 실행된다(옛 mermaid) (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax

    d.box(1, 15, 15, 10, P["chip"])
    d.text(8.5, 20, "사용자", size=11, weight="bold")

    # 뷰: 데이터 없이 쿼리만 저장
    d.box(28, 11, 27, 18, P["green"], lw=2.0)
    d.text(41.5, 25.2, "뷰 v_emp_dept", size=11.5, weight="bold")
    d.box(30.5, 13, 22, 8.5, P["chip"])
    d.text(41.5, 19.2, "SELECT ... FROM employees e", size=8.2, color=P["dim"])
    d.text(41.5, 15.4, "LEFT JOIN departments d ...", size=8.2, color=P["dim"])
    d.arrow(16.3, 20, 27.7, 20, color=P["accent"], lw=2.0)
    d.text(22, 23.6, "SELECT * FROM\nv_emp_dept", size=8.5, color=P["accent"])

    # 원래 테이블 두 개
    d.box(66, 22, 21, 7.5, P["blue"])
    d.text(76.5, 25.75, "employees", size=10.5, weight="bold")
    d.box(66, 11, 21, 7.5, P["blue"])
    d.text(76.5, 14.75, "departments", size=10.5, weight="bold")
    d.arrow(55.3, 23, 65.7, 25.5, color=P["edge"], lw=1.6)
    d.arrow(55.3, 17, 65.7, 14.5, color=P["edge"], lw=1.6)
    d.text(60.5, 7.5, "조회할 때 내부 쿼리 실행", size=9, color=P["dim"])

    # 두 테이블을 묶는 괄호와 결과
    ax.plot([88.5, 90, 90, 88.5], [29.5, 29.5, 11, 11], color=P["accent"], lw=1.8, zorder=6)
    d.box(28, 35, 27, 7, P["gray"])
    d.text(41.5, 38.5, "결과 반환", size=10.5, weight="bold")
    d.arrow(90.0, 30.0, 55.3, 38.5, color=P["accent"], lw=1.6)
    d.arrow(27.7, 38.5, 8.5, 25.3, color=P["accent"], lw=1.6, rad=0.2)


diagram("09-view-virtual-table", draw, w=11, h=5.0, xmax=92, ymax=45)
