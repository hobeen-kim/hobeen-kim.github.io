import { viteBundler } from '@vuepress/bundler-vite'
import { defaultTheme } from '@vuepress/theme-default'
import { defineUserConfig } from 'vuepress'
import {getPosts} from "./utils/posts.js";
import fs from 'fs'
import path from 'path'
import {getCategories} from "./utils/categories.js";
import {getLogs} from "./utils/logs.js";
import {getBooks} from "./utils/books.js";
import {getStudies} from "./utils/studies.js";
import { withDeepCounts } from "./utils/deepSections.js";
import { glossaryPlugin } from './plugins/markdown-glossary.js'
import { quizPlugin } from './plugins/markdown-quiz.js'
import { glossaries, glossaryScopes } from './data/glossary/index.js'
import redirects from './data/redirects.js'

const SITE_URL = 'https://hobeen-kim.github.io'

const redirectPage = (newPath) => `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>옮긴 글</title>
<meta http-equiv="refresh" content="0; url=${newPath}.html">
<link rel="canonical" href="${SITE_URL}${newPath}">
<script>location.replace(${JSON.stringify(`${newPath}.html`)} + location.hash)</script>
</head>
<body>
<p>이 글은 <a href="${newPath}.html">새 위치</a>로 옮겼다.</p>
</body>
</html>
`

