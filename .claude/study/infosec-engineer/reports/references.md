# 참고 자료 부록 보고

## 쓴 파일

- docs/_study/infosec-engineer/appendix-references.md (363줄, 항목 211개, 바깥 링크 351개). 1~96장과 exam-guide.md의 바깥 링크 1,409개(겹친 것을 빼면 1,241개, 절 앵커까지 떼면 1,208개)에서 골랐다.
- 장 번호는 손으로 적지 않고 본문의 링크에서 셌다. 같은 문서가 두 주소로 걸린 것(SP 800-162의 안내 쪽과 PDF처럼)은 합쳐 셌다.

## 실행해서 확인한 것

- 2026-12-24에 본문의 바깥 링크 1,208개를 curl(꾸미지 않은 기본 요청)로 모두 열었다. 1,141개가 열렸고 **404는 없다**.
- RFC 158개는 rfc-editor.org의 JSON으로 제목과 폐기 여부를 보았다. 부록에 실은 것 가운데 새 번호로 바뀐 것은 TLS 1.2(5246)뿐이고, 1.3과 나란히 적었다.
- 절까지 가리키는 링크(rfc-editor, httpd, nginx, man7, w3 등 52쪽)의 앵커가 모두 그 쪽에 있다.
- 본문에 없던 주소 11개는 열어서 제목을 보았다: KISA 소프트웨어 개발 보안 가이드(2060204, postSeq=5), OWASP Cheat Sheet Series, Wireshark 사용 설명서, Wireshark SampleCaptures, Snort 3 Rule Writing Guide, MITRE ATT&CK, NIST CSF 2.0, 보호나라 보안공지, KISA 아카데미, Handbook of Applied Cryptography와 OSTEP의 첫 화면(본문은 장마다의 PDF를 걸었다).

## 열리지 않는 링크

아래 다섯은 curl과 WebFetch에 모두 답이 없다. 첫 화면도 답이 없으니 주소가 틀린 것이 아니라 누리집이나 이 컴퓨터의 회선 문제일 수 있다. 브라우저로 한 번 열어 보고 그래도 안 되면 바꾼다.

| 파일:줄 | 주소 | 비고 |
|---|---|---|
| 03-crypto-basics.md:275 | ettrends.etri.re.kr의 DRM 논문 PDF | 응답 없음 |
| 25-malware.md:76 | terms.tta.or.kr의 용어 풀이 | 연결이 끊긴다. 집필 때도 열지 못했다 |
| 31-unix-basics.md:66 | www.gnu.org의 bash 설명서 | man7.org의 bash(1)로 바꿀 수 있다(열린다) |
| 31-unix-basics.md:420 | www.gnu.org의 GRUB 설명서 | verify-25-31 때도 답이 없었다 |
| 32-unix-permissions.md:398 | www.gnu.org의 coreutils 설명서 | 위와 같은 누리집 |

자동 요청을 거절해 확인하지 못한 것(깨졌다는 뜻이 아니다): iso.org 넷(16-new-crypto.md:236의 둘, 16-new-crypto.md:244, 85-risk-identification.md:62). 부록에는 넣지 않았다.

curl은 거절하지만 WebFetch로는 열리는 곳(다시 점검할 때 깨진 링크로 세지 않는다): www.kisa.or.kr, seed.kisa.or.kr, isms-p.or.kr, readthedocs의 넷(BIND, YARA, Suricata, plaso), techcommunity.microsoft.com, manrs.org, www.copyright.or.kr, www.sei.cmu.edu, koreascience(느리다). 부록에 실은 것은 모두 열어 보았고, 나머지는 누리집마다 하나만 열어 보았다. byline.network(41-apt-zero-trust.md:276)는 403이고 이번에 다시 열지 않았다. 집필 때는 열렸다(reports/41-63-64.md).

## 열리지만 주소가 옮겨진 링크

지금은 새 주소로 넘어간다. 급하지 않다.

- 48-router-security.md:112 시스코의 protecting-secrets, 50-wireless-lan.md:157 시스코의 WPA3 안내
- 40-ai-iot.md:296 isa.org의 62443, 41-apt-zero-trust.md:183 cisa.gov/sbom, 81-digital-forensics.md:252 NIST의 NSRL
- 74-api-waf.md:101 owasp.org의 API Top 10(api-security.owasp.org로), 73-secure-development.md:83 wiki.owasp.org의 CLASP(archive.owasp.org로)
- 77-database-security.md:197, 320, 373 mariadb.com/kb(mariadb.com/docs로)
- 78-ecommerce.md:164 emvco의 3-D Secure, 78-ecommerce.md:179 PCI의 자주 묻는 질문
- 27-client-security.md:154, 30-windows-hardening.md:67과 99 support.microsoft.com

## 고친 사실과 근거

없음. 다른 장은 고치지 않았다.

## 본문에서 빼고 부록에만 남긴 것

- "더 공부할 때"의 여덟은 본문이 쓰지 않은 자료다. 소프트웨어 개발 보안 가이드의 20항목과 49개는 facts-app.md의 F절과 보안뉴스 기사로 확인했고 PDF는 열지 못했다.
- 넣지 않은 것: 공격 방법을 자세히 푼 곳(KRACK, FragAttacks, Dragonblood, DROWN, BREACH, Logjam, SWEET32, Dirty COW, 반환 지향 프로그래밍 논문, 블루버그)과 신문 기사.

## 확인하지 못한 사실

- 침해사고 대응 안내서의 "2026년 10월 1일"은 첨부 파일의 이름(261001)에서 읽은 것이라, 글에도 파일 이름의 날짜라고 적었다.

## 사전에 넣을 용어

없음

## 다른 장이 맞춰야 하는 것

- 97, 99장은 아직 없어 세지 않았고 98장에는 바깥 링크가 없다. 97장이 부록에 있는 문서를 걸면 그 줄의 괄호에 97을 더한다.
- 본문의 링크를 바꾸면 부록의 같은 줄도 바꾼다.

## 남긴 린트 항목과 이유

없음(ERROR 0, WARN 0)
