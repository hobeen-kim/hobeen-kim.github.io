# 옛 판에서 빠진 사실

`check_preserve.py smart-agriculture --base 0fd61190e18a11df1940c27ff358d9b301351962` (2026-12-25). 옛 장 열넷에서 뽑은 후보 390개 가운데 새 판에 없는 것이 130개다. 하나씩 보고 이렇게 정했다.

## 되살린 것

- NTRIP: 수신기를 설정할 때 정말로 마주치는 이름이다. 14장 3절에 쓰는 차례와 함께 넣었다.

## 다른 말로 옮긴 것(빠진 것이 아니다)

- 영어로만 적었던 용어의 풀이(Real-Time Kinematic, Precise Point Positioning, Evapotranspiration, Field Capacity, Wilting Point, Telematics, Yield Mapping, Vendor Lock-in 등): 본문은 우리말 이름과 풀이로 쓴다. 영어 이름은 용어 사전이 맡는다.
- 드론을 UAV, 위성 회사를 ESA라고 적던 것, NIR과 TIR 같은 약자: 근적외선, 열적외선으로 풀어 쓴다.
- 군집 로봇: 31장 4절이 작은 기계 여러 대의 셈으로 다시 썼다.
- 곡선 주행, 나선형과 등고선 패턴, 되돌아 나오는 방법의 이름: 28장이 셈과 그림으로 다시 썼다.

## 일부러 뺀 것

- 제품과 회사의 목록(365FarmNet, FieldView, MyJohnDeere, AFS Connect, Ridder, Hoogendoorn, Agrobot, Panasonic, Naio, Carbon Robotics, KSAS 등): 근거 없이 늘어놓은 목록이었고, 사라졌거나 이름이 바뀐 것이 섞여 있다. 새 판은 셈의 근거가 있는 제품만 이름을 든다.
- 모델의 이름(YOLO, Mask R-CNN, LSTM, XGBoost, K-Means, DBSCAN): 32장과 33장은 무엇을 보고 배우고 어디서 틀리는지를 풀고, 이름은 들지 않는다.
- 조향 제어의 이름(Pure Pursuit, Stanley)과 SLAM: 처음 배우는 사람에게는 이름만 남는 내용이었다. ArduPilot 스터디가 제어를 다룬다.
- Sigfox, Zigbee, Bluetooth, Wi-Fi의 속도 표: 7장이 LoRa와 통신사의 길(NB-IoT, LTE-M)처럼 밭에서 쓸 수 있는 길만 셈해 견준다.
- 세계 인구 97억, "산업화 이전의 농업 1.0" 같은 연대표: 2장이 우리 농촌의 통계로 바꿨다.
- "병해충을 한 주 일찍 발견하면 방제 비용을 30~50퍼센트 줄인다", "우리나라 스마트 온실 보급률 8~10퍼센트": 출처가 없고 확인하지 못했다.
- BACnet, IEC 61131, OGC WMS와 WFS, ISO 11788, 탄소 시장과 농업 금융 회사: 36장이 표준을 고르는 기준으로 바꿨다.
- 농기계 통신 장의 "농기계에서는 500 kbit/s": ISOBUS는 250 kbit/s이므로 틀린 값이다. 16장은 속도를 적지 않고 ISOBUS 스터디로 잇는다.