const theme = {
  extends: defaultTheme({
    // 네비게이션 바 설정
    navbar: [
      {
        text: '글',
        children: [
          {
            text: '모두',
            link: '/posts/',
          },
          {
            text: '아키텍처',
            link: '/posts/architecture/',
          },
          {
            text: '기술',
            link: '/posts/tech/',
          },
          {
            text: '자바',
            link: '/posts/java/',
          },
          {
            text: '스프링',
            link: '/posts/spring/',
          },
          {
            text: '인프라',
            link: '/posts/infra/',
          },
          {
            text: '카프카',
            link: '/posts/kafka/',
          },
          {
            text: '데이터베이스',
            link: '/posts/database/',
          },
          {
            text: '컨퍼런스',
            link: '/posts/conference/',
          },
          {
            text: '개발 문화',
            link: '/posts/culture/',
          },
        ],
      },
      {
        text: '책',
        link: '/books/',
      },
      // 짧은 글: 네비게이션에서만 숨김 (/logs/ 페이지와 글은 유지)
      // {
      //   text: '짧은 글',
      //   link: '/logs/',
      // },
      {
        text: '공부하기',
        link: '/study/',
      },
      {
        text: '이력서',
        link: '/resume/',
      },
    ],
    // 테마 설정 추가
    colorMode: 'auto',
    colorModeSwitch: true,
    //favicon
    head: [
      ['link', { rel: 'icon', href: '/images/favicon.ico' }]
    ],
    sidebarDepth: 0,
    sidebar: withDeepCounts({
      '/study/agisostack/': [
        {
          text: 'AgIsoStack++ 시작하기',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/agisostack/' },
            { text: 'CH1. AgIsoStack++ 개요', link: '/study/agisostack/01-overview' },
            { text: 'CH2. ISOBUS 핵심 개념', link: '/study/agisostack/02-isobus-concepts' },
            { text: 'CH3. Control Function과 NAME', link: '/study/agisostack/03-control-function-name' },
            { text: 'CH4. 전송 계층 개념', link: '/study/agisostack/04-transport-concepts' },
          ],
        },
        {
          text: '설치와 빌드',
          collapsible: false,
          children: [
            { text: 'CH5. 설치와 프로젝트 통합', link: '/study/agisostack/05-installation' },
            { text: 'CH6. 개발자 가이드', link: '/study/agisostack/06-developer-guide' },
          ],
        },
        {
          text: '기본 통신',
          collapsible: false,
          children: [
            { text: 'CH7. ISOBUS Hello World', link: '/study/agisostack/07-hello-world' },
            { text: 'CH8. 메시지 수신', link: '/study/agisostack/08-receiving-messages' },
            { text: 'CH9. 목적지 지정 통신', link: '/study/agisostack/09-adding-destination' },
            { text: 'CH10. 전송 계층 사용하기', link: '/study/agisostack/10-transport-layer' },
            { text: 'CH11. PGN 요청', link: '/study/agisostack/11-pgn-requests' },
            { text: 'CH12. 디버그 로깅', link: '/study/agisostack/12-debug-logging' },
          ],
        },
        {
          text: '애플리케이션 계층',
          collapsible: false,
          children: [
            { text: 'CH13. Virtual Terminal 클라이언트', link: '/study/agisostack/13-virtual-terminal' },
            { text: 'CH14. Task Controller와 DDOP', link: '/study/agisostack/14-tc-ddop' },
            { text: 'CH15. Task Controller 클라이언트', link: '/study/agisostack/15-tc-client' },
            { text: 'CH16. 작업기 메시지와 ISB', link: '/study/agisostack/16-implement-messages' },
          ],
        },
        {
          text: '하드웨어와 이식',
          collapsible: false,
          children: [
            { text: 'CH17. HardwareInterface', link: '/study/agisostack/17-hardware-interface' },
            { text: 'CH18. ESP32와 PlatformIO', link: '/study/agisostack/18-esp32-platformio' },
          ],
        },
        {
          text: '레퍼런스',
          collapsible: false,
          children: [
            { text: 'CH19. API 구조 훑어보기', link: '/study/agisostack/19-api-reference' },
            { text: 'FAQ·릴리스·라이선스', link: '/study/agisostack/appendix-faq' },
            { text: '참고 자료', link: '/study/agisostack/appendix-references' },
          ],
        },
      ],
      '/study/isobus/': [
        {
          text: '통신과 CAN 기초',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/isobus/' },
            { text: 'CH1. 통신의 기초', link: '/study/isobus/01-communication-basics' },
            { text: 'CH2. CAN 통신 입문', link: '/study/isobus/02-can-intro' },
            { text: 'CH3. CAN 물리 계층', link: '/study/isobus/03-can-physical' },
            { text: 'CH4. CAN 데이터 프레임', link: '/study/isobus/04-can-data-frame' },
            { text: 'CH5. CAN 중재와 우선순위', link: '/study/isobus/05-can-arbitration' },
            { text: 'CH6. CAN 에러 처리', link: '/study/isobus/06-can-error' },
            { text: 'CH7. CAN FD', link: '/study/isobus/07-can-fd' },
          ],
        },
        {
          text: 'SAE J1939',
          collapsible: false,
          children: [
            { text: 'CH8. J1939 입문', link: '/study/isobus/08-j1939-intro' },
            { text: 'CH9. J1939 메시지 구조', link: '/study/isobus/09-j1939-message' },
            { text: 'CH10. 요청과 응답', link: '/study/isobus/10-j1939-request-ack' },
            { text: 'CH11. Request2·Transfer와 응답 규칙', link: '/study/isobus/11-j1939-request2-timing' },
            { text: 'CH12. 주소와 NAME', link: '/study/isobus/12-j1939-address-name' },
            { text: 'CH13. 주소 클레임', link: '/study/isobus/13-j1939-address-claim' },
            { text: 'CH14. NAME 관리와 네트워크 초기화', link: '/study/isobus/14-name-management-init' },
            { text: 'CH15. TP 기초: BAM과 CMDT', link: '/study/isobus/15-tp-bam-cmdt' },
            { text: 'CH16. TP 연결 규칙과 타이머', link: '/study/isobus/16-tp-connection-rules' },
            { text: 'CH17. ETP', link: '/study/isobus/17-etp' },
          ],
        },
        {
          text: 'ISOBUS 개요와 네트워크',
          collapsible: false,
          children: [
            { text: 'CH18. ISOBUS 개요', link: '/study/isobus/18-isobus-overview' },
            { text: 'CH19. ISO 11783 네트워크 요구사항', link: '/study/isobus/19-isobus-part1-requirements' },
            { text: 'CH20. ISOBUS 네트워크 구성', link: '/study/isobus/20-isobus-network-topology' },
            { text: 'CH21. NIU와 네트워크 계층', link: '/study/isobus/21-niu-network-layer' },
          ],
        },
        {
          text: '트랙터와 작업기 메시지',
          collapsible: false,
          children: [
            { text: 'CH22. 트랙터 ECU(TECU)', link: '/study/isobus/22-tractor-ecu' },
            { text: 'CH23. 트랙터-작업기 메시지 입문', link: '/study/isobus/23-implement-messages-basics' },
            { text: 'CH24. 히치·PTO·밸브와 작업기 제어', link: '/study/isobus/24-hitch-pto-valve-control' },
            { text: 'CH25. 설정·안전 메시지', link: '/study/isobus/25-settings-safety-messages' },
          ],
        },
        {
          text: '네트워크 관리와 진단',
          collapsible: false,
          children: [
            { text: 'CH26. 네트워크 관리와 Working Set', link: '/study/isobus/26-isobus-network-mgmt' },
            { text: 'CH27. 진단 (1): ECU 식별', link: '/study/isobus/27-diagnostics-identification' },
            { text: 'CH28. 진단 (2): DM1·FMI', link: '/study/isobus/28-diagnostics-dm-fmi' },
          ],
        },
        {
          text: 'Virtual Terminal (VT)',
          collapsible: false,
          children: [
            { text: 'CH29. VT 기초', link: '/study/isobus/29-vt-basics' },
            { text: 'CH30. VT 화면과 기술 데이터', link: '/study/isobus/30-vt-display-technical-data' },
            { text: 'CH31. VT 연결 관리', link: '/study/isobus/31-vt-connection' },
            { text: 'CH32. 오브젝트 풀 기초', link: '/study/isobus/32-vt-object-pool-basics' },
            { text: 'CH33. 오브젝트 레코드', link: '/study/isobus/33-vt-object-records' },
            { text: 'CH34. 배치·User-Layout·색', link: '/study/isobus/34-vt-layout-color' },
            { text: 'CH35. 풀 전송과 문자 집합', link: '/study/isobus/35-vt-pool-transfer-charset' },
            { text: 'CH36. VT 명령어 기초', link: '/study/isobus/36-vt-commands-basics' },
            { text: 'CH37. VT 명령 세부', link: '/study/isobus/37-vt-command-details' },
            { text: 'CH38. 매크로와 입력 처리', link: '/study/isobus/38-vt-macro-input' },
            { text: 'CH39. 경보와 활성화 메시지', link: '/study/isobus/39-vt-alarm-activation' },
            { text: 'CH40. 보조 입력(AUX)', link: '/study/isobus/40-vt-aux' },
          ],
        },
        {
          text: 'Task Controller (TC)',
          collapsible: false,
          children: [
            { text: 'CH41. TC 기초', link: '/study/isobus/41-tc-basics' },
            { text: 'CH42. 태스크와 시간 기록', link: '/study/isobus/42-tc-task' },
            { text: 'CH43. TC 연결 관리', link: '/study/isobus/43-tc-connection' },
            { text: 'CH44. 다중 TC·DL·기능성', link: '/study/isobus/44-tc-multi-dl-functionality' },
            { text: 'CH45. 프로세스 데이터 기초', link: '/study/isobus/45-tc-process-data-basics' },
            { text: 'CH46. 명령 니블과 PDACK', link: '/study/isobus/46-tc-commands-pdack' },
            { text: 'CH47. Totals·로깅·Peer Control', link: '/study/isobus/47-tc-totals-logging-peer' },
            { text: 'CH48. DDOP 기초', link: '/study/isobus/48-ddop-basics' },
            { text: 'CH49. DDOP 바이트 구성', link: '/study/isobus/49-ddop-bytes' },
            { text: 'CH50. DDOP 전송과 설계 점검', link: '/study/isobus/50-ddop-commands-design' },
          ],
        },
        {
          text: 'File Server와 Sequence Control',
          collapsible: false,
          children: [
            { text: 'CH51. File Server 기초', link: '/study/isobus/51-file-server-basics' },
            { text: 'CH52. File Server 세부', link: '/study/isobus/52-file-server-details' },
            { text: 'CH53. Sequence Control 기초', link: '/study/isobus/53-sequence-control-basics' },
            { text: 'CH54. Sequence Control 세부', link: '/study/isobus/54-sequence-control-details' },
          ],
        },
        {
          text: '종합 실습',
          collapsible: false,
          children: [
            { text: 'CH55. 종합 실습 (1)', link: '/study/isobus/55-practice-log-vt-tc' },
            { text: 'CH56. 종합 실습 (2): ISOXML', link: '/study/isobus/56-practice-isoxml' },
            { text: 'CH57. 종합 실습 (3): 바이너리 파일', link: '/study/isobus/57-practice-binary-files' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어 사전', link: '/study/isobus/appendix-glossary' },
            { text: 'PGN과 SPN 목록', link: '/study/isobus/appendix-pgn-spn' },
            { text: 'DDI 목록', link: '/study/isobus/appendix-ddi' },
            { text: 'AEF 기능 단위', link: '/study/isobus/appendix-aef-functionalities' },
            { text: '흔한 실수와 문제 해결', link: '/study/isobus/appendix-troubleshooting' },
            { text: '참고 자료', link: '/study/isobus/appendix-references' },
          ],
        },
        {
          text: 'ISO 11783 표준 정리',
          collapsible: true,
          children: [
            { text: 'Part 1. General standard', link: '/study/isobus/appendix-iso-part01' },
            { text: 'Part 3. Data link layer', link: '/study/isobus/appendix-iso-part03' },
            { text: 'Part 4. Network layer', link: '/study/isobus/appendix-iso-part04' },
            { text: 'Part 5. Network management', link: '/study/isobus/appendix-iso-part05' },
            { text: 'Part 6. Virtual terminal', link: '/study/isobus/appendix-iso-part06' },
            { text: 'Part 6. 코드표와 기본 오브젝트', link: '/study/isobus/appendix-iso-part06-objects-1' },
            { text: 'Part 6. 속성, 창, 확장 오브젝트', link: '/study/isobus/appendix-iso-part06-objects-2' },
            { text: 'Part 6. 전송, 저장, 명령', link: '/study/isobus/appendix-iso-part06-commands' },
            { text: 'Part 6. 상태, 활성화, 보조 입력', link: '/study/isobus/appendix-iso-part06-messages' },
            { text: 'Part 7. Implement messages', link: '/study/isobus/appendix-iso-part07' },
            { text: 'Part 7. 메시지와 2018년 개정', link: '/study/isobus/appendix-iso-part07-messages' },
            { text: 'Part 8. Power train messages', link: '/study/isobus/appendix-iso-part08' },
            { text: 'Part 9. Tractor ECU', link: '/study/isobus/appendix-iso-part09' },
            { text: 'Part 10. Task controller', link: '/study/isobus/appendix-iso-part10' },
            { text: 'Part 10. ISOXML 요소', link: '/study/isobus/appendix-iso-part10-xml' },
            { text: 'Part 10. 링크, TC 기능, DDOP 예', link: '/study/isobus/appendix-iso-part10-ddop' },
            { text: 'Part 11. Data dictionary', link: '/study/isobus/appendix-iso-part11' },
            { text: 'Part 12. Diagnostics services', link: '/study/isobus/appendix-iso-part12' },
            { text: 'Part 13. File server', link: '/study/isobus/appendix-iso-part13' },
            { text: 'Part 14. Sequence control', link: '/study/isobus/appendix-iso-part14' },
          ],
        },
      ],
      '/study/smart-agriculture/': [
        {
          text: '왜, 무엇을',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/smart-agriculture/' },
            { text: 'CH1. 스마트농업이란', link: '/study/smart-agriculture/01-what-is-it' },
            { text: 'CH2. 숫자로 보는 농촌', link: '/study/smart-agriculture/02-rural-numbers' },
            { text: 'CH3. 작물은 무엇으로 자라나', link: '/study/smart-agriculture/03-how-crops-grow' },
            { text: 'CH4. 기술 지도', link: '/study/smart-agriculture/04-technology-map' },
          ],
        },
        {
          text: '재기: 센서와 통신',
          collapsible: false,
          children: [
            { text: 'CH5. 흙 속의 물 재기: 토양 센서', link: '/study/smart-agriculture/05-soil-sensors' },
            { text: 'CH6. 공기와 빛 재기: 기상과 생육 센서', link: '/study/smart-agriculture/06-climate-sensors' },
            { text: 'CH7. 밭에서 데이터를 보내는 길', link: '/study/smart-agriculture/07-field-wireless' },
            { text: 'CH8. 게이트웨이에서 서버까지', link: '/study/smart-agriculture/08-gateway-mqtt' },
            { text: 'CH9. 센서 값을 믿어도 될까', link: '/study/smart-agriculture/09-trust-sensor-data' },
          ],
        },
        {
          text: '하늘에서 보기',
          collapsible: false,
          children: [
            { text: 'CH10. 잎은 무슨 빛을 되돌려 보내나', link: '/study/smart-agriculture/10-reflectance-ndvi' },
            { text: 'CH11. 위성으로 밭 보기', link: '/study/smart-agriculture/11-satellite' },
          ],
        },
        {
          text: '위치와 기계',
          collapsible: false,
          children: [
            { text: 'CH13. 내 위치를 아는 법: GNSS', link: '/study/smart-agriculture/13-gnss' },
            { text: 'CH14. 몇 센티미터로 맞추기: RTK와 보정 신호', link: '/study/smart-agriculture/14-rtk' },
            { text: 'CH15. 자동조향', link: '/study/smart-agriculture/15-auto-steering' },
            { text: 'CH16. CAN과 ISOBUS', link: '/study/smart-agriculture/16-can-isobus' },
            { text: 'CH17. 농기계가 보내오는 데이터: 텔레매틱스', link: '/study/smart-agriculture/17-telematics' },
          ],
        },
        {
          text: '정밀농업과 물',
          collapsible: false,
          children: [
            { text: 'CH18. 밭은 고르지 않다', link: '/study/smart-agriculture/18-field-variability' },
            { text: 'CH19. 처방 지도와 변량 살포', link: '/study/smart-agriculture/19-variable-rate' },
            { text: 'CH20. 물은 얼마나 줘야 하나', link: '/study/smart-agriculture/20-crop-water' },
            { text: 'CH21. 스스로 물 주는 밭', link: '/study/smart-agriculture/21-auto-irrigation' },
          ],
        },
        {
          text: '온실과 축사',
          collapsible: false,
          children: [
            { text: 'CH22. 온실 안의 날씨', link: '/study/smart-agriculture/22-greenhouse-climate' },
            { text: 'CH23. 온실 제어기', link: '/study/smart-agriculture/23-greenhouse-control' },
            { text: 'CH24. 흙 없이 기르기: 양액', link: '/study/smart-agriculture/24-hydroponics' },
            { text: 'CH25. 식물공장과 수직농장', link: '/study/smart-agriculture/25-plant-factory' },
            { text: 'CH26. 축사의 센서와 로봇', link: '/study/smart-agriculture/26-smart-livestock' },
          ],
        },
        {
          text: '스스로 움직이는 기계',
          collapsible: false,
          children: [
            { text: 'CH27. 자율주행 농기계', link: '/study/smart-agriculture/27-autonomous-machinery' },
            { text: 'CH28. 밭을 빠짐없이 도는 길', link: '/study/smart-agriculture/28-path-planning' },
            { text: 'CH29. 사람이 없을 때의 안전', link: '/study/smart-agriculture/29-field-safety' },
            { text: 'CH31. 풀 뽑고 열매 따는 로봇', link: '/study/smart-agriculture/31-field-robots' },
          ],
        },
        {
          text: '자료로 정하기',
          collapsible: false,
          children: [
            { text: 'CH32. 병든 잎을 알아보는 눈', link: '/study/smart-agriculture/32-disease-vision' },
            { text: 'CH33. 얼마나 거둘까: 생육과 수확 예측', link: '/study/smart-agriculture/33-yield-forecast' },
            { text: 'CH34. 농장의 장부: FMIS와 데이터 표준', link: '/study/smart-agriculture/34-fmis-data' },
          ],
        },
        {
          text: '현실과 종합',
          collapsible: false,
          children: [
            { text: 'CH35. 얼마가 들고 얼마를 버나', link: '/study/smart-agriculture/35-cost-benefit' },
            { text: 'CH36. 표준과 생태계', link: '/study/smart-agriculture/36-standards-ecosystem' },
            { text: 'CH37. 종합: 민지네 농장의 세 해 계획', link: '/study/smart-agriculture/37-three-year-plan' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '셈 모음', link: '/study/smart-agriculture/appendix-calculations' },
            { text: '용어 사전', link: '/study/smart-agriculture/appendix-glossary' },
            { text: '참고 자료', link: '/study/smart-agriculture/appendix-references' },
          ],
        },
      ],
      '/study/database/': [
        {
          text: '왜 쓰나',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/database/' },
            { text: 'CH1. 엑셀로 시작한 가게', link: '/study/database/01-why-database' },
            { text: 'CH2. 설치하고 첫 쿼리까지', link: '/study/database/02-first-query' },
            { text: 'CH3. 데이터베이스의 종류', link: '/study/database/03-database-kinds' },
            { text: 'CH4. 스키마와 데이터 독립성', link: '/study/database/04-schema-levels' },
          ],
        },
        {
          text: '테이블 만들기',
          collapsible: false,
          children: [
            { text: 'CH5. 표 하나에 담는 약속: 관계형 모델', link: '/study/database/05-relational-model' },
            { text: 'CH6. 키: 행을 하나로 짚기', link: '/study/database/06-keys' },
            { text: 'CH7. 테이블 만들고 고치기: DDL', link: '/study/database/07-ddl' },
            { text: 'CH8. 알맞은 타입 고르기: 숫자와 글자', link: '/study/database/08-number-text-types' },
            { text: 'CH9. 날짜와 시간, 그 밖의 타입', link: '/study/database/09-date-other-types' },
            { text: 'CH10. 틀린 값이 못 들어오게: 제약 조건', link: '/study/database/10-constraints' },
          ],
        },
        {
          text: 'SQL',
          collapsible: false,
          children: [
            { text: 'CH11. SELECT와 WHERE', link: '/study/database/11-select-where' },
            { text: 'CH12. NULL: 모르는 값', link: '/study/database/12-null' },
            { text: 'CH13. 줄 세우고 잘라 보기', link: '/study/database/13-sort-limit' },
            { text: 'CH14. 값을 다듬는 함수와 CASE', link: '/study/database/14-functions-case' },
            { text: 'CH15. 넣고, 고치고, 지우기: DML', link: '/study/database/15-dml' },
            { text: 'CH16. 묶어서 세기: 집계와 GROUP BY', link: '/study/database/16-aggregation' },
            { text: 'CH17. 테이블 잇기: JOIN', link: '/study/database/17-join' },
            { text: 'CH18. JOIN에서 자주 틀리는 것', link: '/study/database/18-join-pitfalls' },
            { text: 'CH19. 결과를 위아래로 붙이기: 집합 연산', link: '/study/database/19-set-operations' },
            { text: 'CH20. 쿼리 속의 쿼리: 서브쿼리', link: '/study/database/20-subquery' },
            { text: 'CH21. EXISTS와 IN, 그리고 NOT IN의 함정', link: '/study/database/21-exists-in' },
            { text: 'CH22. 이름 붙인 쿼리: CTE와 재귀', link: '/study/database/22-cte-recursive' },
            { text: 'CH23. 순위 매기기: 윈도우 함수', link: '/study/database/23-window-ranking' },
            { text: 'CH24. 누계와 전월 비교: 윈도우 프레임', link: '/study/database/24-window-frame' },
            { text: 'CH25. 뷰와 구체화된 뷰', link: '/study/database/25-views' },
            { text: 'CH26. DB 안에서 도는 코드', link: '/study/database/26-stored-programs' },
            { text: 'CH27. SQL의 뿌리: 관계 대수와 관계 해석', link: '/study/database/27-relational-algebra' },
          ],
        },
        {
          text: '설계',
          collapsible: false,
          children: [
            { text: 'CH28. 무엇을 저장할지 정하기: 개념 설계', link: '/study/database/28-conceptual-design' },
            { text: 'CH29. ERD를 테이블로: 논리 설계', link: '/study/database/29-logical-design' },
            { text: 'CH30. 한 테이블에 다 담으면: 이상 현상과 함수 종속', link: '/study/database/30-functional-dependency' },
            { text: 'CH31. 정규화: 제1정규형에서 BCNF까지', link: '/study/database/31-normalization' },
            { text: 'CH32. 더 나누기와 일부러 겹치기', link: '/study/database/32-beyond-bcnf' },
          ],
        },
        {
          text: '저장 구조와 인덱스',
          collapsible: false,
          children: [
            { text: 'CH33. 페이지와 버퍼 풀', link: '/study/database/33-pages-buffer-pool' },
            { text: 'CH34. 인덱스: 책 뒤의 찾아보기', link: '/study/database/34-btree-index' },
            { text: 'CH35. 클러스터드 인덱스와 기본 키 고르기', link: '/study/database/35-clustered-pk' },
            { text: 'CH36. 여러 컬럼 인덱스와 커버링 인덱스', link: '/study/database/36-composite-covering' },
            { text: 'CH37. 어떤 인덱스를 만들까', link: '/study/database/37-index-design' },
            { text: 'CH38. 다른 모양의 인덱스', link: '/study/database/38-other-indexes' },
            { text: 'CH39. 뜻이 비슷한 것 찾기: 벡터 검색', link: '/study/database/39-vector-search' },
          ],
        },
        {
          text: '쿼리 실행과 튜닝',
          collapsible: false,
          children: [
            { text: 'CH40. 옵티마이저: 길을 고르는 부품', link: '/study/database/40-optimizer' },
            { text: 'CH41. EXPLAIN 읽기', link: '/study/database/41-explain' },
            { text: 'CH42. 예상 말고 실제: EXPLAIN ANALYZE', link: '/study/database/42-explain-analyze' },
            { text: 'CH43. JOIN은 어떻게 실행되나', link: '/study/database/43-join-algorithms' },
            { text: 'CH44. 느린 쿼리 고치기', link: '/study/database/44-query-tuning' },
          ],
        },
        {
          text: '트랜잭션과 동시성',
          collapsible: false,
          children: [
            { text: 'CH45. 트랜잭션: 다 되거나, 하나도 안 되거나', link: '/study/database/45-transaction-acid' },
            { text: 'CH46. 꺼져도 잃지 않는 법: 로그와 회복', link: '/study/database/46-log-recovery' },
            { text: 'CH47. 동시에 실행하면: 이상 현상과 격리 수준', link: '/study/database/47-isolation-levels' },
            { text: 'CH48. MVCC와 스냅샷', link: '/study/database/48-mvcc' },
            { text: 'CH49. 락', link: '/study/database/49-locks' },
            { text: 'CH50. 데드락', link: '/study/database/50-deadlock' },
            { text: 'CH51. 직렬화와 쓰기 스큐', link: '/study/database/51-serializable' },
            { text: 'CH52. 재고와 갱신 손실', link: '/study/database/52-stock-concurrency' },
            { text: 'CH53. 기다리기, 건너뛰기, DB 밖의 락', link: '/study/database/53-lock-wait-queue' },
          ],
        },
        {
          text: '운영과 확장',
          collapsible: false,
          children: [
            { text: 'CH54. 커넥션 풀', link: '/study/database/54-connection-pool' },
            { text: 'CH55. 복제: 같은 데이터를 여러 대에', link: '/study/database/55-replication' },
            { text: 'CH56. 파티셔닝: 큰 테이블 쪼개기', link: '/study/database/56-partitioning' },
            { text: 'CH57. 백업', link: '/study/database/57-backup' },
            { text: 'CH58. 되살리기: 어제 오후 3시로', link: '/study/database/58-restore-pitr' },
            { text: 'CH59. 계정과 권한', link: '/study/database/59-accounts-privileges' },
            { text: 'CH60. SQL 인젝션', link: '/study/database/60-sql-injection' },
            { text: 'CH61. 새도 읽히지 않게: 암호화, 해시, 감사', link: '/study/database/61-encryption-audit' },
            { text: 'CH62. 샤딩: 여러 서버에 나누기', link: '/study/database/62-sharding' },
            { text: 'CH63. 나눠 놓은 데이터의 약속: CAP과 합의', link: '/study/database/63-cap-consensus' },
            { text: 'CH64. 여러 DB에 걸친 거래: 2PC와 사가', link: '/study/database/64-distributed-transaction' },
            { text: 'CH65. 옮겨 담기: 데이터 전환과 정제', link: '/study/database/65-data-migration' },
            { text: 'CH66. 분석용 데이터베이스', link: '/study/database/66-data-warehouse' },
            { text: 'CH67. 큐브와 컬럼 저장소', link: '/study/database/67-olap-columnar' },
          ],
        },
        {
          text: '종합',
          collapsible: false,
          children: [
            { text: 'CH68. 종합: 모종 가게를 처음부터 다시', link: '/study/database/68-capstone' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어 사전', link: '/study/database/appendix-glossary' },
            { text: '참고 자료', link: '/study/database/appendix-references' },
          ],
        },
      ],
      '/study/db-optimization/': [
        {
          text: '쿼리 최적화',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/db-optimization/' },
            { text: 'CH1. 슬로우 쿼리 진단', link: '/study/db-optimization/01-slow-query' },
            { text: 'CH2. 인덱스가 안 타는 경우', link: '/study/db-optimization/02-index-not-used' },
            { text: 'CH3. N+1 쿼리 문제', link: '/study/db-optimization/03-n-plus-one' },
            { text: 'CH4. 쿼리 리팩토링', link: '/study/db-optimization/04-query-refactoring' },
          ],
        },
        {
          text: '스키마 최적화',
          collapsible: false,
          children: [
            { text: 'CH5. Soft Delete와 아카이빙', link: '/study/db-optimization/05-soft-delete' },
            { text: 'CH6. 반정규화 실전', link: '/study/db-optimization/06-denormalization' },
          ],
        },
        {
          text: '인프라 최적화',
          collapsible: false,
          children: [
            { text: 'CH7. 캐시와 Redis', link: '/study/db-optimization/07-cache-redis' },
            { text: 'CH8. 커넥션 관리', link: '/study/db-optimization/08-connection-pool' },
            { text: 'CH9. DB 마이그레이션', link: '/study/db-optimization/09-migration' },
          ],
        },
        {
          text: '모니터링과 운영',
          collapsible: false,
          children: [
            { text: 'CH10. 모니터링 지표', link: '/study/db-optimization/10-monitoring' },
            { text: 'CH11. PostgreSQL 운영', link: '/study/db-optimization/11-postgresql' },
            { text: 'CH12. MySQL InnoDB 튜닝', link: '/study/db-optimization/12-mysql-innodb' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어 사전', link: '/study/database/appendix-glossary' },
          ],
        },
      ],
      '/study/keycloak/': [
        {
          text: '시작하기',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/keycloak/' },
            { text: 'CH1. Keycloak이 맡는 일', link: '/study/keycloak/01-overview' },
            { text: 'CH2. 띄우고 첫 로그인까지', link: '/study/keycloak/02-quickstart' },
            { text: 'CH3. 로그인 한 번으로 보는 핵심 개념', link: '/study/keycloak/03-core-concepts' },
          ],
        },
        {
          text: '사람과 앱 등록하기',
          collapsible: false,
          children: [
            { text: 'CH4. Realm과 Organizations', link: '/study/keycloak/04-realm-organizations' },
            { text: 'CH5. 클라이언트: 앱 등록하기', link: '/study/keycloak/05-clients' },
            { text: 'CH6. 서비스 계정과 클라이언트 인증', link: '/study/keycloak/06-service-account' },
            { text: 'CH7. 사용자와 자격 증명', link: '/study/keycloak/07-users-credentials' },
            { text: 'CH8. 역할과 그룹', link: '/study/keycloak/08-roles-groups' },
          ],
        },
        {
          text: '토큰과 세션',
          collapsible: false,
          children: [
            { text: 'CH9. 토큰에 담을 값 정하기', link: '/study/keycloak/09-client-scope-mapper' },
            { text: 'CH10. 세션과 토큰의 수명', link: '/study/keycloak/10-sessions-tokens' },
            { text: 'CH11. 자원 단위 권한: Authorization Services', link: '/study/keycloak/11-authorization-services' },
            { text: 'CH12. SAML 앱 연결하기', link: '/study/keycloak/12-saml' },
            { text: 'CH13. 토큰 교환과 대리 로그인', link: '/study/keycloak/13-token-exchange' },
          ],
        },
        {
          text: '로그인 흐름과 보안',
          collapsible: false,
          children: [
            { text: 'CH14. 로그인 흐름 바꾸기', link: '/study/keycloak/14-auth-flow' },
            { text: 'CH15. 비밀번호 정책과 계정 잠금', link: '/study/keycloak/15-password-policy' },
            { text: 'CH16. OTP, Passkey, 복구 코드', link: '/study/keycloak/16-mfa-passkey' },
          ],
        },
        {
          text: '바깥 계정 잇기',
          collapsible: false,
          children: [
            { text: 'CH17. LDAP과 SCIM: 회사 계정 들여오기', link: '/study/keycloak/17-ldap' },
            { text: 'CH18. 소셜 로그인과 기업 계정', link: '/study/keycloak/18-identity-brokering' },
          ],
        },
        {
          text: '기능 넓히기',
          collapsible: false,
          children: [
            { text: 'CH19. 로그인 화면 꾸미기', link: '/study/keycloak/19-theme' },
            { text: 'CH20. SPI로 확장하기', link: '/study/keycloak/20-spi' },
            { text: 'CH21. 커스텀 Authenticator 만들기', link: '/study/keycloak/21-custom-authenticator' },
            { text: 'CH22. 기존 회원 DB 붙이기', link: '/study/keycloak/22-custom-user-storage' },
          ],
        },
        {
          text: '운영하기',
          collapsible: false,
          children: [
            { text: 'CH23. 운영 설정: 주소, 프록시, 인증서, 이미지', link: '/study/keycloak/23-production-config' },
            { text: 'CH24. 여러 대로 운영하기', link: '/study/keycloak/24-clustering' },
            { text: 'CH25. 쿠버네티스와 Operator', link: '/study/keycloak/25-kubernetes-operator' },
            { text: 'CH26. 데이터베이스와 성능', link: '/study/keycloak/26-database-performance' },
            { text: 'CH27. Admin API와 자동화', link: '/study/keycloak/27-admin-api' },
            { text: 'CH28. 백업과 복구', link: '/study/keycloak/28-backup-restore' },
            { text: 'CH29. 이벤트, 지표, 로그', link: '/study/keycloak/29-events-monitoring' },
            { text: 'CH30. 업그레이드', link: '/study/keycloak/30-upgrade' },
            { text: 'CH31. 종합: 농장 플랫폼의 계정 서버 세우기', link: '/study/keycloak/31-capstone' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '자주 만나는 오류', link: '/study/keycloak/appendix-troubleshooting' },
            { text: '용어 사전', link: '/study/keycloak/appendix-glossary' },
            { text: '참고 자료', link: '/study/keycloak/appendix-references' },
          ],
        },
      ],
      '/study/infosec-engineer/': [
        {
          text: '정보보호 개요',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/infosec-engineer/' },
            { text: '시험 안내와 답안 쓰는 법', link: '/study/infosec-engineer/exam-guide' },
            { text: 'CH1. 정보보호가 지키는 것', link: '/study/infosec-engineer/01-security-goals' },
            { text: 'CH2. 공격의 갈래와 막는 방법', link: '/study/infosec-engineer/02-attacks-and-controls' },
          ],
        },
        {
          text: '암호학',
          collapsible: false,
          children: [
            { text: 'CH3. 암호의 기본', link: '/study/infosec-engineer/03-crypto-basics' },
            { text: 'CH4. 암호를 깨는 방법과 안전성', link: '/study/infosec-engineer/04-cryptanalysis' },
            { text: 'CH5. 블록 암호의 구조와 DES', link: '/study/infosec-engineer/05-block-cipher-des' },
            { text: 'CH6. AES와 국산 블록 암호', link: '/study/infosec-engineer/06-aes-and-korean-ciphers' },
            { text: 'CH7. 운영 모드와 스트림 암호', link: '/study/infosec-engineer/07-modes-and-stream' },
            { text: 'CH8. 키를 나누는 방법', link: '/study/infosec-engineer/08-key-exchange' },
            { text: 'CH9. 공개키 암호와 하이브리드 암호', link: '/study/infosec-engineer/09-public-key' },
            { text: 'CH10. 해시 함수', link: '/study/infosec-engineer/10-hash' },
            { text: 'CH11. 메시지 인증 코드', link: '/study/infosec-engineer/11-mac' },
            { text: 'CH12. 전자서명', link: '/study/infosec-engineer/12-digital-signature' },
            { text: 'CH13. 인증서와 PKI', link: '/study/infosec-engineer/13-pki' },
            { text: 'CH14. 키 관리와 난수', link: '/study/infosec-engineer/14-keys-and-random' },
            { text: 'CH15. 블록체인', link: '/study/infosec-engineer/15-blockchain' },
            { text: 'CH16. 양자내성암호와 새 암호 기술', link: '/study/infosec-engineer/16-new-crypto' },
          ],
        },
        {
          text: '접근통제',
          collapsible: false,
          children: [
            { text: 'CH17. 접근통제의 네 걸음', link: '/study/infosec-engineer/17-access-control-basics' },
            { text: 'CH18. 사용자 인증과 기기 인증', link: '/study/infosec-engineer/18-user-authentication' },
            { text: 'CH19. 커버로스와 통합 인증', link: '/study/infosec-engineer/19-kerberos-sso' },
            { text: 'CH20. 접근통제 정책', link: '/study/infosec-engineer/20-access-control-models' },
            { text: 'CH21. 보안 모델', link: '/study/infosec-engineer/21-security-models' },
            { text: 'CH22. 접근통제를 깨는 공격', link: '/study/infosec-engineer/22-access-control-attacks' },
          ],
        },
        {
          text: '시스템 보안',
          collapsible: false,
          children: [
            { text: 'CH23. 운영체제가 하는 일', link: '/study/infosec-engineer/23-os-basics' },
            { text: 'CH24. 보안 운영체제와 TPM', link: '/study/infosec-engineer/24-secure-os-tpm' },
            { text: 'CH25. 악성코드의 종류', link: '/study/infosec-engineer/25-malware' },
            { text: 'CH26. 악성코드 찾기와 분석', link: '/study/infosec-engineer/26-malware-analysis' },
            { text: 'CH27. 단말과 브라우저 보안', link: '/study/infosec-engineer/27-client-security' },
            { text: 'CH28. 윈도우의 구조와 로그인', link: '/study/infosec-engineer/28-windows-architecture' },
            { text: 'CH29. 윈도우의 파일과 공유', link: '/study/infosec-engineer/29-windows-files-sharing' },
            { text: 'CH30. 윈도우 서버 점검', link: '/study/infosec-engineer/30-windows-hardening' },
            { text: 'CH31. 유닉스와 리눅스의 뼈대', link: '/study/infosec-engineer/31-unix-basics' },
            { text: 'CH32. 파일 권한과 특수 권한', link: '/study/infosec-engineer/32-unix-permissions' },
            { text: 'CH33. 계정과 인증 설정', link: '/study/infosec-engineer/33-unix-accounts' },
            { text: 'CH34. 유닉스 서버 운영', link: '/study/infosec-engineer/34-unix-services' },
            { text: 'CH35. 로그 읽기', link: '/study/infosec-engineer/35-logs' },
            { text: 'CH36. 취약점 점검과 무결성 도구', link: '/study/infosec-engineer/36-scanners-integrity' },
            { text: 'CH37. 프로그램의 빈틈을 노리는 공격', link: '/study/infosec-engineer/37-memory-attacks' },
            { text: 'CH38. 클라우드 보안', link: '/study/infosec-engineer/38-cloud-security' },
            { text: 'CH39. 가상화와 컨테이너 보안', link: '/study/infosec-engineer/39-container-security' },
            { text: 'CH40. AI와 사물인터넷 보안', link: '/study/infosec-engineer/40-ai-iot' },
            { text: 'CH41. APT와 제로 트러스트', link: '/study/infosec-engineer/41-apt-zero-trust' },
          ],
        },
        {
          text: '네트워크 보안',
          collapsible: false,
          children: [
            { text: 'CH42. 네트워크의 기초와 OSI 7계층', link: '/study/infosec-engineer/42-network-basics' },
            { text: 'CH43. 이더넷과 ARP', link: '/study/infosec-engineer/43-ethernet-arp' },
            { text: 'CH44. IP 주소와 서브넷', link: '/study/infosec-engineer/44-ip-addressing' },
            { text: 'CH45. IP 패킷과 ICMP', link: '/study/infosec-engineer/45-ip-icmp' },
            { text: 'CH46. TCP와 UDP', link: '/study/infosec-engineer/46-tcp-udp' },
            { text: 'CH47. 라우팅', link: '/study/infosec-engineer/47-routing' },
            { text: 'CH48. 라우터 보안 설정', link: '/study/infosec-engineer/48-router-security' },
            { text: 'CH49. 네트워크 장비와 VLAN', link: '/study/infosec-engineer/49-devices-vlan' },
            { text: 'CH50. 무선랜 보안', link: '/study/infosec-engineer/50-wireless-lan' },
            { text: 'CH51. 모바일과 근거리 무선 보안', link: '/study/infosec-engineer/51-mobile-wireless' },
            { text: 'CH52. 네트워크 관리와 원격 접속', link: '/study/infosec-engineer/52-network-management' },
            { text: 'CH53. 네트워크를 들여다보는 도구', link: '/study/infosec-engineer/53-network-tools' },
            { text: 'CH54. 스캐닝', link: '/study/infosec-engineer/54-scanning' },
            { text: 'CH55. 스니핑과 스푸핑', link: '/study/infosec-engineer/55-sniffing-spoofing' },
            { text: 'CH56. 서비스 거부 공격', link: '/study/infosec-engineer/56-dos' },
            { text: 'CH57. 분산 서비스 거부 공격', link: '/study/infosec-engineer/57-ddos' },
            { text: 'CH58. 침입탐지와 침입방지', link: '/study/infosec-engineer/58-ids-ips' },
            { text: 'CH59. 스노트 규칙 읽기', link: '/study/infosec-engineer/59-snort-rules' },
            { text: 'CH60. 방화벽', link: '/study/infosec-engineer/60-firewall' },
            { text: 'CH61. iptables로 규칙 쓰기', link: '/study/infosec-engineer/61-iptables' },
            { text: 'CH62. VPN과 IPsec', link: '/study/infosec-engineer/62-vpn-ipsec' },
            { text: 'CH63. 단말 보호와 관제', link: '/study/infosec-engineer/63-endpoint-soc' },
            { text: 'CH64. 네트워크 통제와 보안 장비 점검', link: '/study/infosec-engineer/64-network-control' },
            { text: 'CH65. 소프트웨어로 만든 네트워크', link: '/study/infosec-engineer/65-software-defined-network' },
          ],
        },
        {
          text: '애플리케이션 보안',
          collapsible: false,
          children: [
            { text: 'CH66. FTP와 파일 전송 보안', link: '/study/infosec-engineer/66-ftp' },
            { text: 'CH67. 이메일의 길과 암호화', link: '/study/infosec-engineer/67-email' },
            { text: 'CH68. 스팸과 메일 서버 보안', link: '/study/infosec-engineer/68-spam-mail-server' },
            { text: 'CH69. HTTP와 TLS', link: '/study/infosec-engineer/69-http-tls' },
            { text: 'CH70. 웹 서버 보안 설정과 로그', link: '/study/infosec-engineer/70-web-server' },
            { text: 'CH71. 인젝션 공격', link: '/study/infosec-engineer/71-injection' },
            { text: 'CH72. XSS, CSRF와 그 밖의 웹 공격', link: '/study/infosec-engineer/72-web-attacks' },
            { text: 'CH73. 소프트웨어 개발 보안', link: '/study/infosec-engineer/73-secure-development' },
            { text: 'CH74. API 보안과 웹 방화벽', link: '/study/infosec-engineer/74-api-waf' },
            { text: 'CH75. DHCP와 DNS', link: '/study/infosec-engineer/75-dhcp-dns' },
            { text: 'CH76. DNS 공격과 방어', link: '/study/infosec-engineer/76-dns-security' },
            { text: 'CH77. 데이터베이스 보안', link: '/study/infosec-engineer/77-database-security' },
            { text: 'CH78. 전자상거래 보안', link: '/study/infosec-engineer/78-ecommerce' },
            { text: 'CH79. 로그를 모아 사고 밝히기', link: '/study/infosec-engineer/79-log-correlation' },
            { text: 'CH80. 침해사고 대응', link: '/study/infosec-engineer/80-incident-response' },
            { text: 'CH81. 디지털 포렌식', link: '/study/infosec-engineer/81-digital-forensics' },
            { text: 'CH82. 이름난 취약점과 자바 보안', link: '/study/infosec-engineer/82-known-vulnerabilities' },
          ],
        },
        {
          text: '정보보안 관리 및 법규',
          collapsible: false,
          children: [
            { text: 'CH83. 정보보호 거버넌스와 정책', link: '/study/infosec-engineer/83-governance-policy' },
            { text: 'CH84. 사람과 시설을 지키는 대책', link: '/study/infosec-engineer/84-people-and-facilities' },
            { text: 'CH85. 자산과 위험 찾기', link: '/study/infosec-engineer/85-risk-identification' },
            { text: 'CH86. 위험 평가와 대책 세우기', link: '/study/infosec-engineer/86-risk-treatment' },
            { text: 'CH87. 운영 보안과 점검 이력', link: '/study/infosec-engineer/87-operations-audit' },
            { text: 'CH88. 업무 연속성과 재해 복구', link: '/study/infosec-engineer/88-bcp-drp' },
            { text: 'CH89. 보안 제품 평가', link: '/study/infosec-engineer/89-product-evaluation' },
            { text: 'CH90. 관리체계 인증과 그 밖의 제도', link: '/study/infosec-engineer/90-management-certification' },
            { text: 'CH91. 개인정보 보호법 1: 모으고 쓰기', link: '/study/infosec-engineer/91-privacy-law-collect' },
            { text: 'CH92. 개인정보 보호법 2: 더 조심할 정보', link: '/study/infosec-engineer/92-privacy-law-sensitive' },
            { text: 'CH93. 개인정보 보호법 3: 안전하게 지키기', link: '/study/infosec-engineer/93-privacy-law-safeguards' },
            { text: 'CH94. 개인정보 보호법 4: 유출과 책임', link: '/study/infosec-engineer/94-privacy-law-breach' },
            { text: 'CH95. 정보통신망법', link: '/study/infosec-engineer/95-network-act' },
            { text: 'CH96. 그 밖의 법과 보안 윤리', link: '/study/infosec-engineer/96-other-laws-ethics' },
          ],
        },
        {
          text: '실전',
          collapsible: false,
          children: [
            { text: 'CH97. 새싹농장 보안 점검 한 바퀴', link: '/study/infosec-engineer/97-capstone' },
            { text: 'CH98. 필기 모의고사', link: '/study/infosec-engineer/98-written-mock' },
            { text: 'CH99. 실기 모의고사', link: '/study/infosec-engineer/99-practical-mock' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '시험 직전에 볼 표', link: '/study/infosec-engineer/appendix-cheatsheet' },
            { text: '용어 사전', link: '/study/infosec-engineer/appendix-glossary' },
            { text: '참고 자료', link: '/study/infosec-engineer/appendix-references' },
          ],
        },
      ],
      '/study/security/': [
        {
          text: '사고를 읽는 눈',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/security/' },
            { text: 'CH1. 보안은 무엇을 지키나', link: '/study/security/01-what-security-protects' },
            { text: 'CH2. 공격은 사슬이다', link: '/study/security/02-attack-chain' },
            { text: 'CH3. 누가 왜 공격하나', link: '/study/security/03-who-and-why' },
            { text: 'CH4. 해시, 암호화, 서명', link: '/study/security/04-hash-encryption-signature' },
          ],
        },
        {
          text: '사람과 계정',
          collapsible: false,
          children: [
            { text: 'CH5. 속아서 여는 문', link: '/study/security/05-social-engineering' },
            { text: 'CH6. 훔친 비밀번호로 들어오기', link: '/study/security/06-stolen-credentials' },
            { text: 'CH7. 다중 인증을 넘는 법과 Passkey', link: '/study/security/07-mfa-bypass-passkey' },
            { text: 'CH8. 새어 나간 비밀값과 남아 있는 권한', link: '/study/security/08-secrets-and-leftover-access' },
          ],
        },
        {
          text: '코드와 공급망',
          collapsible: false,
          children: [
            { text: 'CH9. 남의 데이터가 열린다', link: '/study/security/09-broken-access-control' },
            { text: 'CH10. 입력이 명령이 될 때', link: '/study/security/10-injection-rce' },
            { text: 'CH11. 패치가 늦을 때', link: '/study/security/11-late-patch' },
            { text: 'CH12. 가져다 쓰는 코드가 뚫릴 때', link: '/study/security/12-dependency-supply-chain' },
            { text: 'CH13. 빌드와 배포가 뚫릴 때', link: '/study/security/13-ci-cd' },
          ],
        },
        {
          text: '클라우드와 서비스',
          collapsible: false,
          children: [
            { text: 'CH14. 클라우드의 열린 문', link: '/study/security/14-cloud-misconfiguration' },
            { text: 'CH15. 서버를 심부름꾼으로 쓰기', link: '/study/security/15-ssrf' },
            { text: 'CH16. 컨테이너와 쿠버네티스 침해', link: '/study/security/16-container-kubernetes' },
            { text: 'CH17. 옮겨 다니는 공격자', link: '/study/security/17-lateral-movement' },
            { text: 'CH18. 연동된 서비스를 타고', link: '/study/security/18-saas-oauth' },
            { text: 'CH19. 랜섬웨어', link: '/study/security/19-ransomware' },
          ],
        },
        {
          text: 'AI가 표적일 때',
          collapsible: false,
          children: [
            { text: 'CH20. LLM 앱은 무엇이 다른가', link: '/study/security/20-llm-app-basics' },
            { text: 'CH21. 프롬프트 인젝션', link: '/study/security/21-prompt-injection' },
            { text: 'CH22. AI에 넘긴 자료가 새는 길', link: '/study/security/22-ai-data-leak' },
            { text: 'CH23. 도구를 쥔 AI', link: '/study/security/23-ai-agents' },
            { text: 'CH24. MCP, 스킬, 저장소 설정 파일', link: '/study/security/24-mcp-skills-config' },
            { text: 'CH25. 공격자 없는 사고', link: '/study/security/25-no-attacker' },
            { text: 'CH26. 모델과 학습 자료의 공급망', link: '/study/security/26-model-supply-chain' },
          ],
        },
        {
          text: '알아채고 대응하기',
          collapsible: false,
          children: [
            { text: 'CH27. 알아채기', link: '/study/security/27-detection' },
            { text: 'CH28. 사고가 났을 때', link: '/study/security/28-incident-response' },
            { text: 'CH29. 국내 대형 사고에서 배우기', link: '/study/security/29-korean-incidents' },
            { text: 'CH30. 만들 때부터', link: '/study/security/30-secure-by-design' },
            { text: 'CH31. 법과 기준', link: '/study/security/31-law-and-standards' },
            { text: 'CH32. 종합: 작은 팀의 보안 계획', link: '/study/security/32-capstone' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '사고 연표', link: '/study/security/appendix-timeline' },
            { text: '점검표 모음', link: '/study/security/appendix-checklists' },
            { text: '용어 사전', link: '/study/security/appendix-glossary' },
            { text: '참고 자료', link: '/study/security/appendix-references' },
          ],
        },
      ],
      '/study/oauth/': [
        {
          text: '왜 필요한가',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/oauth/' },
            { text: 'CH1. 비밀번호를 빌려주던 시절', link: '/study/oauth/01-password-sharing-era' },
            { text: 'CH2. 세션과 토큰', link: '/study/oauth/02-session-vs-token' },
            { text: 'CH3. 인증과 인가', link: '/study/oauth/03-authn-vs-authz' },
            { text: 'CH4. 권한을 빌려준다는 것', link: '/study/oauth/04-what-oauth-solves' },
          ],
        },
        {
          text: 'OAuth 2.0의 흐름',
          collapsible: false,
          children: [
            { text: 'CH5. 네 역할과 두 엔드포인트', link: '/study/oauth/05-roles-and-terms' },
            { text: 'CH6. 인가 코드 흐름', link: '/study/oauth/06-authorization-code-flow' },
            { text: 'CH7. PKCE: 가로챈 코드를 쓸모없게', link: '/study/oauth/07-pkce' },
            { text: 'CH8. 사람이 없는 요청, 키보드가 없는 기기', link: '/study/oauth/08-client-credentials-device-flow' },
            { text: 'CH9. 토큰의 한살이', link: '/study/oauth/09-token-lifecycle' },
            { text: 'CH10. 사라진 흐름과 OAuth 2.1', link: '/study/oauth/10-oauth21' },
          ],
        },
        {
          text: 'OpenID Connect',
          collapsible: false,
          children: [
            { text: 'CH11. OIDC가 필요한 까닭', link: '/study/oauth/11-why-oidc' },
            { text: 'CH12. JWT와 서명', link: '/study/oauth/12-jwt' },
            { text: 'CH13. ID 토큰 읽고 검증하기', link: '/study/oauth/13-id-token' },
            { text: 'CH14. Discovery, 키 교체, UserInfo', link: '/study/oauth/14-discovery-jwks-userinfo' },
          ],
        },
        {
          text: '보안',
          collapsible: false,
          children: [
            { text: 'CH15. OAuth를 노리는 공격', link: '/study/oauth/15-attacks' },
            { text: 'CH16. 훔친 토큰을 못 쓰게 하기', link: '/study/oauth/16-token-protection' },
            { text: 'CH17. 브라우저 앱의 토큰 보관과 BFF', link: '/study/oauth/17-token-storage-bff' },
            { text: 'CH18. 휴대폰 앱의 로그인', link: '/study/oauth/18-mobile-app' },
          ],
        },
        {
          text: 'Spring으로 구현하기',
          collapsible: false,
          children: [
            { text: 'CH19. Spring Security로 로그인 붙이기', link: '/study/oauth/19-spring-login' },
            { text: 'CH20. Spring으로 API 지키기', link: '/study/oauth/20-spring-resource-server' },
            { text: 'CH21. 카카오와 네이버 로그인', link: '/study/oauth/21-kakao-naver-login' },
            { text: 'CH22. Keycloak으로 인가 서버 세우기', link: '/study/oauth/22-keycloak' },
          ],
        },
        {
          text: '여러 서비스와 운영',
          collapsible: false,
          children: [
            { text: 'CH23. SSO와 로그아웃', link: '/study/oauth/23-sso-logout' },
            { text: 'CH24. SAML과 계정 연동', link: '/study/oauth/24-saml-federation' },
            { text: 'CH25. 기록과 이상 징후', link: '/study/oauth/25-observability' },
          ],
        },
        {
          text: '새로운 길과 종합',
          collapsible: false,
          children: [
            { text: 'CH26. Passkey', link: '/study/oauth/26-passkey' },
            { text: 'CH27. 더 단단한 요청과 허락', link: '/study/oauth/27-par-rar-fapi' },
            { text: 'CH28. AI 에이전트에게 권한 빌려주기', link: '/study/oauth/28-ai-agents' },
            { text: 'CH29. 종합: 농장 플랫폼의 로그인 설계하기', link: '/study/oauth/29-capstone' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '실습 환경', link: '/study/oauth/appendix-lab' },
            { text: '용어 사전', link: '/study/oauth/appendix-glossary' },
            { text: '참고 자료', link: '/study/oauth/appendix-references' },
          ],
        },
      ],
      '/study/can/': [
        {
          text: '전기·물리 심화',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/can/' },
            { text: 'CH1. 차동 신호와 버스 전기', link: '/study/can/01-differential-signal' },
            { text: 'CH2. 파형·계측', link: '/study/can/02-waveform-measurement' },
            { text: 'CH3. 물리 variant', link: '/study/can/03-physical-variants' },
          ],
        },
        {
          text: '비트 타이밍',
          collapsible: false,
          children: [
            { text: 'CH4. Bit Time 구조', link: '/study/can/04-bit-time' },
            { text: 'CH5. 동기화', link: '/study/can/05-synchronization' },
          ],
        },
        {
          text: '프레임 심화',
          collapsible: false,
          children: [
            { text: 'CH6. Classical CAN 심화', link: '/study/can/06-classical-frame-deep' },
            { text: 'CH7. CAN FD 심화', link: '/study/can/07-can-fd-deep' },
            { text: 'CH8. CAN XL 개요', link: '/study/can/08-can-xl' },
          ],
        },
        {
          text: '신뢰성',
          collapsible: false,
          children: [
            { text: 'CH9. 오류 감지·격리', link: '/study/can/09-error-handling' },
            { text: 'CH10. 버스 부하·응답시간', link: '/study/can/10-busload-response-time' },
          ],
        },
        {
          text: '구현',
          collapsible: false,
          children: [
            { text: 'CH11. 컨트롤러·트랜시버', link: '/study/can/11-controller-transceiver' },
            { text: 'CH12. MCU 드라이버', link: '/study/can/12-mcu-driver' },
            { text: 'CH13. SocketCAN 기초', link: '/study/can/13-socketcan-basics' },
          ],
        },
        {
          text: '고급 구현과 툴',
          collapsible: false,
          children: [
            { text: 'CH14. SocketCAN 고급', link: '/study/can/14-socketcan-advanced' },
            { text: 'CH15. 하드웨어 툴', link: '/study/can/15-hardware-tools' },
            { text: 'CH16. DBC와 시그널 인코딩', link: '/study/can/16-dbc-signals' },
          ],
        },
        {
          text: '상위 프로토콜',
          collapsible: false,
          children: [
            { text: 'CH17. Network Management', link: '/study/can/17-network-management' },
            { text: 'CH18. XCP / CCP', link: '/study/can/18-xcp-ccp' },
            { text: 'CH19. ISO-TP', link: '/study/can/19-iso-tp' },
          ],
        },
        {
          text: '진단',
          collapsible: false,
          children: [
            { text: 'CH20. UDS (ISO 14229)', link: '/study/can/20-uds' },
            { text: 'CH21. OBD-II (ISO 15031)', link: '/study/can/21-obd2' },
          ],
        },
        {
          text: '보안',
          collapsible: false,
          children: [
            { text: 'CH22. 공격 벡터', link: '/study/can/22-attack-vectors' },
            { text: 'CH23. 방어 (SecOC/IDS)', link: '/study/can/23-defense-secoc' },
          ],
        },
        {
          text: '트러블슈팅',
          collapsible: false,
          children: [
            { text: 'CH24. 실전 트러블슈팅', link: '/study/can/24-troubleshooting' },
          ],
        },
      ],
      '/study/zanzibar/': [
        {
          text: 'Zanzibar',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/zanzibar/' },
            { text: 'CH1. 인가 모델과 ReBAC', link: '/study/zanzibar/01-authz-models' },
            { text: 'CH2. Zanzibar 핵심 개념', link: '/study/zanzibar/02-core-concepts' },
            { text: 'CH3. 관계 기반 데이터 모델', link: '/study/zanzibar/03-data-model' },
          ],
        },
        {
          text: '아키텍처',
          collapsible: false,
          children: [
            { text: 'CH4. Userset Rewrite Rules', link: '/study/zanzibar/04-userset-rewrite' },
            { text: 'CH5. Consistency와 Zookie', link: '/study/zanzibar/05-consistency-zookie' },
            { text: 'CH6. Check/Expand 평가 알고리즘', link: '/study/zanzibar/06-check-expand' },
            { text: 'CH7. Watch와 Leopard 인덱스', link: '/study/zanzibar/07-watch-leopard' },
          ],
        },
      ],
      '/study/spicedb/': [
        {
          text: 'SpiceDB 시작',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/spicedb/' },
            { text: 'CH1. SpiceDB 개요', link: '/study/spicedb/01-overview' },
            { text: 'CH2. Schema 언어', link: '/study/spicedb/02-schema' },
            { text: 'CH3. Relationship과 ZedToken', link: '/study/spicedb/03-relationship-zedtoken' },
            { text: 'CH4. API 전체', link: '/study/spicedb/04-api' },
          ],
        },
        {
          text: '실전 모델링',
          collapsible: false,
          children: [
            { text: 'CH5. 모델링 패턴', link: '/study/spicedb/05-modeling-patterns' },
            { text: 'CH6. Caveats 실전', link: '/study/spicedb/06-caveats' },
          ],
        },
        {
          text: '운영',
          collapsible: false,
          children: [
            { text: 'CH7. 배포 토폴로지', link: '/study/spicedb/07-deployment' },
            { text: 'CH8. 캐싱과 성능', link: '/study/spicedb/08-caching-performance' },
            { text: 'CH9. 관측성과 튜닝', link: '/study/spicedb/09-observability' },
            { text: 'CH10. 스키마 마이그레이션', link: '/study/spicedb/10-schema-migration' },
          ],
        },
        {
          text: '통합',
          collapsible: false,
          children: [
            { text: 'CH11. Keycloak/OAuth 경계', link: '/study/spicedb/11-keycloak-integration' },
            { text: 'CH12. 리소스·관계 동기화', link: '/study/spicedb/12-resource-sync' },
          ],
        },
      ],
      '/study/ai-agent-workflow/': [
        {
          text: '원칙',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/ai-agent-workflow/' },
            { text: 'CH0. 전체 플로우', link: '/study/ai-agent-workflow/00-overview' },
            { text: 'CH1. 대원칙', link: '/study/ai-agent-workflow/01-core-principles' },
          ],
        },
        {
          text: '에이전트 설계',
          collapsible: false,
          children: [
            { text: 'CH2. 어떤 에이전트를 만들 것인가', link: '/study/ai-agent-workflow/02-agent-design' },
            { text: 'CH3. 에이전트 간 소통', link: '/study/ai-agent-workflow/03-communication' },
            { text: 'CH4. TypeScript 레지스트리 훅 구현', link: '/study/ai-agent-workflow/04-registry-hook' },
            { text: 'CH5. 에이전트 정의 파일 작성법', link: '/study/ai-agent-workflow/05-agent-definition-files' },
          ],
        },
        {
          text: '운영',
          collapsible: false,
          children: [
            { text: 'CH6. 문서화 체계', link: '/study/ai-agent-workflow/06-documentation' },
            { text: 'CH7. 에이전트 헌법', link: '/study/ai-agent-workflow/07-constitution' },
            { text: 'CH8. Scaffold', link: '/study/ai-agent-workflow/08-scaffold' },
          ],
        },
      ],
      '/study/kubernetes/': [
        {
          text: '컨테이너',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/kubernetes/' },
            { text: 'CH1. 컨테이너는 왜 생겼나', link: '/study/kubernetes/01-why-containers' },
            { text: 'CH2. 도커로 첫 컨테이너 띄우기', link: '/study/kubernetes/02-first-container' },
            { text: 'CH3. 컨테이너의 속: 네임스페이스와 cgroup', link: '/study/kubernetes/03-namespaces-cgroups' },
            { text: 'CH4. 이미지는 층으로 쌓인다', link: '/study/kubernetes/04-image-layers' },
            { text: 'CH5. Dockerfile로 이미지 굽기', link: '/study/kubernetes/05-dockerfile' },
            { text: 'CH6. 작고 안전한 이미지', link: '/study/kubernetes/06-small-safe-images' },
            { text: 'CH7. 컨테이너 네트워크', link: '/study/kubernetes/07-container-network' },
            { text: 'CH8. 데이터 남기기: 볼륨', link: '/study/kubernetes/08-volumes' },
            { text: 'CH9. 도커 컴포즈로 한꺼번에 띄우기', link: '/study/kubernetes/09-compose' },
            { text: 'CH10. 도커 아래의 부품들', link: '/study/kubernetes/10-container-runtime' },
          ],
        },
        {
          text: '첫걸음',
          collapsible: false,
          children: [
            { text: 'CH11. 서버가 여러 대가 되면', link: '/study/kubernetes/11-why-kubernetes' },
            { text: 'CH12. 클러스터를 만들고 첫 배포', link: '/study/kubernetes/12-first-deploy' },
            { text: 'CH13. 클러스터의 부품', link: '/study/kubernetes/13-cluster-components' },
            { text: 'CH14. 오브젝트와 매니페스트', link: '/study/kubernetes/14-objects-manifests' },
            { text: 'CH15. kubectl과 선언형 관리', link: '/study/kubernetes/15-kubectl-apply' },
            { text: 'CH16. 컨트롤러와 조정 루프', link: '/study/kubernetes/16-controllers' },
          ],
        },
        {
          text: '앱 돌리기',
          collapsible: false,
          children: [
            { text: 'CH17. 파드', link: '/study/kubernetes/17-pod' },
            { text: 'CH18. 파드의 한살이', link: '/study/kubernetes/18-pod-lifecycle' },
            { text: 'CH19. 살아 있나, 준비됐나: 프로브', link: '/study/kubernetes/19-probes' },
            { text: 'CH20. 디플로이먼트: 멈추지 않고 판 바꾸기', link: '/study/kubernetes/20-deployment' },
            { text: 'CH21. 설정과 비밀값', link: '/study/kubernetes/21-configmap-secret' },
            { text: 'CH22. 데몬셋: 노드마다 하나씩', link: '/study/kubernetes/22-daemonset' },
            { text: 'CH23. 스테이트풀셋: 이름이 있는 파드', link: '/study/kubernetes/23-statefulset' },
            { text: 'CH24. 잡과 크론잡', link: '/study/kubernetes/24-job-cronjob' },
          ],
        },
        {
          text: '자원과 자리',
          collapsible: false,
          children: [
            { text: 'CH25. CPU와 메모리: 요청과 한도', link: '/study/kubernetes/25-requests-limits' },
            { text: 'CH26. 스케줄러는 어디에 두나', link: '/study/kubernetes/26-scheduler' },
            { text: 'CH27. 노드를 가리고 고르게 펴기', link: '/study/kubernetes/27-taints-spread' },
            { text: 'CH28. 자리가 모자랄 때: 우선순위와 쫓아내기', link: '/study/kubernetes/28-priority-eviction' },
            { text: 'CH29. 파드 수 자동으로 늘리기: HPA', link: '/study/kubernetes/29-hpa' },
            { text: 'CH30. 크기와 노드 늘리기', link: '/study/kubernetes/30-vpa-node-autoscaling' },
          ],
        },
        {
          text: '네트워크',
          collapsible: false,
          children: [
            { text: 'CH31. 파드의 주소와 CNI', link: '/study/kubernetes/31-pod-network' },
            { text: 'CH32. 서비스: 바뀌지 않는 주소', link: '/study/kubernetes/32-service' },
            { text: 'CH33. 밖에서 들어오는 길', link: '/study/kubernetes/33-nodeport-loadbalancer' },
            { text: 'CH34. kube-proxy: 가짜 주소의 비밀', link: '/study/kubernetes/34-kube-proxy' },
            { text: 'CH35. 클러스터의 이름 찾기: DNS', link: '/study/kubernetes/35-cluster-dns' },
            { text: 'CH36. 인그레스', link: '/study/kubernetes/36-ingress' },
            { text: 'CH37. 게이트웨이 API', link: '/study/kubernetes/37-gateway-api' },
            { text: 'CH38. 네트워크 폴리시', link: '/study/kubernetes/38-network-policy' },
          ],
        },
        {
          text: '저장소',
          collapsible: false,
          children: [
            { text: 'CH39. 볼륨', link: '/study/kubernetes/39-k8s-volumes' },
            { text: 'CH40. PV와 PVC: 디스크를 신청해서 쓰기', link: '/study/kubernetes/40-pv-pvc' },
            { text: 'CH41. CSI와 스냅샷', link: '/study/kubernetes/41-csi-snapshot' },
            { text: 'CH42. 쿠버네티스에서 데이터베이스를 돌릴까', link: '/study/kubernetes/42-database-on-k8s' },
          ],
        },
        {
          text: '보안',
          collapsible: false,
          children: [
            { text: 'CH43. 누구인가, 무엇을 할 수 있나: 인증과 RBAC', link: '/study/kubernetes/43-auth-rbac' },
            { text: 'CH44. 파드의 신원: 서비스 어카운트', link: '/study/kubernetes/44-service-accounts' },
            { text: 'CH45. 파드를 단단하게', link: '/study/kubernetes/45-pod-security' },
            { text: 'CH46. 들어오는 요청 걸러 내기: 어드미션', link: '/study/kubernetes/46-admission-policy' },
            { text: 'CH47. 이미지와 비밀값 지키기', link: '/study/kubernetes/47-supply-chain-secrets' },
          ],
        },
        {
          text: '클러스터 돌보기',
          collapsible: false,
          children: [
            { text: 'CH48. kubeadm으로 클러스터 세우기', link: '/study/kubernetes/48-kubeadm' },
            { text: 'CH49. 판 올리기와 노드 점검', link: '/study/kubernetes/49-upgrade-drain' },
            { text: 'CH50. etcd 백업과 되살리기', link: '/study/kubernetes/50-etcd-backup' },
            { text: 'CH51. 인증서와 접속 권한', link: '/study/kubernetes/51-certificates-access' },
            { text: 'CH52. 관리형 쿠버네티스', link: '/study/kubernetes/52-managed-kubernetes' },
          ],
        },
        {
          text: '배포와 관찰',
          collapsible: false,
          children: [
            { text: 'CH53. 헬름', link: '/study/kubernetes/53-helm' },
            { text: 'CH54. Kustomize', link: '/study/kubernetes/54-kustomize' },
            { text: 'CH55. GitOps', link: '/study/kubernetes/55-gitops' },
            { text: 'CH56. 지표와 로그', link: '/study/kubernetes/56-metrics-logs' },
            { text: 'CH57. 문제 해결', link: '/study/kubernetes/57-troubleshooting' },
          ],
        },
        {
          text: '넓히기',
          collapsible: false,
          children: [
            { text: 'CH58. CRD: 나만의 오브젝트', link: '/study/kubernetes/58-crd' },
            { text: 'CH59. 오퍼레이터', link: '/study/kubernetes/59-operator' },
            { text: 'CH60. 서비스 메시', link: '/study/kubernetes/60-service-mesh' },
            { text: 'CH61. 여러 팀, 여러 클러스터', link: '/study/kubernetes/61-multi-tenancy' },
          ],
        },
        {
          text: '종합',
          collapsible: false,
          children: [
            { text: 'CH62. 종합: 새싹농장을 클러스터에 올리기', link: '/study/kubernetes/62-capstone' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '명령어 모음', link: '/study/kubernetes/appendix-kubectl' },
            { text: 'Spring Boot 앱 올리기', link: '/study/kubernetes/appendix-spring-boot' },
            { text: '용어 사전', link: '/study/kubernetes/appendix-glossary' },
            { text: '참고 자료', link: '/study/kubernetes/appendix-references' },
          ],
        },
      ],
      '/study/ardupilot/': [
        {
          text: 'UAV와 임베디드 기초',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/ardupilot/' },
            { text: 'CH1. UAV란 무엇인가', link: '/study/ardupilot/01-what-is-uav' },
            { text: 'CH2. 임베디드 시스템 기초', link: '/study/ardupilot/02-embedded-basics' },
            { text: 'CH3. ArduPilot 프로젝트 개관', link: '/study/ardupilot/03-ardupilot-overview' },
          ],
        },
        {
          text: '하드웨어 추상화 (HAL)',
          collapsible: false,
          children: [
            { text: 'CH4. HAL이란', link: '/study/ardupilot/04-hal' },
            { text: 'CH5. 보드와 RTOS', link: '/study/ardupilot/05-board-rtos' },
            { text: 'CH6. 통신 버스 (UART/I2C/SPI)', link: '/study/ardupilot/06-comm-bus' },
          ],
        },
        {
          text: '실시간 스케줄링',
          collapsible: false,
          children: [
            { text: 'CH7. 메인 루프와 스케줄러', link: '/study/ardupilot/07-scheduler' },
            { text: 'CH8. 협조적 스케줄링과 실시간성', link: '/study/ardupilot/08-realtime-scheduling' },
          ],
        },
        {
          text: '센서와 신호처리',
          collapsible: false,
          children: [
            { text: 'CH9. 센서 드라이버 아키텍처', link: '/study/ardupilot/09-sensor-architecture' },
            { text: 'CH10. IMU 기초', link: '/study/ardupilot/10-imu' },
            { text: 'CH11. 진동과 필터링', link: '/study/ardupilot/11-vibration-filtering' },
            { text: 'CH12. GPS', link: '/study/ardupilot/12-gps' },
            { text: 'CH13. 기압계·나침반·거리센서', link: '/study/ardupilot/13-baro-compass-rangefinder' },
          ],
        },
        {
          text: '상태 추정 (센서 퓨전)',
          collapsible: false,
          children: [
            { text: 'CH14. 센서 퓨전 입문', link: '/study/ardupilot/14-sensor-fusion-intro' },
            { text: 'CH15. 칼만 필터 직관', link: '/study/ardupilot/15-kalman-filter' },
            { text: 'CH16. AHRS와 DCM', link: '/study/ardupilot/16-ahrs-dcm' },
            { text: 'CH17. EKF3 구조', link: '/study/ardupilot/17-ekf3-structure' },
            { text: 'CH18. EKF3 운영', link: '/study/ardupilot/18-ekf3-operation' },
          ],
        },
        {
          text: '제어',
          collapsible: false,
          children: [
            { text: 'CH19. PID 제어', link: '/study/ardupilot/19-pid' },
            { text: 'CH20. 캐스케이드 제어 구조', link: '/study/ardupilot/20-cascade-control' },
            { text: 'CH21. 자세 제어', link: '/study/ardupilot/21-attitude-control' },
            { text: 'CH22. 위치·경로 제어', link: '/study/ardupilot/22-position-nav' },
            { text: 'CH23. 모터 믹싱', link: '/study/ardupilot/23-motor-mixing' },
          ],
        },
        {
          text: '입력과 비행 모드',
          collapsible: false,
          children: [
            { text: 'CH24. RC 입력과 텔레메트리', link: '/study/ardupilot/24-rc-telemetry' },
            { text: 'CH25. 비행 모드 구조', link: '/study/ardupilot/25-flight-modes' },
            { text: 'CH26. 자동 비행과 미션', link: '/study/ardupilot/26-auto-mission' },
          ],
        },
        {
          text: '통신·안전',
          collapsible: false,
          children: [
            { text: 'CH27. MAVLink', link: '/study/ardupilot/27-mavlink' },
            { text: 'CH28. DroneCAN', link: '/study/ardupilot/28-dronecan' },
            { text: 'CH29. 파라미터 시스템', link: '/study/ardupilot/29-parameters' },
            { text: 'CH30. Arming과 Failsafe', link: '/study/ardupilot/30-arming-failsafe' },
            { text: 'CH31. 로깅', link: '/study/ardupilot/31-logging' },
          ],
        },
        {
          text: '실전·통합·확장',
          collapsible: false,
          children: [
            { text: 'CH32. SITL 시뮬레이션', link: '/study/ardupilot/32-sitl' },
            { text: 'CH33. Lua 스크립팅', link: '/study/ardupilot/33-scripting' },
            { text: 'CH34. 전체 비행 흐름 통합', link: '/study/ardupilot/34-integration' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어집', link: '/study/ardupilot/appendix-glossary' },
            { text: '참고 자료', link: '/study/ardupilot/appendix-references' },
          ],
        },
      ],
      '/study/supervised-learning/': [
        {
          text: '기초',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/supervised-learning/' },
            { text: 'CH1. 지도 학습이란', link: '/study/supervised-learning/01-what-is-supervised-learning' },
            { text: 'CH2. 일반화와 과적합', link: '/study/supervised-learning/02-generalization-overfitting' },
            { text: 'CH3. 모델 평가 지표', link: '/study/supervised-learning/03-evaluation-metrics' },
            { text: 'CH4. 교차 검증과 하이퍼파라미터 튜닝', link: '/study/supervised-learning/04-cross-validation-tuning' },
          ],
        },
        {
          text: '거리·선형 모델',
          collapsible: false,
          children: [
            { text: 'CH5. kNN', link: '/study/supervised-learning/05-knn' },
            { text: 'CH6. 선형 회귀와 정규화', link: '/study/supervised-learning/06-linear-regression' },
            { text: 'CH7. 로지스틱 회귀', link: '/study/supervised-learning/07-logistic-regression' },
            { text: 'CH8. SVM', link: '/study/supervised-learning/08-svm' },
            { text: 'CH9. 나이브 베이즈', link: '/study/supervised-learning/09-naive-bayes' },
          ],
        },
        {
          text: '트리와 앙상블',
          collapsible: false,
          children: [
            { text: 'CH10. 결정 트리', link: '/study/supervised-learning/10-decision-tree' },
            { text: 'CH11. 앙상블 기초', link: '/study/supervised-learning/11-ensemble-basics' },
            { text: 'CH12. 랜덤 포레스트', link: '/study/supervised-learning/12-random-forest' },
            { text: 'CH13. 그래디언트 부스팅 원리', link: '/study/supervised-learning/13-gradient-boosting' },
            { text: 'CH14. XGBoost·LightGBM·CatBoost', link: '/study/supervised-learning/14-xgboost-lightgbm-catboost' },
            { text: 'CH15. GBDT 실전 튜닝', link: '/study/supervised-learning/15-gbdt-tuning' },
          ],
        },
        {
          text: '실전',
          collapsible: false,
          children: [
            { text: 'CH16. 피처 엔지니어링과 파이프라인', link: '/study/supervised-learning/16-feature-engineering-pipeline' },
            { text: 'CH17. 불균형 데이터와 캘리브레이션', link: '/study/supervised-learning/17-imbalanced-calibration' },
            { text: 'CH18. 모델 해석', link: '/study/supervised-learning/18-model-interpretation' },
            { text: 'CH19. 모델 선택 실전 가이드', link: '/study/supervised-learning/19-model-selection-guide' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어집', link: '/study/supervised-learning/appendix-glossary' },
            { text: 'scikit-learn 치트시트', link: '/study/supervised-learning/appendix-cheatsheet' },
            { text: '참고 자료', link: '/study/supervised-learning/appendix-references' },
          ],
        },
      ],
      '/study/observability/': [
        {
          text: '관측성 기초',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/observability/' },
            { text: 'CH1. 모니터링에서 관측성으로', link: '/study/observability/01-monitoring-to-observability' },
            { text: 'CH2. 관측성의 4대 신호', link: '/study/observability/02-four-signals' },
            { text: 'CH3. Grafana 관측성 스택 개요', link: '/study/observability/03-stack-overview' },
            { text: 'CH4. Pull/Push와 카디널리티', link: '/study/observability/04-pull-push-cardinality' },
          ],
        },
        {
          text: '메트릭 — Prometheus',
          collapsible: false,
          children: [
            { text: 'CH5. Prometheus 아키텍처', link: '/study/observability/05-prometheus-architecture' },
            { text: 'CH6. 데이터 모델과 시계열', link: '/study/observability/06-data-model' },
            { text: 'CH7. 스크레이핑과 서비스 디스커버리', link: '/study/observability/07-scraping-service-discovery' },
            { text: 'CH8. Exporter와 애플리케이션 계측', link: '/study/observability/08-exporters-instrumentation' },
            { text: 'CH9. PromQL 기초', link: '/study/observability/09-promql-basics' },
            { text: 'CH10. PromQL 심화', link: '/study/observability/10-promql-advanced' },
            { text: 'CH11. Recording·Alerting Rule', link: '/study/observability/11-recording-alerting-rules' },
            { text: 'CH12. TSDB와 remote_write', link: '/study/observability/12-tsdb-remote-write' },
          ],
        },
        {
          text: '알림 — Alertmanager',
          collapsible: false,
          children: [
            { text: 'CH13. Alertmanager 아키텍처', link: '/study/observability/13-alertmanager-architecture' },
            { text: 'CH14. 라우팅·그룹핑·억제', link: '/study/observability/14-routing-grouping-silence' },
            { text: 'CH15. SLO/SLI와 알림 설계', link: '/study/observability/15-slo-sli-alerting' },
          ],
        },
        {
          text: '로그 — Loki',
          collapsible: false,
          children: [
            { text: 'CH16. Loki 아키텍처와 라벨 철학', link: '/study/observability/16-loki-architecture' },
            { text: 'CH17. 읽기/쓰기 경로와 구성요소', link: '/study/observability/17-loki-read-write-path' },
            { text: 'CH18. LogQL', link: '/study/observability/18-logql' },
            { text: 'CH19. 로그 파이프라인과 스토리지', link: '/study/observability/19-log-pipeline-storage' },
          ],
        },
        {
          text: '트레이스 — Tempo & OpenTelemetry',
          collapsible: false,
          children: [
            { text: 'CH20. 분산 트레이싱 기초', link: '/study/observability/20-distributed-tracing-basics' },
            { text: 'CH21. OpenTelemetry', link: '/study/observability/21-opentelemetry' },
            { text: 'CH22. Tempo 아키텍처', link: '/study/observability/22-tempo-architecture' },
            { text: 'CH23. TraceQL과 span metrics', link: '/study/observability/23-traceql-spanmetrics' },
          ],
        },
        {
          text: '프로파일 — Pyroscope',
          collapsible: false,
          children: [
            { text: 'CH24. 연속 프로파일링 기초', link: '/study/observability/24-continuous-profiling-basics' },
            { text: 'CH25. Pyroscope 아키텍처', link: '/study/observability/25-pyroscope-architecture' },
            { text: 'CH26. 프로파일 타입과 eBPF', link: '/study/observability/26-profile-types-ebpf' },
            { text: 'CH27. 플레임그래프와 트레이스 연계', link: '/study/observability/27-flamegraph-trace-integration' },
          ],
        },
        {
          text: '수집 파이프라인 — Alloy',
          collapsible: false,
          children: [
            { text: 'CH28. Alloy 개요와 컴포넌트 모델', link: '/study/observability/28-alloy-overview' },
            { text: 'CH29. Alloy 파이프라인 구성', link: '/study/observability/29-alloy-pipelines' },
            { text: 'CH30. Collector vs Alloy', link: '/study/observability/30-collector-vs-alloy' },
          ],
        },
        {
          text: '통합·상관관계 — Grafana',
          collapsible: false,
          children: [
            { text: 'CH31. 데이터소스와 대시보드', link: '/study/observability/31-grafana-datasources-dashboards' },
            { text: 'CH32. 시그널 상관관계', link: '/study/observability/32-signal-correlation' },
            { text: 'CH33. 대시보드 as-code', link: '/study/observability/33-dashboard-as-code' },
          ],
        },
        {
          text: '운영 심화 (SRE)',
          collapsible: false,
          children: [
            { text: 'CH34. 카디널리티 관리와 비용', link: '/study/observability/34-cardinality-cost' },
            { text: 'CH35. 장기 저장 — Mimir', link: '/study/observability/35-mimir-longterm-storage' },
            { text: 'CH36. HA·멀티테넌시·페더레이션', link: '/study/observability/36-ha-multitenancy-federation' },
            { text: 'CH37. Kubernetes 배포', link: '/study/observability/37-kubernetes-deployment' },
            { text: 'CH38. 프로덕션 운영과 트러블슈팅', link: '/study/observability/38-production-troubleshooting' },
          ],
        },
        {
          text: '생태계 확장 — LGTM 너머',
          collapsible: false,
          children: [
            { text: 'CH39. Beyla — eBPF 자동 계측', link: '/study/observability/39-beyla-autoinstrumentation' },
            { text: 'CH40. Faro — 프런트엔드 관측성 (RUM)', link: '/study/observability/40-faro-frontend-observability' },
            { text: 'CH41. k6와 Synthetic Monitoring', link: '/study/observability/41-k6-synthetic-monitoring' },
            { text: 'CH42. Grafana Alerting과 IRM', link: '/study/observability/42-grafana-alerting-irm' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어집', link: '/study/observability/appendix-glossary' },
            { text: 'PromQL/LogQL/TraceQL 치트시트', link: '/study/observability/appendix-cheatsheet' },
            { text: '참고 자료', link: '/study/observability/appendix-references' },
          ],
        },
      ],
      '/study/android-internals/': [
        {
          text: '아키텍처와 하드웨어',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/android-internals/' },
            { text: 'CH1. 안드로이드 아키텍처와 진화', link: '/study/android-internals/01-architecture-evolution' },
            { text: 'CH2. 하드웨어와 SoC', link: '/study/android-internals/02-hardware-soc' },
          ],
        },
        {
          text: '파티션·스토리지·이미지',
          collapsible: false,
          children: [
            { text: 'CH3. 파티션과 파일시스템', link: '/study/android-internals/03-partitions-filesystems' },
            { text: 'CH4. 파일과 디렉토리 구조', link: '/study/android-internals/04-files-directories' },
            { text: 'CH5. 스토리지 관리와 APEX', link: '/study/android-internals/05-storage-management' },
            { text: 'CH6. 시스템 이미지와 업데이트', link: '/study/android-internals/06-images-updates' },
          ],
        },
        {
          text: '부팅과 시스템 기동',
          collapsible: false,
          children: [
            { text: 'CH7. 부트로더와 커널 부팅', link: '/study/android-internals/07-boot-process' },
            { text: 'CH8. init과 Zygote', link: '/study/android-internals/08-init-zygote' },
            { text: 'CH9. 서비스 아키텍처', link: '/study/android-internals/09-service-architecture' },
          ],
        },
        {
          text: '시스템 관리와 관찰',
          collapsible: false,
          children: [
            { text: 'CH10. 설정과 관리', link: '/study/android-internals/10-configuration' },
            { text: 'CH11. 리눅스 렌즈로 본 애플리케이션', link: '/study/android-internals/11-linux-lens' },
            { text: 'CH12. 로깅·통계·모니터링', link: '/study/android-internals/12-logging-monitoring' },
            { text: 'CH13. 전원 관리', link: '/study/android-internals/13-power-management' },
          ],
        },
        {
          text: 'AOSP 빌드와 네이티브',
          collapsible: false,
          children: [
            { text: 'CH14. AOSP 소스 빌드와 device bring-up', link: '/study/android-internals/14-building-aosp' },
            { text: 'CH15. 네이티브 레벨과 Bionic', link: '/study/android-internals/15-native-level' },
            { text: 'CH16. SELinux와 Verified Boot', link: '/study/android-internals/16-selinux-avb' },
          ],
        },
        {
          text: '패키지·앱·런타임',
          collapsible: false,
          children: [
            { text: 'CH17. 패키지 관리', link: '/study/android-internals/17-package-management' },
            { text: 'CH18. 애플리케이션 해부', link: '/study/android-internals/18-app-anatomy' },
            { text: 'CH19. Dalvik과 DEX', link: '/study/android-internals/19-dalvik-dex' },
            { text: 'CH20. ART 내부 구조', link: '/study/android-internals/20-art-internals' },
          ],
        },
        {
          text: 'Binder와 실전',
          collapsible: false,
          children: [
            { text: 'CH21. Binder — 유저스페이스', link: '/study/android-internals/21-binder-userspace' },
            { text: 'CH22. Binder — 커널과 드라이버', link: '/study/android-internals/22-binder-kernel' },
            { text: 'CH23. 네이티브 데몬 서비스 만들기', link: '/study/android-internals/23-native-daemon-case-study' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어집', link: '/study/android-internals/appendix-glossary' },
            { text: '참고 자료', link: '/study/android-internals/appendix-references' },
          ],
        },
      ],
      '/study/webrtc/': [
        {
          text: 'WebRTC 기초',
          collapsible: false,
          children: [
            { text: '소개', link: '/study/webrtc/' },
            { text: 'CH1. 왜 WebRTC인가', link: '/study/webrtc/01-why-webrtc' },
            { text: 'CH2. WebRTC API 한눈에', link: '/study/webrtc/02-webrtc-api' },
            { text: 'CH3. 시그널링', link: '/study/webrtc/03-signaling' },
          ],
        },
        {
          text: '연결 수립 — SDP·NAT·ICE·TURN',
          collapsible: false,
          children: [
            { text: 'CH4. SDP와 Offer/Answer(JSEP)', link: '/study/webrtc/04-sdp-jsep' },
            { text: 'CH5. NAT와 STUN', link: '/study/webrtc/05-nat-stun' },
            { text: 'CH6. ICE', link: '/study/webrtc/06-ice' },
            { text: 'CH7. TURN', link: '/study/webrtc/07-turn' },
          ],
        },
        {
          text: '미디어와 데이터 전송',
          collapsible: false,
          children: [
            { text: 'CH8. RTP/RTCP와 코덱', link: '/study/webrtc/08-rtp-codecs' },
            { text: 'CH9. 품질 제어와 지연 예산', link: '/study/webrtc/09-quality-latency' },
            { text: 'CH10. 보안: DTLS-SRTP', link: '/study/webrtc/10-dtls-srtp' },
            { text: 'CH11. DataChannel', link: '/study/webrtc/11-datachannel' },
          ],
        },
        {
          text: '아키텍처와 운영',
          collapsible: false,
          children: [
            { text: 'CH12. 토폴로지: Mesh·SFU·MCU', link: '/study/webrtc/12-topology-sfu' },
            { text: 'CH13. 브라우저 밖 WebRTC: 디바이스 구현', link: '/study/webrtc/13-native-webrtc' },
            { text: 'CH14. WHIP/WHEP와 스트리밍', link: '/study/webrtc/14-whip-whep' },
            { text: 'CH15. 모니터링과 디버깅', link: '/study/webrtc/15-monitoring-debugging' },
          ],
        },
        {
          text: 'AWS 관리형 WebRTC — 개관과 KVS',
          collapsible: false,
          children: [
            { text: 'CH16. AWS 관리형 WebRTC 서비스 지도', link: '/study/webrtc/16-aws-landscape' },
            { text: 'CH17. KVS WebRTC 아키텍처', link: '/study/webrtc/17-kvs-architecture' },
            { text: 'CH18. KVS 시그널링 API 상세', link: '/study/webrtc/18-kvs-signaling-api' },
            { text: 'CH19. 디바이스 측 구현: KVS C SDK', link: '/study/webrtc/19-kvs-c-sdk' },
            { text: 'CH20. 뷰어·백엔드 구현', link: '/study/webrtc/20-kvs-viewer-backend' },
            { text: 'CH21. WebRTC 인제스트와 저장', link: '/study/webrtc/21-kvs-ingestion-storage' },
            { text: 'CH22. KVS 운영·보안·비용', link: '/study/webrtc/22-kvs-operations' },
          ],
        },
        {
          text: 'AWS 관리형 WebRTC — Chime SDK·IVS',
          collapsible: false,
          children: [
            { text: 'CH23. Amazon Chime SDK', link: '/study/webrtc/23-chime-sdk' },
            { text: 'CH24. Amazon IVS Real-Time Streaming', link: '/study/webrtc/24-ivs-real-time' },
          ],
        },
        {
          text: '캡스톤',
          collapsible: false,
          children: [
            { text: 'CH25. 캡스톤: 농기계 원격 영상·제어 플랫폼', link: '/study/webrtc/25-capstone-farm-platform' },
          ],
        },
        {
          text: '부록',
          collapsible: false,
          children: [
            { text: '용어집', link: '/study/webrtc/appendix-glossary' },
            { text: '참고 자료', link: '/study/webrtc/appendix-references' },
          ],
        },
      ],
    }),
    lastUpdated: false,
    contributors: false,
  }),
  //custom layout
  layout: {
    CustomLayout: path.resolve(__dirname, './theme/layouts/CustomLayout.vue'),
  },
}

