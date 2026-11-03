"""8장 6절 LAG는 앞 행의 값을 한 칸 내려 받고, LEAD는 뒤 행의 값을 한 칸 올려 받는다 (light/dark PNG)."""
from _common import diagram

MONTHS = [("2026-01", "80,000"), ("2026-02", "120,000"), ("2026-03", "80,000"),
          ("2026-04", "60,000"), ("2026-05", "150,000")]


def draw(d):
    P = d.P
    n = len(MONTHS)
    top = 36.0
    step = 7.0
    cx = {"month": 10, "lag": 36, "cur": 62, "lead": 88}
    heads = [("month", "month (ORDER BY)"), ("lag", "LAG(total_amount)"),
             ("cur", "total_amount"), ("lead", "LEAD(total_amount)")]
    for key, label in heads:
        d.text(cx[key], 43.5, label, size=10.5, weight="bold",
               color=P["accent"] if key in ("lag", "lead") else P["dim"])

    for i, (m, v) in enumerate(MONTHS):
        y = top - i * step
        d.box(cx["month"] - 8, y - 2.4, 16, 4.8, P["gray"])
        d.text(cx["month"], y, m, size=10)
        d.box(cx["cur"] - 9, y - 2.4, 18, 4.8, P["blue"])
        d.text(cx["cur"], y, v, size=10.5, weight="bold")
        # LAG: 앞 행 값이 한 칸 아래로
        lag_val = MONTHS[i - 1][1] if i > 0 else "NULL"
        d.box(cx["lag"] - 9, y - 2.4, 18, 4.8, P["green"] if i > 0 else P["bg"])
        d.text(cx["lag"], y, lag_val, size=10, color=P["text"] if i > 0 else P["orange"])
        # LEAD: 뒤 행 값이 한 칸 위로
        lead_val = MONTHS[i + 1][1] if i < n - 1 else "NULL"
        d.box(cx["lead"] - 9, y - 2.4, 18, 4.8, P["purple"] if i < n - 1 else P["bg"])
        d.text(cx["lead"], y, lead_val, size=10,
               color=P["text"] if i < n - 1 else P["orange"])

    # 화살표: total_amount[i] → LAG[i+1], total_amount[i] → LEAD[i-1]
    for i in range(n):
        y = top - i * step
        if i < n - 1:
            d.arrow(cx["cur"] - 9.3, y - 0.8, cx["lag"] + 9.3, y - step + 0.8,
                    color=P["accent"], lw=1.4)
        if i > 0:
            d.arrow(cx["cur"] + 9.3, y + 0.8, cx["lead"] - 9.3, y + step - 0.8,
                    color=P["violet"], lw=1.4)

    d.text(cx["lag"], 2.0, "앞 행 없음 → NULL", size=9, color=P["dim"])
    d.text(cx["lead"], 2.0, "뒤 행 없음 → NULL", size=9, color=P["dim"])


diagram("08-lag-lead", draw, w=12, h=5.6, xmax=100, ymax=47)
