"""부록 Spring Boot 3절: 앱 포트의 일꾼이 모두 묶여도 관리 포트는 UP이라고 답한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 26, 17, 9, P["gray"])
    d.text(10.5, 30.5, "농장주", size=11)
    d.box(2, 7, 17, 9, P["gray"])
    d.text(10.5, 11.5, "kubelet", size=11)
    d.box(45, 2, 53, 38.5, P["chip"])
    d.text(47, 37.7, "spring-api 파드", size=10, ha="left", color=P["dim"])
    d.box(48, 23, 47, 11.5, P["blue"], ec=P["orange"], lw=2.4)
    d.text(71.5, 28.7, "8080 톰캣\n일꾼이 모두 답을 기다리느라 묶였다", size=10.5)
    d.box(48, 5.5, 47, 11.5, P["blue"])
    d.text(71.5, 11.2, "8081 톰캣 (액추에이터)\n일꾼이 따로 있어 한가하다", size=10.5)
    d.arrow(19.8, 30.5, 47.2, 30.5, color=P["orange"])
    d.text(32, 33.2, "/  →  답이 없다", size=10, color=P["orange"])
    d.arrow(19.8, 11.5, 47.2, 11.5)
    d.text(32, 14.2, "준비됐나  →  UP", size=10, color=P["accent"])


diagram("appendix-spring-boot-ports", draw, w=10.5, h=4.3, ymax=42.5)
