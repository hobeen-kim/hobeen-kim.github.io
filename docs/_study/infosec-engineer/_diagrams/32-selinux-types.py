"""CH32 6절 SELinux가 프로세스의 타입과 파일의 타입을 짝지어 보는 모습 (light/dark PNG)."""
from _common import diagram

FILES = [
    ("/var/www/html/index.html", "httpd_sys_content_t", True),
    ("/home/sora/price.html", "user_home_t", False),
    ("/etc/shadow", "shadow_t", False),
]


def draw(d):
    P = d.P
    d.box(1, 16, 21, 11, P["blue"])
    d.text(11.5, 21.5, "웹 서버 프로세스\nhttpd_t", size=12)
    d.box(36, 12.5, 18, 18, P["gray"], ec=P["accent"], lw=2.2)
    d.text(45, 21.5, "SELinux 정책\n허락한 짝만\n지나간다", size=12)
    d.arrow(22.4, 21.5, 35.6, 21.5)
    d.text(29, 24, "읽기", size=11, color=P["dim"])
    for i, (path, typ, ok) in enumerate(FILES):
        y = 31 - i * 14.5
        d.box(69, y, 30, 10, P["green"] if ok else P["chip"])
        d.text(84, y + 5, f"{path}\n{typ}", size=11.5)
        y0 = 21.5 + (1 - i) * 4.5
        d.arrow(54.4, y0, 68.6, y + 5, color=None if ok else P["orange"], ls="-" if ok else "--")
    d.text(60.4, 33.4, "허용", size=11.5, color=P["accent"])
    d.text(61.6, 23.6, "거부", size=11.5, color=P["orange"])
    d.text(60.4, 9.6, "거부", size=11.5, color=P["orange"])


diagram("32-selinux-types", draw, w=11.5, h=4.7, ymax=43)
