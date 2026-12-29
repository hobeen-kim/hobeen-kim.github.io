// 공부하기 목록(/study/)의 분야와 순서.
// 새 스터디는 알맞은 분야의 studies에 한 줄 더한다. 여기 없는 스터디는 "그 밖의 스터디"에 저절로 나온다.
//   slug     docs/_study 아래 폴더 이름
//   title    목록에 보일 짧은 이름(없으면 소개 페이지의 title)
//   summary  한 줄 설명(없으면 소개 페이지의 description)
//   after    먼저 보면 좋은 스터디의 slug
// 분야마다 맨 앞 스터디가 넓은 자리에 놓인다. 그림은 study-figures.js가 맡는다.
// planned에는 아직 쓰지 않은 주제를 적는다. 스터디를 만들면 여기서 지운다.
export const areas = [
  {
    id: 'farm',
    name: '스마트농업과 임베디드',
    summary: '트랙터와 작업기, 드론이 서로 통신하고 움직이는 방법',
    hue: 150,
    studies: [
      { slug: 'isobus', title: 'ISOBUS', summary: 'CAN 기초부터 ISO 11783까지, 트랙터와 작업기가 주고받는 통신을 처음부터 익힌다.' },
      { slug: 'smart-agriculture', title: '스마트농업', summary: '벼와 콩과 딸기를 기르는 농장 하나가 센서, 위성, 자동조향, 온실 제어기를 직접 셈하며 고른다.' },
      { slug: 'can', title: 'CAN 통신 심화', summary: '차동 신호와 비트 타이밍, 진단과 보안까지 CAN을 끝까지 판다.', after: 'isobus' },
      { slug: 'agisostack', title: 'AgIsoStack++', summary: '오픈소스 C++ 라이브러리로 ISOBUS 통신을 직접 구현한다.', after: 'isobus' },
      { slug: 'ardupilot', title: 'ArduPilot', summary: '오토파일럿의 실제 코드를 따라가며 드론 제어를 배운다.' },
    ],
    planned: ['정밀농업', 'RTK-GPS', 'FMIS', '작물 분석', '농업 IoT', '텔레매틱스', '자율주행 농기계', 'ISOXML', '임베디드 시스템'],
  },
  {
    id: 'data',
    name: '데이터베이스',
    summary: '원리를 익히고, 느린 쿼리를 찾아 고치기까지',
    hue: 70,
    studies: [
      { slug: 'database', title: '데이터베이스', summary: '모종 가게 하나를 따라가며 SQL, 설계, 인덱스, 트랜잭션, 운영을 배운다. 장마다 면접 질문과 문제가 있다.' },
      { slug: 'db-optimization', title: 'DB 성능 최적화', summary: '슬로우 쿼리, N+1, 캐시, 커넥션, 무중단 마이그레이션을 다룬다.', after: 'database' },
    ],
    planned: ['NoSQL', '데이터 엔지니어링'],
  },
  {
    id: 'infra',
    name: '인프라와 시스템',
    summary: '서비스를 띄우고, 들여다보고, 연결하는 기술',
    hue: 245,
    studies: [
      { slug: 'kubernetes', title: '쿠버네티스와 도커', summary: '앱 하나를 컨테이너로 만들어 여러 서버로 옮기고 지키고 키운다. 명령과 출력은 실제 클러스터의 것이다.' },
      { slug: 'observability', title: '관측성과 Grafana', summary: '메트릭, 로그, 트레이스, 프로파일을 모으고 알림을 설계한다.' },
      { slug: 'webrtc', title: 'WebRTC', summary: '연결 원리부터 AWS 관리형 서비스까지, 원격 영상과 제어를 다룬다.' },
      { slug: 'android-internals', title: 'Android Internals', summary: 'AOSP를 고쳐 임베디드 장비용 안드로이드를 만드는 관점에서 부팅, init, 파티션, Binder까지 OS 속을 본다.' },
    ],
    planned: ['AWS', 'CI/CD', '네트워크', '운영체제', '백엔드', 'Spring', 'API 설계', '메시징(Kafka)', '소프트웨어 아키텍처'],
  },
  {
    id: 'auth',
    name: '보안과 인증',
    summary: '어떻게 뚫리는지 알고, 누구에게 무엇을 허락할지 정하는 방법',
    hue: 10,
    studies: [
      { slug: 'security', title: '보안', summary: '실제 침해 사고를 따라가며 어디서 끊을 수 있었는지 배우고, 계정과 코드, 클라우드, AI 도구를 지키는 설정을 직접 만든다.' },
      { slug: 'infosec-engineer', title: '정보보안기사', summary: '필기와 실기를 함께 준비한다. 장마다 기출 주제로 만든 문제와 예상 문제를 풀고, 답을 확인하면 맞았는지와 해설이 나온다.' },
      { slug: 'oauth', title: 'OAuth 2.0과 OIDC', summary: '로그인 버튼 뒤에서 오가는 요청을 처음부터 풀어 쓰고 Spring으로 직접 만든다. 장마다 면접 질문과 답이 있다.' },
      { slug: 'keycloak', title: 'Keycloak', summary: '로그인 서버를 띄워 앱을 잇고, 로그인 과정을 바꾸고, 여러 대로 운영하기까지 직접 돌려 본다.', after: 'oauth' },
      { slug: 'zanzibar', title: 'Zanzibar', summary: '구글의 권한 시스템 논문을 읽고 관계 기반 인가를 이해한다.', after: 'oauth' },
      { slug: 'spicedb', title: 'SpiceDB', summary: 'Zanzibar를 구현한 오픈소스 권한 DB를 스키마 작성부터 배포, 캐싱, Keycloak 연동까지 써 본다.', after: 'zanzibar' },
    ],
    planned: [],
  },
  {
    id: 'ai',
    name: 'AI',
    summary: '에이전트를 설계하고, 데이터로 예측하기',
    hue: 300,
    studies: [
      { slug: 'ai-agent-workflow', title: 'AI Agent 워크플로우', summary: '여러 에이전트가 역할을 나눠 일하는 시스템을 처음부터 설계하고 만든다.' },
      { slug: 'supervised-learning', title: '지도 학습', summary: 'kNN부터 그래디언트 부스팅까지, 표 데이터 예측을 배운다.' },
    ],
    planned: ['머신러닝', '딥러닝', '컴퓨터 비전', '시계열 예측', 'MLOps'],
  },
]