export default defineUserConfig({
  // 블로그 제목과 설명
  title: '앤디 블로그',
  description: '안녕하세요! 소프트웨어 엔지니어 앤디입니다.',
  theme:theme,
  // 기본값(true)이면 쪽 하나를 열 때마다 사이트의 모든 쪽 파일을 미리 받는다. 쪽이 700개를 넘어 끈다
  shouldPrefetch: false,
  // 네비 항목을 심화 배지가 붙는 것으로 바꿔 끼운다
  alias: {
    '@theme/VPSidebarItem.vue': path.resolve(__dirname, './theme/VPSidebarItem.vue'),
  },
  markdown: {
    headers: {
      level: [1, 2, 3]  // h1부터 포함
    },
    toc: {
      level: [1, 2, 3]  // h2
    }
  },
  bundler: viteBundler({
    viteOptions: {
      optimizeDeps: {
        include: ['html2pdf.js']
      },
      build: {
        rollupOptions: {
        }
      },
      ssr: {
        noExternal: ['@vue/devtools-api', '@vue/devtools-kit'],
      },
    },
    vuePluginOptions: {},
  }),
  // 블로그 플러그인 설정
  plugins: [
    [
      '@vuepress/register-components',
      {
        componentsDir: path.resolve(__dirname, './theme/'),
      },
    ],
  ],
  extendsMarkdown: (md) => {
    const origFence = md.renderer.rules.fence
    md.renderer.rules.fence = (tokens, idx, options, env, self) => {
      const token = tokens[idx]
      if (token.info.trim() === 'mermaid') {
        return `<pre class="mermaid">${md.utils.escapeHtml(token.content)}</pre>`
      }
      return origFence(tokens, idx, options, env, self)
    }
    md.use(glossaryPlugin, { glossaries, scopes: glossaryScopes })
    // 용어 표시를 마친 다음에 문제를 부품으로 바꾼다
    md.use(quizPlugin)
  },
  onGenerated: (app) => {
    for (const [oldPath, newPath] of Object.entries(redirects)) {
      const file = app.dir.dest(`${oldPath.slice(1)}.html`)
      if (fs.existsSync(file)) continue
      fs.mkdirSync(path.dirname(file), { recursive: true })
      fs.writeFileSync(file, redirectPage(newPath))
    }
  },
  // 전역 변수로 포스트 데이터 제공
  define: {
    __POSTS__: getPosts(),
    __CATEGORIES__: getCategories(),
    __LOGS__: getLogs(),
    __BOOKS__: getBooks(),
    __STUDIES__: getStudies(),
  }
})
