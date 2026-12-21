---
title: "표준 정리: Part 10 ISOXML 요소"
description: "농장 관리 컴퓨터와 TC가 주고받는 ISOXML 파일을 요소마다 정리한다. 요소끼리의 관계, 속성의 뜻과 범위, 안에 넣을 수 있는 요소, 버전 4에서 달라진 점을 담았다."
date: 2026-12-21
tags: [ISOBUS, ISO11783, 표준정리]
prev: /study/isobus/appendix-iso-part10
next: /study/isobus/appendix-iso-part10-ddop
---

# ISO 11783-10 ISOXML 요소

::: info 이 문서에 대해
ISO 11783-10:2015(2판)을 학습 목적으로 다시 정리한 비공식 요약이다. 규범으로 판단해야 할 때는 표준 문서를 확인한다.
:::

사무실에서 농작업을 계획하는 프로그램(FMIS)과 트랙터에서 작업을 지휘하는 태스크 컨트롤러(TC)는 작업 지시와 작업 기록을 파일로 주고받는다. ISO 11783-10이 정한 이 파일을 흔히 ISOXML이라고 부른다. 데이터를 꺾쇠 괄호로 묶어 글자로 적는 XML 형식을 쓰기 때문이다. 이를테면 작업자 한 사람은 이렇게 적는다.

```xml
<WKR A="WKR1" B="Kim" C="Minsu"/>
```

꺾쇠로 묶인 덩어리 하나를 요소라고 하고, `A="WKR1"`처럼 그 안에 적은 이름과 값의 짝을 속성이라고 한다. 파일을 작게 만들려고 요소는 세 글자 약어로, 속성은 글자 하나로 줄여 적는다. 그래서 파일만 보아서는 `WKR`이 작업자이고 `B`가 성이라는 것을 알 길이 없다. 이 페이지는 그 뜻을 찾아보는 자료다.

앞의 부속서 C 절은 요소들이 서로 어떻게 이어지는지를, 뒤의 부속서 D 절은 요소마다 무엇을 적는지를 다룬다. 부속서 D는 요소의 영어 이름을 알파벳 순서로 늘어놓은 것이라 주제가 뒤섞여 있다. 주제로 찾을 때는 부속서 C 절의 표에서 출발하면 된다. 표의 약어를 누르면 그 요소를 설명한 자리로 간다.

ISOXML을 처음 배운다면 [56장](/study/isobus/56-practice-isoxml)을 먼저 읽는다. 파일을 직접 만들면서 자주 쓰는 요소를 익히는 장이다. 함께 오가는 바이너리 파일은 [57장](/study/isobus/57-practice-binary-files)에, 태스크의 상태와 시간 기록은 [42장](/study/isobus/42-tc-task)에 있다.

표준은 반드시 지킬 것과 권하는 것을 엄격히 가른다. 이 페이지에서도 문장 끝을 보면 어느 쪽인지 알 수 있다.

- "해야 한다", "안 된다": 표준의 요구(shall)
- "좋다", "권장된다": 권고(should)
- "해도 된다": 허용(may)

괄호 안에 8.4나 A.2처럼 적은 번호는 [Part 10 정리](/study/isobus/appendix-iso-part10)의 절이고, E, F, G로 시작하는 번호는 [다음 페이지](/study/isobus/appendix-iso-part10-ddop)의 절이다. (버전 4)라고 적은 것은 이 2판에서 새로 들어온 것이라, 버전 3까지의 규칙으로 만든 파일에는 나오지 않는다.

::: details 이 페이지의 차례
[[toc]]
:::

## 요소들의 관계 (부속서 C)

### 품는 관계와 가리키는 관계 (C.1)

파일의 맨 바깥에는 루트 요소 `ISO11783_TaskData`가 하나 있고, 그 안에 고객, 제품, 장치, 그리고 작업 한 건을 뜻하는 태스크 같은 요소가 나란히 놓인다. 이 요소들은 두 가지 방법으로 이어진다. 하나는 요소 안에 다른 요소를 넣는 것이고, 다른 하나는 다른 요소의 번호(ID)를 속성에 적어 가리키는 것이다. 표준은 어떤 요소끼리 어떻게 이어지는지를 관계도로 정해 두었으며, 파일의 내용은 그 관계를 따라야 한다.

작업자 두 명과 태스크 하나를 적은 다음 예에는 두 방법이 모두 들어 있다.

```xml
<WKR A="WKR1" B="Kim"/>
<WKR A="WKR2" B="Lee"/>
<TSK A="TSK1" F="WKR1" G="2">
  <WAN A="WKR2"/>
</TSK>
```

`WAN`은 작업자를 태스크에 할당한 기록이다. 어느 태스크의 할당인지는 따로 적지 않는다. `TSK1` 안에 놓여 있는 것만으로 알 수 있기 때문이다. 누구를 할당했는지는 `A="WKR2"`로 가리킨다. 태스크의 `F`도 작업자를 가리키지만 뜻이 다르다. 실제로 일하는 사람은 Lee이고, 이 태스크를 책임지는 사람은 Kim이라는 뜻이다.

몇 개까지 이어질 수 있는지도 관계마다 정해져 있다. 태스크 하나에는 `WAN`이 없어도 되고 여러 개여도 된다. `WAN` 하나는 작업자를 꼭 한 명만 가리키지만, 작업자 한 명은 여러 `WAN`에 나올 수 있다. 한 사람이 여러 태스크의 책임자가 되는 것도 괜찮다.

자주 쓰는 요소만 골라 어느 요소가 어느 요소를 품는지 그리면 다음과 같다.

![루트 아래의 요소와 TSK, 그 안에 들어가는 요소를 나무 모양으로 잇고 주요 참조를 적은 그림](/images/study-isobus/22-isoxml-element-tree-light.png)
![루트 아래의 요소와 TSK, 그 안에 들어가는 요소를 나무 모양으로 잇고 주요 참조를 적은 그림](/images/study-isobus/22-isoxml-element-tree-dark.png)

상자의 색은 데이터의 종류를 나눈 것이다. 파란 상자는 고객, 제품, 장치처럼 자주 바뀌지 않는 기본 정보이며 **coding data**라고 부른다. 나머지는 태스크를 따라 바뀌는 **task data**다. 이 구분은 누가 고칠 수 있는지를 가른다. 차량 쪽 시스템인 MICS는 coding data를 새로 더할 수는 있어도, 받은 것을 고치거나 지우면 안 된다(8.4).

오른쪽 아래의 주황색 글자는 가리키는 관계를 적은 것이다. IDREF는 다른 요소의 ID를 적는 속성을 XML에서 부르는 이름이고, 첫 줄은 `TSK`의 `C`, `D`, `E`, `F`가 고객, 농장, 필지, 작업자를 가리킨다는 뜻이다.

요소는 모두 54가지이고, 주제로 나누면 여덟 묶음이 된다. 아래 표에는 저마다 무엇을 담고 어디에 놓이는지를 적었다. 이 가운데 `AFE`, `BSN`, `CAT`, `GAN`, `GGP`, `GPN`, `GST`, `PRN`, `TCC`의 아홉 가지는 버전 4에서 생겼다.

### 파일을 이루는 요소

한 번에 주고받는 파일은 여러 개일 수 있고, 그 묶음을 파일 세트라고 한다. 중심은 언제나 `TASKDATA.XML`이며, 그 안의 모든 것을 루트가 감싼다. 내용이 많으면 요소를 다른 XML 파일로 빼내고 `XFR`로 가리킨다. 표준이 정한 요소로 나타낼 수 없는 제조사의 자료는 `AFE`로 첨부하고, 파일을 만든 TC가 무엇을 할 수 있는지는 `TCC`에 적는다. 이 다섯 가운데 coding data로 분류된 것은 `AFE`뿐이다(8.4).

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`ISO11783_TaskData`](#iso11783-taskdata-d-32) | 파일의 버전과 만든 쪽 | 파일의 맨 바깥 |
| [`XFR`](#xfr-externalfilereference-d-55) | 빼낸 XML 파일의 이름 | 루트 |
| [`XFC`](#xfc-externalfilecontents-d-54) | 빼낸 요소들 | 빼낸 파일의 맨 바깥 |
| [`AFE`](#afe-attachedfile-d-3) | 첨부한 파일의 이름과 종류 | 루트 |
| [`TCC`](#tcc-taskcontrollercapabilities-d-47) | 파일을 만든 TC의 능력 | 루트 |

### 고객, 땅, 사람

누구의 어느 땅에서 누가 일하는지는 이 요소들로 나타낸다. 농장과 필지는 고객의 ID를 적어 주인을 가리키고, 필지는 농장과 작물, 품종도 같은 방법으로 가리킨다. 거꾸로 고객 쪽에는 농장이나 필지의 목록이 없다. 모두 coding data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`CTR`](#ctr-customer-d-16) | 고객 | 루트 |
| [`FRM`](#frm-farm-d-26) | 농장 | 루트 |
| [`PFD`](#pfd-partfield-d-37) | 필지, 태스크를 붙이는 땅 | 루트 |
| [`CTP`](#ctp-croptype-d-13) | 작물 | 루트 |
| [`CVT`](#cvt-cropvariety-d-14) | 작물의 품종 | `CTP` |
| [`WKR`](#wkr-worker-d-52) | 작업자 | 루트 |

### 제품과 작업의 종류

비료, 약제, 종자, 거두어들인 농산물까지 태스크에 들고 나는 것은 모두 제품(`PDT`)이다. 비슷한 제품은 `PGP`로 묶고, 섞어 쓰는 제품에는 재료를 `PRN`으로 적는다. 그 제품으로 하는 일은 목적(`CPC`)과 방법(`OTQ`)으로 나눠 적는다. 시비가 목적이라면 액체 비료를 쓰는 것이 방법이다. 모두 coding data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`PGP`](#pgp-productgroup-d-44) | 제품의 묶음 | 루트 |
| [`PDT`](#pdt-product-d-42) | 제품 | 루트 |
| [`PRN`](#prn-productrelation-d-45) | 혼합물에 들어가는 재료 | `PDT` |
| [`CPC`](#cpc-culturalpractice-d-15) | 작업의 목적 | 루트 |
| [`OTQ`](#otq-operationtechnique-d-34) | 작업의 방법 | 루트 |
| [`OTR`](#otr-operationtechniquereference-d-35) | 목적에 쓸 수 있는 방법을 가리킴 | `CPC` |

### 장치

`DVC`는 작업기가 TC에 올리는 자기소개인 DDOP를 XML로 옮긴 것이다([48장](/study/isobus/48-ddop-basics)). 그래서 그 안의 요소들은 파일의 ID가 아니라 DDOP에서 쓰던 오브젝트 번호로 서로를 가리킨다. 장치가 주고받는 값(`DPD`)과 고정된 값(`DPT`)은 저마다 적어도 한 `DOR`이 가리켜야 한다. 모두 coding data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`DVC`](#dvc-device-d-19) | 장치 | 루트 |
| [`DET`](#det-deviceelement-d-21) | 장치를 이루는 부분 | `DVC` |
| [`DOR`](#dor-deviceobjectreference-d-22) | 그 부분에 딸린 값을 가리킴 | `DET` |
| [`DPD`](#dpd-deviceprocessdata-d-23) | TC와 주고받는 값 | `DVC` |
| [`DPT`](#dpt-deviceproperty-d-24) | 고정된 값 | `DVC` |
| [`DVP`](#dvp-devicevaluepresentation-d-25) | 장치의 값을 보여 주는 방법 | `DVC` |

### 값의 표시와 코멘트

버스와 파일에는 정수만 오가므로, 사람에게 보여 줄 단위와 소수점은 `VPN`이 되살린다. 격자 지도를 색으로 그릴 때는 `VPN`이 색 범례인 `CLD`를 가리킨다. 코멘트는 사무실에서 미리 만들어 보내 두고 현장에서 고르게 할 수 있다. 모두 coding data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`VPN`](#vpn-valuepresentation-d-51) | 정수 값을 보여 주는 방법 | 루트 |
| [`CLD`](#cld-colourlegend-d-8) | 격자 지도의 색 범례 | 루트 |
| [`CRG`](#crg-colourrange-d-9) | 값의 범위 하나에 쓸 색 | `CLD` |
| [`CCG`](#ccg-codedcommentgroup-d-6) | 코멘트의 묶음 | 루트 |
| [`CCT`](#cct-codedcomment-d-5) | 미리 만들어 둔 코멘트 | 루트 |
| [`CCL`](#ccl-codedcommentlistvalue-d-7) | 코멘트에 덧붙여 고를 값 | `CCT` |

### 도형과 안내선

점을 이으면 선이 되고, 선을 닫으면 다각형이 된다. 필지의 경계, 처방 구역, 장애물, 자동 조향이 따라갈 선을 모두 이 세 가지로 그린다. 자동 조향이 따라갈 선이 어떤 모양이고 옆으로 어떻게 늘려 갈지를 정한 것을 안내 패턴이라고 한다. 하나하나는 `GPN`에 적고, 함께 쓸 것끼리 `GGP`로 묶어 필지 안에 둔다. `PLN`, `LSG`, `PNT`는 task data이고 나머지는 coding data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`PLN`](#pln-polygon-d-39) | 다각형 | `PFD`, `TZN`, `GGP`, `GPN` |
| [`LSG`](#lsg-linestring-d-33) | 선 | `PLN`, `PFD`, `GPN` |
| [`PNT`](#pnt-point-d-38) | 점 | `LSG`, `PFD` |
| [`GGP`](#ggp-guidancegroup-d-29) | 안내 패턴의 묶음 | `PFD` |
| [`GPN`](#gpn-guidancepattern-d-30) | 안내 패턴 | `GGP` |
| [`BSN`](#bsn-basestation-d-4) | 측위 기지국 | 루트 |

### 태스크와 할당

앞에 나온 작업자, 장치, 제품, 코멘트, 안내 패턴이 한데 모이는 곳이 `TSK`다. 이것들을 태스크에 붙이는 일을 할당이라고 하며, 무엇을 붙이느냐에 따라 쓰는 요소가 다르다. 언제부터 언제까지였는지는 할당 안에 `ASP`를 하나 넣어 적는다. 모두 task data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`TSK`](#tsk-task-d-46) | 태스크 | 루트 |
| [`OTP`](#otp-opertechpractice-d-36) | 이 태스크의 목적과 방법 | `TSK` |
| [`WAN`](#wan-workerallocation-d-53) | 작업자 할당 | `TSK` |
| [`DAN`](#dan-deviceallocation-d-20) | 장치 할당 | `TSK` |
| [`PAN`](#pan-productallocation-d-43) | 제품 할당 | `TSK` |
| [`CAN`](#can-commentallocation-d-10) | 코멘트 할당 | `TSK` |
| [`GAN`](#gan-guidanceallocation-d-28) | 안내 패턴 할당 | `TSK` |
| [`GST`](#gst-guidanceshift-d-31) | 안내 패턴을 옮긴 기록 | `GAN` |
| [`CAT`](#cat-controlassignment-d-12) | 목표값을 주고받을 두 CF의 짝 | `TSK` |
| [`CNN`](#cnn-connection-d-11) | 두 장치가 맞물린 자리 | `TSK` |
| [`ASP`](#asp-allocationstamp-d-2) | 할당한 시각 | 할당 요소와 `GST` |

### 처방과 기록

어디에 얼마를 뿌릴지는 `TZN`과 `GRD`에, 무엇을 언제 기록할지는 `DLT`에 적어 보낸다. 작업하면서 잰 값은 `TIM` 안에 담거나, 많으면 바이너리 파일에 쌓고 `TLG`로 가리킨다. 모두 task data다.

| 약어 | 담는 것 | 놓이는 곳 |
|---|---|---|
| [`TZN`](#tzn-treatmentzone-d-50) | 같은 값으로 처리할 구역 | `TSK` |
| [`PDV`](#pdv-processdatavariable-d-41) | 구역에 쓸 값 | `TZN`, `PDV` |
| [`GRD`](#grd-grid-d-27) | 격자로 나눈 처방 | `TSK` |
| [`DLT`](#dlt-datalogtrigger-d-17) | 기록할 값과 기록하는 때 | `TSK` |
| [`TIM`](#tim-time-d-48) | 시간 구간 | `TSK`, `TLG`의 헤더 파일 |
| [`DLV`](#dlv-datalogvalue-d-18) | 기록한 값 | `TIM` |
| [`PTN`](#ptn-position-d-40) | 잰 위치 | `TIM`, `ASP` |
| [`TLG`](#tlg-timelog-d-49) | 로그 파일의 이름 | `TSK` |

## 요소와 속성 (부속서 D)

### 표와 값을 읽는 법 (D.1)

다음 절부터는 요소마다 하는 일을 먼저 적고 속성을 표로 늘어놓는다. 표의 첫 열은 파일에 적는 글자다. 반드시 있어야 하는 속성에는 (필수)를 붙였고, 표시가 없으면 빼도 되는 속성이다.

둘째 열은 표준이 붙인 이름으로, 파일에는 나오지 않는다. 이름은 대부분 요소 이름으로 시작하기 때문에 되풀이되는 그 부분을 `~`로 줄였다. `FRM`의 `~Designator`는 FarmDesignator라고 읽으면 된다. 자주 나오는 Designator는 사람이 읽을 이름이라는 뜻이다. 표준은 안에 넣을 수 있는 요소도 이 표에 함께 적지만, 여기서는 표 아래에 자식이라는 말로 따로 적었다.

셋째 열에 나오는 말은 다음과 같이 읽는다. 괄호 안은 그 형식을 XML에서 부르는 이름이다.

- ID: 이 요소의 번호(xs:ID)
- 참조: 다른 요소의 ID(xs:IDREF)
- 최대 32자: 글자(xs:string)
- 1~3: 정해진 번호 가운데 하나(xs:NMTOKEN)이거나 정수(xs:long, xs:unsignedByte 등)
- 0.0~65.0: 소수(xs:decimal)
- 16진수 4자리: 바이트를 16진수 글자로 적은 것(xs:hexBinary)
- 시각: 날짜와 시각(xs:dateTime)

ID는 요소의 약어 뒤에 숫자를 붙인 4~14자의 글자다. 표준은 이 모양을 `(FRM|FRM-)([0-9])+`처럼 적는다. FMIS가 만든 요소는 `FRM1`처럼 양수를, MICS가 만든 요소는 `FRM-1`처럼 음수를 쓴다. 같은 ID가 파일 세트 안에 둘 있으면 안 되고, 숫자 앞에 0을 붙여도 안 된다. 0과 −2147483648은 예약된 번호라서 쓰지 못한다(8.4). 참조에는 가리킬 요소의 ID를 하나만 적는다.

값의 종류를 나타내는 번호인 DDI는 16진수 4자리로 적는다. DDI 6은 `0006`이고 DDI 119는 `0077`이다. 버스에서 주소 하나를 쓰는 기능 단위를 CF라고 하는데, 그 이름인 NAME은 8바이트라서 16자리가 된다.

위도와 경도는 GPS가 쓰는 좌표 기준인 WGS84의 도(°)이고, 북쪽과 동쪽이 양수다. 고도는 WGS84가 지구를 본뜬 타원체의 표면에서 잰 높이이며 단위는 mm다. 색은 0~254의 번호로 적는다. 작업기의 화면을 보여 주는 단말인 VT의 표준 팔레트에서 그 번호가 붙은 색이라는 뜻이다([Part 6의 A.3](/study/isobus/appendix-iso-part06-objects-1)).

#### 시각과 시간대

시각은 `2026-04-13T09:30:00.250+09:00`처럼 날짜와 시각을 `T`로 이어 적는다. 초의 소수점 아래와 맨 끝의 시간대는 없을 수도 있고, 모두 적으면 29자가 된다.

끝의 `+09:00`은 세계 공통의 기준 시각인 UTC보다 아홉 시간 빠른 곳의 시각이라는 표시다. 차이는 −14:00부터 +14:00까지 적을 수 있다. 미국 동부 표준시는 다섯 시간 늦으므로 `-05:00`이고, UTC 그대로인 시각에는 `Z`를 붙인다. 아무것도 붙어 있지 않으면 로컬 시간이라는 뜻이다. UTC라고 짐작하면 안 된다.

버전 4부터는 시간대를 아는 시스템이라면 반드시 적어야 한다. UTC로 바꿔 `Z`를 붙여도 되고, 로컬 시간에 차이를 붙여도 된다. 여러 시간대에서 온 기록을 FMIS가 한 기준으로 맞추려면 이 정보가 있어야 하기 때문이다. 시간대를 모르는 시스템만 로컬 시간을 그대로 적는다.

버전 3까지는 시간대를 적을 자리가 없었다. 그런 파일에서는 바이너리 로그에 UTC와 로컬 시간이 함께 기록되어 있을 때만 둘의 차이로 시간대를 알 수 있다. 이렇게 알아낸 시간대는 같은 파일 세트에 든 모든 시각에 적용해도 된다.

### ASP: AllocationStamp (D.2)

작업자가 교대하거나 탱크에 약제를 채우는 것처럼, 태스크에 무언가를 할당한 일에는 언제였는지가 함께 남아야 한다. `ASP`는 그 시각을 찍는 도장이다. 할당을 적는 요소인 [`CAN`](#can-commentallocation-d-10), [`DAN`](#dan-deviceallocation-d-20), [`PAN`](#pan-productallocation-d-43), [`WAN`](#wan-workerallocation-d-53), [`GAN`](#gan-guidanceallocation-d-28), [`CAT`](#cat-controlassignment-d-12) 안에 놓이며, 안내 패턴을 옮긴 기록인 [`GST`](#gst-guidanceshift-d-31)에도 들어간다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | Start | 시작한 시각 |
| B | Stop | 끝난 시각 |
| C | Duration | 걸린 시간(초), 0~2³²−2 |
| D (필수) | Type | 계획(1), 실제(4) |

`D`는 누가 적었느냐에 따라 정해진다. FMIS가 적은 `ASP`는 모두 계획(planned)이어야 하고, MICS가 적은 `ASP`는 모두 실제로 일어난 일(effective)이어야 한다.

끝이 있는 할당이라면 `A`와 함께 `B`나 `C` 가운데 하나를 적는다. `C`는 시작부터 끝까지 흐른 시간이고 언제나 양수라서, 둘 중 하나만 있으면 나머지는 셈으로 나온다. `A`만 적고 끝을 비워 두는 것도 허용된다. 이미 기록한 할당은 고치면 안 되고, 달라진 것이 있으면 새 할당을 더한다(6.4).

원하면 자식으로 [`PTN`](#ptn-position-d-40)을 두 개까지 넣는다. 첫째는 시작한 자리, 둘째는 끝난 자리다. 하나만 있으면 시작한 자리로 읽는다(6.2).

```xml
<ASP A="2026-04-13T09:30:00+09:00" C="3600" D="4">
  <PTN A="37.5005" B="127.0005" D="4"/>
</ASP>
```

오전 9시 30분부터 한 시간 동안이었다는 실제 기록이다. 시작한 자리는 북위 37.5005도, 동경 127.0005도다.

### AFE: AttachedFile (D.3)

표준이 정한 요소로 나타낼 수 없는 제조사의 자료를 파일 세트에 함께 실을 때 쓴다. 파일마다 `AFE`를 하나씩 루트 아래에 둔다. 버전 4에서 생겼다.

첨부하는 파일은 `TASKDATA.XML`과 같은 디렉터리에 있어야 한다. 이름은 앞부분 8자와 확장자 3자로 된 8.3 형식으로, 모두 대문자로 짓는 것이 권장된다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | FilenameWith<wbr>Extension | 파일 이름, 12자 |
| B (필수) | Preserve | 보존할지, 1~2 |
| C (필수) | ManufacturerGLN | 제조사의 GLN, 최대 32자 |
| D (필수) | FileType | 파일의 종류, 1~254 |
| E | FileVersion | 파일의 버전, 최대 32자 |
| F | FileLength | 길이(바이트), 0~2³²−2 |

`A`에는 `PROPDATA.BIN`처럼 확장자까지 적는다. 쓸 수 있는 글자는 대문자 A~Z와 숫자 0~9다. 8.3 형식은 권장이라고 했지만 `A`의 길이가 12자로 정해져 있으니, 앞부분 8자와 점, 확장자 3자를 꽉 채워야 한다. 같은 이름을 두 번 쓰면 안 된다.

`B`는 TC가 이 파일을 FMIS에 되돌려 줘야 하는지를 알린다. 1이면 TC는 `AFE`를 빼고 파일을 곧바로 지워도 된다. 2면 `AFE`와 파일을 모두 보존했다가, FMIS로 돌려보내는 파일 세트에 다시 넣어야 한다. TC에 넣을 새 언어 파일처럼 되돌려 받을 까닭이 없는 파일에는 반드시 1을 적는다. 쓸데없이 오가는 데이터를 줄이기 위해서다.

`C`와 `D`는 함께 읽는다. `C`의 GLN(Global Location Number)은 GS1이라는 국제기구의 체계로 회사나 사업장에 매긴 번호이고, 아래 예처럼 URI 꼴로 적는다. `C`가 비어 있으면 표준이 미리 정한 첨부 파일이라는 뜻이고, 이때 `D`의 1~127이 그 종류를 나타낸다. 지금 정해진 것은 1번인 LINKLIST뿐이다. 이 파일은 이름이 `LINKLIST.XML`로 고정되어 있고, `TASKDATA.XML` 하나에 하나까지만 둘 수 있다(E.1). `C`에 GLN이 적혀 있으면 `D`의 값은 제조사가 알아서 정한다. 128~254가 제조사의 몫으로 남겨 둔 번호다.

다른 제조사가 만든 첨부 파일이고 미리 정해진 종류도 아니면, TC는 그 내용을 무시해도 된다. `E`의 버전은 `TASKDATA.XML`과 첨부 파일이 서로 맞는 짝인지 가리는 데 쓴다.

```xml
<AFE A="LINKLIST.XML" B="2" C="" D="1"/>
<AFE A="PROPDATA.BIN" B="1" C="urn:epc:id:sgln:0614141.12345.0" D="128"/>
```

첫 줄은 표준이 정한 LINKLIST를 보존했다가 돌려 달라는 뜻이다. 둘째 줄은 제조사 고유의 파일이고 돌려받지 않아도 된다. 여기 적은 GLN은 예시 값이다.

### BSN: BaseStation (D.4)

위성 측위의 오차를 바로잡아 주는 기지국 하나다. 안내 패턴을 기록할 때 어느 기지국을 썼는지 [`GPN`](#gpn-guidancepattern-d-30)이 이 요소를 가리켜 남긴다. 루트 아래에 놓이고, 버전 4에서 생겼다. 속성은 모두 필수다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 기지국 이름, 최대 32자 |
| C (필수) | ~North | 위도, −90~90 |
| D (필수) | ~East | 경도, −180~180 |
| E (필수) | ~Up | 고도(mm), −2³¹+1~2³¹−1 |

### CCT: CodedComment (D.5)

작업하는 운전자가 화면에 글을 치기는 번거롭다. 그래서 자주 쓸 코멘트를 사무실에서 미리 만들어 보내고, 현장에서는 고르기만 하게 한다. `CCT`가 그 코멘트 하나이며, 고른 결과는 [`CAN`](#can-commentallocation-d-10)으로 태스크에 남는다. 루트 아래에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 코멘트의 글, 최대 32자 |
| C (필수) | ~Scope | 적용되는 범위, 1~3 |
| D | ~GroupIdRef | 묶음 [`CCG`](#ccg-codedcommentgroup-d-6) 참조 |

`C`는 코멘트가 어디까지 적용되는지를 나타낸다.

- 1(point): 주유나 작업 중단처럼 한 지점에서 있었던 일
- 2(global): 날씨나 흙의 상태처럼 태스크 전체에 걸친 일
- 3(continuous): 엉겅퀴가 자란 구간처럼 시작과 끝이 있는 일

코멘트에 정도를 덧붙이고 싶으면 자식으로 [`CCL`](#ccl-codedcommentlistvalue-d-7)을 여러 개 둔다. 운전자는 코멘트를 고르면서 그 가운데 하나를 함께 고른다.

### CCG: CodedCommentGroup (D.6)

코멘트가 많아지면 현장의 화면에서 찾기가 번거로워진다. `CCG`는 비슷한 코멘트를 묶어 찾기 쉽게 한다. 잡초라는 묶음에 캐모마일, 개밀, 엉겅퀴를 넣는 식이다. 루트 아래에 놓이고, 속성은 `A`(ID)와 `B`(Designator, 묶음 이름, 최대 32자) 둘이며 모두 필수다.

묶음에는 자기에게 속한 코멘트의 목록이 없다. MICS가 묶음의 내용을 보여 주려면 모든 `CCT`를 훑어, `D`에 이 묶음의 ID를 적은 것을 골라야 한다. 코멘트 하나가 속할 수 있는 묶음은 하나뿐이다.

### CCL: CodedCommentListValue (D.7)

코멘트에 덧붙여 고르는 값 하나다. 낮음, 중간, 높음 같은 정도나 작물의 생육 단계를 적는다. 언제나 [`CCT`](#cct-codedcomment-d-5) 하나에 속하고, 그 코멘트를 태스크에 달 때 [`CAN`](#can-commentallocation-d-10)이 이 가운데 하나를 가리킨다. 속성은 `A`(ID)와 `B`(Designator, 값의 글, 최대 32자) 둘이며 모두 필수다.

묶음과 코멘트와 값을 함께 적으면 다음과 같다.

```xml
<CCG A="CCG1" B="잡초"/>
<CCT A="CCT1" B="엉겅퀴" C="3" D="CCG1">
  <CCL A="CCL1" B="제곱미터당 10포기"/>
  <CCL A="CCL2" B="제곱미터당 20포기"/>
</CCT>
```

### CLD: ColourLegend (D.8)

격자 지도에 값을 색으로 그릴 때 쓰는 범례다. 어느 값에 무슨 색을 쓸지는 자식인 [`CRG`](#crg-colourrange-d-9)가 하나씩 정하고, 어느 범위에도 들지 않는 값은 `B`의 기본 색으로 그린다. 루트 아래에 놓이며 [`VPN`](#vpn-valuepresentation-d-51)이 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B | DefaultColour | 기본 색, 0~254 |

`CRG`는 적어도 하나 있어야 한다.

```xml
<CLD A="CLD1" B="8">
  <CRG A="0" B="9999" C="10"/>
  <CRG A="10000" B="19999" C="2"/>
</CLD>
```

이 범례를 쓰면 값이 15000인 칸은 2번 색으로, 25000인 칸은 기본 색인 8번으로 그려진다.

### CRG: ColourRange (D.9)

[`CLD`](#cld-colourlegend-d-8) 안에서 값의 범위 하나에 쓸 색을 정한다. 속성은 모두 필수이고, 양 끝의 값도 범위에 든다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | MinimumValue | 가장 작은 값, −2³¹+1~2³¹−1 |
| B (필수) | MaximumValue | 가장 큰 값, −2³¹+1~2³¹−1 |
| C (필수) | Colour | 색, 0~254 |

### CAN: CommentAllocation (D.10)

태스크에 단 코멘트 하나다. 미리 만들어 둔 `CCT`를 고르거나, 운전자가 짧은 글을 직접 적는다. [`TSK`](#tsk-task-d-46) 안에 놓인다. 통신 규격인 CAN과는 글자만 같을 뿐 상관이 없다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A | CodedComment<wbr>IdRef | 코멘트 [`CCT`](#cct-codedcomment-d-5) 참조 |
| B | CodedComment<wbr>ListValueIdRef | 고른 값 [`CCL`](#ccl-codedcommentlistvalue-d-7) 참조 |
| C | FreeCommentText | 직접 적은 글, 최대 32자 |

셋 다 선택이지만 아무렇게나 섞을 수는 없다. `CAN` 하나에는 `A`로 코멘트를 가리키거나 `C`에 글을 적거나, 둘 가운데 하나만 해야 한다. `B`에는 `A`가 가리키는 `CCT` 안에 있는 `CCL`만 적어야 한다. 언제 어디서 단 코멘트인지는 자식 [`ASP`](#asp-allocationstamp-d-2) 하나로 적는다.

코멘트를 한 번 달면 `CAN`도 하나만 기록해야 한다. 시작과 끝이 있는 continuous 코멘트도 마찬가지다. 시작할 때 그 시각과 자리를 담은 `CAN`을 만들고, 끝나면 같은 `CAN`의 `ASP`에 끝난 시각을 더한다. 위치는 시작한 자리 그대로 둔다.

그 사이에 지나간 자리는 로그 파일에 남는다. 그래서 TC는 continuous 코멘트가 시작되면 시각과 위치가 바이너리 로그([`TLG`](#tlg-timelog-d-49))에 기록되고 있는지 확인하고, 아니라면 1초에 한 번씩 기록하도록 켜야 한다. 이런 코멘트가 모두 끝났고 달리 기록할 까닭도 없으면 다시 꺼야 한다.

### CNN: Connection (D.11)

트랙터에 살포기를 달면, TC는 살포기의 노즐이 트랙터의 위성 안테나에서 얼마나 떨어져 있는지 계산해야 한다. 그런데 두 장치의 치수는 저마다 자기 기준점에서 잰 값이다. 어느 연결부와 어느 연결부가 맞물렸는지를 알아야 두 치수를 이을 수 있고, `CNN`이 그것을 적는다. [`TSK`](#tsk-task-d-46) 안에 놓여 그 태스크에서만 쓰인다. 속성은 모두 필수다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | DeviceIdRef_0 | 첫째 장치 [`DVC`](#dvc-device-d-19) 참조 |
| B (필수) | Device<wbr>ElementIdRef_0 | 첫째 장치의 연결부 [`DET`](#det-deviceelement-d-21) 참조 |
| C (필수) | DeviceIdRef_1 | 둘째 장치 `DVC` 참조 |
| D (필수) | Device<wbr>ElementIdRef_1 | 둘째 장치의 연결부 `DET` 참조 |

`B`의 `DET`는 `A`의 장치에, `D`의 `DET`는 `C`의 장치에 속해야 한다. 그리고 두 `DET` 모두 종류가 연결부(connector, `DET`의 `C`가 6)여야 한다.

```xml
<CNN A="DVC1" B="DET3" C="DVC2" D="DET9"/>
```

`DVC1`이 트랙터이고 `DVC2`가 살포기라면, 트랙터의 연결부 `DET3`에 살포기의 연결부 `DET9`를 달았다는 뜻이다.

### CAT: ControlAssignment (D.12)

작물의 상태를 재는 센서가 정한 살포량을, TC를 거치지 않고 살포 장치가 바로 받아 쓰게 할 수 있다. 이 방식을 Peer Control이라고 한다([47장](/study/isobus/47-tc-totals-logging-peer)). `CAT`는 목표값을 보내는 CF(setpoint value source)와 받아 쓰는 CF(setpoint value user)의 짝을 적어 둔다. 태스크를 다시 시작할 때 운전자에게 또 묻지 않고 같은 짝을 맺기 위해서다. FMIS가 미리 짝을 정해 보내도 된다. [`TSK`](#tsk-task-d-46) 안에 놓이고, 버전 4에서 생겼다.

속성은 일곱 개이고 모두 필수다. 그 가운데 여섯은 보내는 쪽과 받는 쪽의 값이 짝을 이룬다.

| 적는 것 | 보내는 쪽 | 받는 쪽 |
|---|---|---|
| CF의 NAME, 16진수 16자리 | A | B |
| DDOP의 structure label | C | D |
| 장치 요소의 번호, 0~4095 | E | F |

표준의 이름은 `A`가 SourceClientNAME, `C`가 SourceDeviceStructureLabel, `E`가 SourceDeviceElementNumber다. 받는 쪽은 Source 자리에 User가 들어간다. 나머지 하나인 `G`(ProcessDataDDI)에는 둘이 주고받을 값의 DDI를 적는다. structure label은 [`DVC`](#dvc-device-d-19)의 `F`와 같은 모양이다.

짝이 되려면 두 장치의 DDOP에도 표시가 있어야 한다. 보내는 쪽은 그 DDI의 [`DPD`](#dpd-deviceprocessdata-d-23)에 control source를, 받는 쪽은 settable을 켜 둔다.

자식으로는 [`ASP`](#asp-allocationstamp-d-2)를 하나 둘 수 있다. 같은 두 CF와 같은 DDI의 `CAT`가 한 태스크에 여러 개 있을 수도 있는데, 짝을 맺었던 시간을 구간마다 남긴 것이다. 이럴 때는 시각이 가장 늦은 `CAT`로 짝을 다시 맺어야 한다.

### CTP: CropType (D.13)

필지에서 기르는 작물 하나다. 밀이나 보리처럼 종류를 적고, 품종은 자식 [`CVT`](#cvt-cropvariety-d-14)로 여러 개 둘 수 있다. 루트 아래에 놓이며 [`PFD`](#pfd-partfield-d-37)가 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 작물 이름, 최대 32자 |
| C | Product<wbr>GroupIdRef | 제품 묶음 [`PGP`](#pgp-productgroup-d-44) 참조(버전 4) |

`C`는 땅에서 자라는 작물과 창고에 있는 제품을 잇는다. 같은 밀이라도 필지에서는 작물이지만, 종자나 수확물로 다룰 때는 제품이다. 종류가 CropType인 `PGP`를 `C`로 가리켜 두면, 필지의 작물과 그 작물에서 나온 제품을 서로 맞춰 볼 수 있다.

### CVT: CropVariety (D.14)

[`CTP`](#ctp-croptype-d-13) 하나에 속하는 품종이다. 필지에 어떤 품종을 심었는지 적을 때 [`PFD`](#pfd-partfield-d-37)가 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 품종 이름, 최대 32자 |
| C | ProductIdRef | 제품 [`PDT`](#pdt-product-d-42) 참조(버전 4) |

`C`는 품종에서 `CTP`의 `C`와 같은 일을 한다. 종류가 CropType인 `PGP`에 묶인 제품을 가리킨다. 다음은 작물과 품종을 제품 쪽과 이은 예다.

```xml
<PGP A="PGP1" B="밀" C="2"/>
<PDT A="PDT1" B="금강밀" C="PGP1"/>
<CTP A="CTP1" B="밀" C="PGP1">
  <CVT A="CVT1" B="금강밀" C="PDT1"/>
</CTP>
```

### CPC: CulturalPractice (D.15)

땅 갈기, 파종, 시비처럼 작물을 기르는 목적 하나를 이루려고 하는 일이다. 활동 하나일 수도 있고, 이어지는 활동 여러 개일 수도 있다. 루트 아래에 놓이고, 태스크에는 [`OTP`](#otp-opertechpractice-d-36)를 거쳐 붙는다. 속성은 `A`(ID)와 `B`(Designator, 일의 이름, 최대 32자) 둘이며 모두 필수다.

목적이 같아도 방법은 여럿일 수 있다. 시비라면 액체 비료나 유기질 비료, 기체 비료를 쓴다. 이럴 때는 자식으로 [`OTR`](#otr-operationtechniquereference-d-35)을 여러 개 두어 쓸 수 있는 방법을 늘어놓는다.

```xml
<OTQ A="OTQ1" B="액체 비료"/>
<OTQ A="OTQ2" B="유기질 비료"/>
<CPC A="CPC1" B="시비">
  <OTR A="OTQ1"/>
  <OTR A="OTQ2"/>
</CPC>
<TSK A="TSK1" G="1">
  <OTP A="CPC1" B="OTQ1"/>
</TSK>
```

`TSK1`은 시비 작업이고, 두 방법 가운데 액체 비료를 쓴다.

### CTR: Customer (D.16)

작업을 맡긴 고객이다. 루트 아래에 놓이며 [`TSK`](#tsk-task-d-46), [`FRM`](#frm-farm-d-26), [`PFD`](#pfd-partfield-d-37)가 가리킨다. 고객 한 명이 농장과 필지를 여럿 가질 수 있지만 `CTR`에는 그 목록이 없다. 어느 것이 이 고객의 땅인지 알려면 모든 `FRM`의 `I`와 `PFD`의 `E`를 훑어, 이 고객의 ID를 적은 것을 찾아야 한다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~LastName | 성, 최대 32자 |
| C | ~FirstName | 이름, 최대 32자 |
| D | ~Street | 도로명 주소, 최대 32자 |
| E | ~POBox | 사서함, 최대 32자 |
| F | ~PostalCode | 우편번호, 최대 10자 |
| G | ~City | 도시, 최대 32자 |
| H | ~State | 주나 도, 최대 32자 |
| I | ~Country | 나라, 최대 32자 |
| J | ~Phone | 전화번호, 최대 20자 |
| K | ~Mobile | 휴대전화, 최대 20자 |
| L | ~Fax | 팩스, 최대 20자 |
| M | ~EMail | 이메일, 최대 64자 |

### DLT: DataLogTrigger (D.17)

무엇을 언제 기록할지 TC에 알리는 주문서다. [`TSK`](#tsk-task-d-46) 안에 놓인다. TC는 이것을 읽어 작업기에 측정 명령을 보내고, 돌아온 값을 기록한다(6.8.2).

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | DataLogDDI | 기록할 값의 DDI |
| B (필수) | DataLogMethod | 기록하는 때, 1~31 |
| C | DataLogDistance<wbr>Interval | 거리 간격(mm) |
| D | DataLogTime<wbr>Interval | 시간 간격(ms) |
| E | DataLog<wbr>Threshold<wbr>Minimum | 기록할 범위의 아래쪽 값 |
| F | DataLog<wbr>Threshold<wbr>Maximum | 기록할 범위의 위쪽 값 |
| G | DataLog<wbr>ThresholdChange | 기록할 만한 변화의 크기 |
| H | Device<wbr>ElementIdRef | 장치 요소 [`DET`](#det-deviceelement-d-21) 참조 |
| I | Value<wbr>Presentation<wbr>IdRef | 표시 방법 [`VPN`](#vpn-valuepresentation-d-51) 참조 |
| J | DataLogPGN | 값을 꺼낼 메시지의 PGN |
| K | DataLogPGN<wbr>StartBit | 값의 첫 비트, 0~63 |
| L | DataLogPGN<wbr>StopBit | 값의 끝 비트, 0~63 |

`C`의 범위는 0~1000000이라 1 km까지, `D`의 범위는 0~60000이라 1분까지 적을 수 있다. `E`, `F`, `G`의 범위는 −2³¹+1~2³¹−1이고, `J`는 0~2¹⁸−1이다.

#### 기록하는 때

`B`에는 아래 값을 하나 이상 더해 적는다. 시간 간격(1)과 변화(8)를 함께 쓰려면 9를 적는 식이다.

| 값 | 기록하는 때 | 함께 쓰는 속성 |
|---:|---|---|
| 1 | 시간 간격마다(time interval) | D |
| 2 | 거리 간격마다(distance interval) | C |
| 4 | 값이 범위 안일 때(threshold limits) | E, F |
| 8 | 값이 변할 때(on change) | G |
| 16 | 총계(total) | 없음 |

시간, 거리, 변화는 자유롭게 섞을 수 있다. 가장 먼저 일어난 일이 기록을 일으키고, 그 순간 켜 둔 방법이 모두 처음부터 다시 센다. 10초마다 그리고 100 이상 변할 때 기록하라고 했는데 3초 만에 100이 변했다면, 그때 한 번 기록하고 10초도 거기서부터 다시 잰다.

여기에 범위(4)를 더하면 값이 범위 안에 있는 동안만 기록한다. 값이 범위에 들어서는 순간 기록이 시작되고, 벗어나면 멈춘다. `E`와 `F`의 값도 범위에 든다. `E`가 `F`보다 크면 뜻이 뒤집혀, `E`보다 크거나 `F`보다 작을 때 기록한다. 예를 들어 `E`가 100이고 `F`가 500이면 100에서 500 사이를, `E`가 500이고 `F`가 100이면 그 사이를 뺀 나머지를 기록한다.

총계(16)는 다른 방법과 상관없이 따로 켜고 끈다. 총계는 태스크의 [`TIM`](#tim-time-d-48) 하나마다 한 번씩 저장해야 한다.

간격과 기준값에는 기록을 멈추라는 뜻의 값이 하나씩 있다.

| 태그 | 멈추라는 값 | 알아 둘 것 |
|---|---:|---|
| C | 0 | 단위는 mm |
| D | 0 | 가장 짧은 간격은 100 ms |
| E | 2³¹−1 | 경계도 범위에 든다 |
| F | −2³¹+1 | 경계도 범위에 든다 |
| G | 0 | 1이면 변할 때마다 기록 |

#### 어느 장치에서 기록하는가

`H`를 비워 두면, TC는 그 DDI를 줄 수 있는 모든 `DET`에서 값을 받아 기록해야 한다. FMIS가 `H`를 채워 보냈다면 특정 장치로 일하기로 계획했다는 뜻이다. 비워 보낸 `H`는 태스크에 장치가 할당되는 대로 MICS가 채워도 된다.

무엇을 기록할지 따로 정하지 않은 태스크라면 `A`가 `DFFF`인 `DLT`를 하나 넣어 두는 것이 권장된다. 장치마다 스스로 정해 둔 기본 값을, 장치가 정한 때에 맞춰 기록하라는 뜻이다(6.8.4).

#### 다른 메시지에 든 값을 기록하기

작업기가 DDI로 보고하지 않는 값도 버스의 메시지에서 꺼내 기록할 수 있다. 이때 `A`에는 PGN log value를 뜻하는 `DFFE`를 적어야 하고, 어느 메시지의 어느 자리인지를 `J`, `K`, `L`로 알린다. 꺼낼 수 있는 값은 32비트까지이며, 그 값을 어느 `DET`의 것으로 기록할지도 정해져 있어야 한다(6.3).

비트는 여기서만 0부터 센다. 0은 데이터 Byte 1의 가장 낮은 비트이고, `K`의 비트가 값의 가장 낮은 자리, `L`의 비트가 가장 높은 자리가 된다. 두 비트 모두 값에 들어간다. 자리를 계산하는 예는 [42장](/study/isobus/42-tc-task)에 있다.

```xml
<DLT A="0007" B="9" D="10000" G="100" H="DET2"/>
<DLT A="DFFE" B="1" D="1000" H="DET1" J="65096" K="0" L="15"/>
<DLT A="DFFF" B="31"/>
```

첫 줄은 DDI 7(실제 살포량)을 10초마다, 그리고 100 이상 변할 때마다 기록하라는 주문이다. 둘째 줄은 PGN 65096 메시지의 Byte 1~2에 든 바퀴 속도를 1초마다 기록하라는 주문이고, 셋째 줄은 연결된 모든 장치에서 기본 값을 받아 기록하라는 주문이다.

### DLV: DataLogValue (D.18)

기록한 값 하나다. 어느 장치 요소가 어떤 DDI로 얼마를 보고했는지를 담는다. 언제 어디서 잰 값인지는 이 요소를 품은 [`TIM`](#tim-time-d-48)이 알려 주고, `TIM`이 태스크 안에 있으므로 값도 모두 그 태스크의 것이 된다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ProcessDataDDI | 값의 DDI |
| B (필수) | Process<wbr>DataValue | 값, −2³¹~2³¹−1 |
| C (필수) | Device<wbr>ElementIdRef | 값을 보고한 [`DET`](#det-deviceelement-d-21) 참조 |
| D | DataLogPGN | 값을 꺼낸 메시지의 PGN |
| E | DataLogPGN<wbr>StartBit | 값의 첫 비트, 0~63 |
| F | DataLogPGN<wbr>StopBit | 값의 끝 비트, 0~63 |

`D`, `E`, `F`는 다른 메시지에서 꺼낸 값일 때만 쓰고, `D`의 범위는 0~2¹⁸−1이다. 이때 `A`에 `DFFE`를 적어야 하는 것과 비트를 0부터 세는 것은 [`DLT`](#dlt-datalogtrigger-d-17)와 같다.

```xml
<DLV A="0077" B="5400" C="DET1"/>
<DLV A="DFFE" B="2500" C="DET1" D="65096" E="0" F="15"/>
```

첫 줄은 `DET1`이 보고한 DDI 119(총 작업 시간)가 5400초였다는 기록이다. 둘째 줄은 `DLT` 절의 둘째 주문대로 PGN 65096 메시지에서 꺼낸 바퀴 속도이고, 단위가 0.001 m/s이므로 2500은 2.5 m/s다.

### DVC: Device (D.19)

작업기나 센서 시스템처럼 온전한 장치 하나다. 작업기가 TC에 올린 DDOP를 XML로 옮긴 것이기도 해서, DDOP의 오브젝트와 이 안의 요소가 거의 하나씩 짝을 이룬다(A.2~A.6). 루트 아래에 놓이며 [`CNN`](#cnn-connection-d-11)과 [`DAN`](#dan-deviceallocation-d-20)이 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B | ~Designator | 장치 이름, 최대 32자 |
| C | ~Software<wbr>Version | 소프트웨어 버전, 최대 32자 |
| D (필수) | ClientNAME | 장치의 NAME, 16진수 16자리 |
| E | ~SerialNumber | 일련번호, 최대 32자 |
| F (필수) | ~StructureLabel | DDOP의 구조를 나타내는 라벨 |
| G (필수) | ~Localization<wbr>Label | 언어와 단위를 나타내는 라벨 |

`E`에는 차량 식별 번호나 제품 식별 코드처럼, 제조사가 장치마다 다르게 붙인 번호를 적는다. ISO 11783-12가 정의한 값이다.

자식으로 [`DET`](#det-deviceelement-d-21)를 적어도 하나 두어야 한다. [`DPD`](#dpd-deviceprocessdata-d-23), [`DPT`](#dpt-deviceproperty-d-24), [`DVP`](#dvp-devicevaluepresentation-d-25)는 필요한 만큼 둔다. 다음은 살포기 하나를 설명에 필요한 만큼만 적은 예다.

```xml
<DVC A="DVC1" B="Sprayer" C="1.0" D="A00C84000DE00305"
     F="32302E302E3156" G="FF000000006F6B">
  <DET A="DET1" B="1" C="1" D="Sprayer" E="0" F="0">
    <DOR A="10"/>
  </DET>
  <DET A="DET2" B="2" C="2" D="Boom" E="1" F="1">
    <DOR A="11"/>
    <DOR A="12"/>
  </DET>
  <DPD A="10" B="0077" C="2" D="16" E="Total time"/>
  <DPD A="11" B="0001" C="2" D="8" E="Setpoint rate" F="20"/>
  <DPT A="12" B="0046" C="24000" D="Boom width" E="21"/>
  <DVP A="20" B="0" C="0.0001" D="0" E="L/ha"/>
  <DVP A="21" B="0" C="0.001" D="1" E="m"/>
</DVC>
```

장치 전체인 `DET1` 아래에 붐인 `DET2`가 있다. 붐은 목표 살포량(DDI 1)을 받을 수 있고 폭(DDI 70)이 24 m다. 이 예는 아래 `DET`부터 `DVP`까지의 절에서도 함께 쓴다.

#### 라벨의 바이트 순서

`F`와 `G`는 DDOP에서 바이트 배열이던 것을 16진수 글자로 옮긴 값이다. 옮길 때 순서가 뒤집힌다. 배열의 Byte 1이 글자의 맨 끝에 오고, 마지막 바이트가 맨 앞에 온다. 버스에서는 Byte 1부터 나가므로, 같은 라벨이 파일과 버스에서 거꾸로 보인다. 위 예의 두 라벨은 이렇게 짝을 이룬다. `XML`은 파일에 적힌 글자이고, `bus`는 버스에 나가는 순서다.

```text
F  XML  32302E302E3156
   bus  56 31 2E 30 2E 30 32
G  XML  FF000000006F6B
   bus  6B 6F 00 00 00 00 FF
```

`F`를 버스의 순서로 읽으면 `V1.0.02`라는 글자가 된다. 이 structure label은 7바이트이고 바이트마다 `00`~`FE`를 쓴다. DDOP의 구조를 구별하는 값이라 내용은 제조사가 정한다.

`G`인 localization label도 7바이트다. Byte 1~6에는 언어와 단위를 알리는 Language command 메시지의 Byte 1~6을 그대로 넣고(바이트마다 `00`~`FE`), Byte 7은 예약이라 `FF`로 채운다. 앞의 두 바이트 `6B 6F`는 언어 코드 `ko`다.

7바이트로 모자라면 structure label을 32바이트까지 더 늘릴 수 있다. 버전 4에서 생긴 기능이라 TC와 장치가 모두 버전 4 이상일 때만 써야 한다. 늘린 바이트에는 `00`~`FF`를 모두 쓸 수 있다. 늘린 바이트는 배열의 Byte 8부터라서 XML에서는 앞쪽에 붙는다. 버스에서는 두 라벨이 다 나간 뒤에 늘린 길이 1바이트가 나가고, 늘린 바이트가 그 뒤를 잇는다(A.2). 위 라벨을 `A1 A2` 두 바이트만큼 늘리면 다음과 같다.

```text
F  XML  A2A132302E302E3156
   bus  56 31 2E 30 2E 30 32  6B 6F 00 00 00 00 FF  02  A1 A2
```

버스 쪽은 앞에서부터 `F`의 7바이트, `G`의 7바이트, 늘린 길이 2, 늘린 바이트 순이다.

### DAN: DeviceAllocation (D.20)

계획한 태스크를 어느 장치로 할지, 그리고 실제로 어느 장치를 썼는지를 적는다. [`TSK`](#tsk-task-d-46) 안에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ClientNAMEValue | 장치의 NAME, 16진수 16자리 |
| B | ClientNAMEMask | 견줄 비트, 16진수 16자리 |
| C | DeviceIdRef | 장치 [`DVC`](#dvc-device-d-19) 참조 |

자식으로는 [`ASP`](#asp-allocationstamp-d-2)를 하나 둘 수 있다.

계획할 때 장치를 꼭 하나로 정할 필요는 없다. `B`가 NAME의 어느 비트를 볼지 고르기 때문이다. `B`의 비트가 1이면 `A`의 그 비트와 같아야 하고, 0이면 무엇이든 상관없다. 후보 장치의 NAME과 `A`를 저마다 `B`와 AND 연산한 결과가 같으면 계획에 맞는 장치다([42장](/study/isobus/42-tc-task)).

그래서 `DAN`은 세 가지로 쓰인다.

- 느슨한 계획: `B`로 장치의 종류만 고르고 `C`는 비운다.
- 정확한 계획: `B`를 모두 `F`로 채우고 `C`로 그 장치를 가리킨다.
- 실제 기록: 태스크를 처리하면서 TC가 새로 더한다. `B`는 비우고, 쓴 장치의 NAME과 `C`를 적는다.

기록을 더하더라도 FMIS가 넣은 계획은 고치지 않고 그대로 둔다(5.3).

```xml
<DAN A="200C000000000000" B="70FE000000000000">
  <ASP A="2026-04-13T08:00:00+09:00" B="2026-04-13T17:00:00+09:00" D="1"/>
</DAN>
<DAN A="A00C84000DE00305" C="DVC1">
  <ASP A="2026-04-13T09:30:00+09:00" B="2026-04-13T11:10:00+09:00" D="4"/>
</DAN>
```

첫째가 느슨한 계획이다. 마스크가 NAME에서 산업 분야(industry group)와 장치의 종류(device class)를 나타내는 비트만 골랐으므로, 농업 장비(2)이면서 살포기(6)인 장치라면 제조사와 일련번호가 무엇이든 맞는다. 둘째는 실제로 쓴 장치의 기록이다. 이 NAME을 같은 마스크로 거르면 `200C000000000000`이 되어 계획과 일치한다.

### DET: DeviceElement (D.21)

장치를 이루는 부분 하나다. 장치 전체, 붐, 탱크, 섹션, 연결부 같은 것이 저마다 `DET`가 된다. [`DVC`](#dvc-device-d-19) 안에 놓이고, [`CNN`](#cnn-connection-d-11), [`DLT`](#dlt-datalogtrigger-d-17), [`DLV`](#dlv-datalogvalue-d-18), [`PDV`](#pdv-processdatavariable-d-41), [`PAN`](#pan-productallocation-d-43)이 어느 부분의 이야기인지 밝힐 때 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~ObjectId | DDOP의 오브젝트 번호, 1~65534 |
| C (필수) | ~Type | 부분의 종류, 1~7 |
| D | ~Designator | 이름, 최대 32자 |
| E (필수) | ~Number | 버스에서 쓰는 번호, 0~4095 |
| F (필수) | ParentObjectId | 부모의 오브젝트 번호, 0~65534 |

번호가 셋이나 되는 까닭은 쓰이는 곳이 다르기 때문이다. `A`는 파일 안에서 다른 요소가 이 부분을 가리킬 때 쓴다. `B`는 DDOP 안에서 부모와 자식을 잇는 번호다. `E`는 버스의 Process Data 메시지에 실리는 요소 번호(element number)다(B.3.2).

모든 `DET`는 다른 `DET`나 장치 자체를 부모로 삼아야 한다. `F`가 0이면 부모는 장치이고, 그 밖의 값은 부모가 되는 `DET`의 `B`다. 이렇게 이어진 부모와 자식이 장치의 계층을 이룬다.

`C`의 종류는 다음과 같다(A.3).

| 값 | 종류 | 무엇인가 |
|---:|---|---|
| 1 | device | 장치 전체 |
| 2 | function | 붐이나 밸브 같은 기능 |
| 3 | bin | 탱크나 종자통 |
| 4 | section | 섹션 |
| 5 | unit | 노즐처럼 섹션보다 작은 단위 |
| 6 | connector | 다른 장치와 맞물리는 연결부 |
| 7 | navigation | 위성 수신기의 기준 위치 |

자식으로 [`DOR`](#dor-deviceobjectreference-d-22)을 여러 개 두어 이 부분에 딸린 값을 잇는다.

### DOR: DeviceObjectReference (D.22)

[`DET`](#det-deviceelement-d-21)에 딸린 값 하나를 가리키는 짧은 요소다. 속성은 `A`(DeviceObjectId, 1~65534) 하나이고 필수다. 여기에는 ID가 아니라 [`DPD`](#dpd-deviceprocessdata-d-23)나 [`DPT`](#dpt-deviceproperty-d-24)의 `A`에 적힌 오브젝트 번호를 적는다. `DVC` 절의 예에서 `<DOR A="11"/>`은 번호가 11인 `DPD`를 붐에 붙인다. 같은 `DPD`나 `DPT`를 여러 `DET`가 함께 가리켜도 된다(A.7).

### DPD: DeviceProcessData (D.23)

장치가 TC와 주고받을 수 있는 값 하나를 알린다. [`DVC`](#dvc-device-d-19) 안에 놓이고, [`DOR`](#dor-deviceobjectreference-d-22)이 이것을 가리켜 어느 부분의 값인지 정한다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~ObjectId | 오브젝트 번호, 1~65534 |
| B (필수) | ~DDI | 값의 DDI |
| C (필수) | ~Property | 값의 성격, 0~7 |
| D (필수) | ~TriggerMethods | 보고할 수 있는 때, 0~31 |
| E | ~Designator | 이름, 최대 32자 |
| F | DeviceValue<wbr>Presentation<wbr>ObjectId | 표시 방법 [`DVP`](#dvp-devicevaluepresentation-d-25)의 번호, 1~65534 |

`C`와 `D`에는 해당하는 값을 더해 적는다. `C`에 더할 수 있는 값은 셋이다.

- 1: 기본 묶음(default set)에 든다. TC가 값을 하나하나 고르지 않고 기본 값을 달라고 할 때 보내는 값이다(6.8.4).
- 2: TC가 값을 정해 줄 수 있다(settable).
- 4: Peer Control에서 이 값을 목표값으로 보낼 수 있다(control source, 버전 4).

2와 4는 함께 켤 수 없다. 받아 쓰는 값과 내보내는 값을 한 `DPD`가 겸하지 못한다는 뜻이다. 1을 켠 `DPD`가 있는 장치에는 DDI가 `DFFF`인 `DPD`도 하나 있어야 하고, 그 `D`는 31이어야 한다. TC가 기본 값을 달라고 할 때 이 DDI로 묻기 때문이다(6.8.4).

`D`는 [`DLT`](#dlt-datalogtrigger-d-17)의 `B`와 같은 값을 쓴다. 시간 간격 1, 거리 간격 2, 범위 4, 변화 8, 총계 16이다. `C`가 3이고 `D`가 9인 `DPD`라면 기본 묶음에 들면서 TC가 정해 줄 수 있고, 시간 간격마다 또는 변할 때 보고할 수 있다.

### DPT: DeviceProperty (D.24)

폭이나 위치처럼 바뀌지 않는 값을 DDI와 함께 적는다. [`DVC`](#dvc-device-d-19) 안에 놓이고, `DPD`와 마찬가지로 [`DOR`](#dor-deviceobjectreference-d-22)이 가리켜 어느 부분의 값인지 정한다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~ObjectId | 오브젝트 번호, 1~65534 |
| B (필수) | ~DDI | 값의 DDI |
| C (필수) | ~Value | 값, −2³¹~2³¹−1 |
| D | ~Designator | 이름, 최대 32자 |
| E | DeviceValue<wbr>Presentation<wbr>ObjectId | 표시 방법 [`DVP`](#dvp-devicevaluepresentation-d-25)의 번호, 1~65534 |

### DVP: DeviceValuePresentation (D.25)

파일과 버스에는 정수만 오가므로, 사람에게 보여 주려면 소수점과 단위를 되살려야 한다. `DVP`는 장치가 자기 값에 쓰는 그 방법이다. [`DVC`](#dvc-device-d-19) 안에 놓이며, [`DPD`](#dpd-deviceprocessdata-d-23)와 [`DPT`](#dpt-deviceproperty-d-24)가 번호로 가리킨다. 보여 줄 값은 다음 식으로 구해야 한다.

```text
보여 줄 값 = (정수 값 + Offset) × Scale
```

계산한 값은 언제나 `D`에 적은 소수 자릿수로 반올림한다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~ObjectId | 오브젝트 번호, 1~65534 |
| B (필수) | Offset | 더할 값, −2³¹~2³¹−1 |
| C (필수) | Scale | 곱할 값, 10⁻⁹~10⁸ |
| D (필수) | NumberOf<wbr>Decimals | 소수점 아래 자릿수, 0~7 |
| E | UnitDesignator | 단위, 최대 32자 |

`C`는 `0.0001`처럼 소수로 풀어 적고, 범위는 0.000000001~100000000.0이다. `DVC` 절의 예에서 붐의 폭은 24000이고 `DVP`의 `C`는 0.001, `D`는 1이다. (24000 + 0) × 0.001은 24이므로 화면에는 24.0 m로 나온다.

### FRM: Farm (D.26)

농장 하나다. 다른 농장과 따로 관리하는 필지의 모음을 나타낸다. 루트 아래에 놓이며 [`PFD`](#pfd-partfield-d-37)와 [`TSK`](#tsk-task-d-46)가 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 농장 이름, 최대 32자 |
| C | ~Street | 도로명 주소, 최대 32자 |
| D | ~POBox | 사서함, 최대 32자 |
| E | ~PostalCode | 우편번호, 최대 10자 |
| F | ~City | 도시, 최대 32자 |
| G | ~State | 주나 도, 최대 32자 |
| H | ~Country | 나라, 최대 32자 |
| I | CustomerIdRef | 고객 [`CTR`](#ctr-customer-d-16) 참조 |

`I`로 주인인 고객을 가리킨다. 농장에 딸린 필지의 목록은 여기에 없고, 필지가 `PFD`의 `F`로 농장을 가리킨다.

### GRD: Grid (D.27)

필지를 같은 크기의 칸으로 나누고 칸마다 다른 값을 처방하는 방법이다. `GRD`에는 격자의 위치와 칸의 크기, 칸의 수만 적는다. 칸에 담긴 값은 따로 둔 바이너리 파일에 있다(8.6.2). [`TSK`](#tsk-task-d-46) 안에 놓이고, 태스크 하나에 하나까지만 둘 수 있다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~MinimumNorth<wbr>Position | 남쪽 끝의 위도, −90~90 |
| B (필수) | ~MinimumEast<wbr>Position | 서쪽 끝의 경도, −180~180 |
| C (필수) | ~Cell<wbr>NorthSize | 칸의 남북 크기(도), 0.0~1.0 |
| D (필수) | ~CellEastSize | 칸의 동서 크기(도), 0.0~1.0 |
| E (필수) | ~Maximum<wbr>Column | 동쪽으로 놓인 칸 수 |
| F (필수) | ~MaximumRow | 북쪽으로 놓인 칸 수 |
| G (필수) | Filename | 파일 이름, 8자 |
| H | Filelength | 파일 길이(바이트), 0~2³²−2 |
| I (필수) | ~Type | 격자의 종류, 1~2 |
| J | Treatment<wbr>ZoneCode | 본보기로 쓸 [`TZN`](#tzn-treatmentzone-d-50)의 번호, 0~254 |

`C`와 `D`의 형식은 xs:double이라서 `1.5E-3`처럼 적어도 된다. `E`와 `F`는 이름에 Maximum이 들었지만 마지막 번호가 아니라 칸의 개수이며, 범위는 0~2³²−1이다.

`G`에는 `GRD` 뒤에 숫자 다섯 자리를 붙인 이름을 확장자 없이 적는다. 파일은 다른 파일과 같은 디렉터리에 있어야 하고, 이름은 파일 세트에 든 모든 격자 사이에서 겹치면 안 된다.

칸에 무엇을 담는지는 `I`에 따라 갈린다. 1이면 칸마다 [`TZN`](#tzn-treatmentzone-d-50)의 번호를, 2면 칸마다 값 자체를 담는다. 앞의 것을 type 1, 뒤의 것을 type 2라고 부른다. type 2에서는 `J`로 `TZN` 하나를 가리킨다. 이 `TZN`은 구역이 아니라 본보기로 쓰여, 칸에 든 값이 어느 DDI의 값인지를 알려 준다.

칸에는 자기가 몇 번째인지 적혀 있지 않다. 그래서 모든 칸을 정해진 순서로 빠짐없이 적어야 한다. 남서쪽 끝의 칸에서 시작해 동쪽으로 가고, 한 줄이 끝나면 북쪽 다음 줄로 넘어간다(6.8.1.1). 바이트를 만들고 읽는 과정은 [57장](/study/isobus/57-practice-binary-files)에 있다.

격자는 언제나 필지 하나에 맞춰 만들지만 태스크마다 따로 정의한다. 시비와 파종을 한 번에 하는 것처럼 태스크 하나에 작업이 여럿이면, FMIS가 모든 작업에 통하는 격자 하나를 만들어야 한다. 처리 능력이 작은 TC는 태스크마다 격자를 하나만 다룰 수 있기 때문이다. `TZN` 하나에 [`PDV`](#pdv-processdatavariable-d-41)를 여러 개 넣을 수 있으므로, 어느 종류의 격자로도 여러 값을 위치에 따라 함께 바꿀 수 있다.

### GAN: GuidanceAllocation (D.28)

자동 조향이 따라갈 안내 패턴을 태스크에 할당한다. [`TSK`](#tsk-task-d-46) 안에 놓이고, 버전 4에서 생겼다. 속성은 `A`(GuidanceGroupIdRef) 하나이고 필수이며, 쓸 묶음인 [`GGP`](#ggp-guidancegroup-d-29)를 가리킨다.

자식으로 [`ASP`](#asp-allocationstamp-d-2)를 꼭 하나 두어야 한다. 그 묶음을 언제부터 언제까지 썼는지가 여기에 남으므로, 작업하다가 묶음을 바꾼 이력도 따라갈 수 있다. 안내 패턴을 옮겼다면 그때마다 [`GST`](#gst-guidanceshift-d-31)를 하나씩 더한다. `GST`에도 저마다 `ASP`가 들어간다.

### GGP: GuidanceGroup (D.29)

함께 쓸 안내 패턴([`GPN`](#gpn-guidancepattern-d-30))의 묶음이다. 필지 가장자리의 선회 구역(헤드랜드)에 쓸 패턴 둘과 안쪽 본밭에 쓸 패턴 하나로 이루어진 묶음이 흔하지만, 어떤 조합이든 괜찮다. 필지의 바깥 경계가 여러 다각형으로 나뉘어 있으면 헤드랜드와 본밭의 패턴도 여러 개 필요할 수 있다. [`PFD`](#pfd-partfield-d-37) 안에 놓이고, [`GAN`](#gan-guidanceallocation-d-28)과 [`GST`](#gst-guidanceshift-d-31)가 가리킨다. 버전 4에서 생겼다.

속성은 `A`(ID, 필수)와 `B`(Designator, 묶음 이름, 최대 32자) 둘이다.

자식으로 `GPN`을 적어도 하나 두어야 한다. 하나만 둘 때는 본밭의 패턴이어야 한다. 묶음을 쓸 범위를 필지의 일부로 좁히고 싶으면 [`PLN`](#pln-polygon-d-39)도 여러 개 둘 수 있다. 표준은 이렇게 쓰는 `PLN`을 BoundaryPolygon이라고 부른다. 바깥 경계 안에 안쪽 경계를 그리면 안내에서 빼놓을 곳도 나타낼 수 있다.

### GPN: GuidancePattern (D.30)

자동 조향이나 조향 보조는 선 하나를 그어 놓고, 그 옆에 같은 간격으로 선을 계속 만들어 가며 필지를 채운다. 처음에 그은 선을 기준선, 그 옆에 만드는 선을 퍼뜨린 선이라고 하자. `GPN`에는 기준선의 종류와 퍼뜨리는 방법을 적고, 기준선의 모양은 자식인 [`LSG`](#lsg-linestring-d-33) 하나에 점으로 담는다. [`GGP`](#ggp-guidancegroup-d-29) 안에 놓이고, 버전 4에서 생겼다.

기준선은 다섯 가지다.

![기준선의 종류인 AB, A+, Curve, Pivot, Spiral과 그 옆으로 퍼뜨린 선을 그린 다섯 칸](/images/study-isobus/appendix-part10-guidance-patterns-light.png)
![기준선의 종류인 AB, A+, Curve, Pivot, Spiral과 그 옆으로 퍼뜨린 선을 그린 다섯 칸](/images/study-isobus/appendix-part10-guidance-patterns-dark.png)

실선이 기준선이고 점선이 퍼뜨린 선이다. 기준선의 모양은 점으로 정하는데, 종류마다 `LSG`에 넣을 점이 다르다. 점의 구실은 [`PNT`](#pnt-point-d-38)의 `A`로 가린다. A는 6, B는 7, 중심은 8, 그 밖의 안내점은 9다.

| 값 | 종류 | 있어야 하는 점 | 더 둘 수 있는 점 |
|---:|---|---|---|
| 1 | AB | A, B | 없음 |
| 2 | A+ | A | 없음 |
| 3 | Curve | A, B | 그 사이의 안내점 |
| 4 | Pivot | 중심 | A, B |
| 5 | Spiral | A, B | 그 사이의 안내점 |

점은 A, 안내점, B의 차례로 넣고, 안내점은 몇 개든 넣을 수 있다. A+는 점이 하나뿐이라 방향을 `G`에 적어야 하며, `G`가 없으면 무효다. Curve는 자기 선을 가로질러도 된다. Pivot은 온전한 원으로 보지만, 중심 뒤에 A와 B를 더하고 `D`에 도는 방향을 적으면 A에서 B까지의 일부만 쓴다.

퍼뜨리는 방법도 종류에 따라 다르다. AB, A+, Curve는 앞선 선과 나란히 떨어진 선을 만들고, Curve의 퍼뜨린 선은 기준선과 같은 모양으로 본다. Spiral은 앞선 선이 끝난 자리에서 다음 선을 간격만큼 떨어뜨려 이어 간다. 끊기지 않고 헤드랜드를 도는 데 주로 쓴다. 이웃한 선 사이의 간격(swathe width)은 `GPN`이 아니라 자식 `LSG`의 `C`에 적는다. `GPN`에 적는 속성은 다음과 같다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B | ~Designator | 이름, 최대 32자 |
| C (필수) | ~Type | 기준선의 종류, 1~5 |
| D | ~Options | Pivot이 도는 방향, 1~3 |
| E | ~Propagation<wbr>Direction | 퍼뜨리는 쪽, 1~4 |
| F | ~Extension | 끝을 지나 이어 가는 쪽, 1~4 |
| G | ~Heading | 방위각(도), 0.0~360.0 |
| H | ~Radius | Pivot의 반지름(mm), 0~2³²−2 |
| I | ~GNSSMethod | 위치를 얻은 방법, 0~17 |
| J | ~Horizontal<wbr>Accuracy | 수평 오차(m), 0.0~65.0 |
| K | ~Vertical<wbr>Accuracy | 수직 오차(m), 0.0~65.0 |
| L | BaseStation<wbr>IdRef | 기지국 [`BSN`](#bsn-basestation-d-4) 참조 |
| M | OriginalSRID | 만들 때의 좌표계, 최대 32자 |
| N | NumberOf<wbr>SwathsLeft | 왼쪽으로 퍼뜨릴 수, 0~2³²−2 |
| O | NumberOf<wbr>SwathsRight | 오른쪽으로 퍼뜨릴 수, 0~2³²−2 |

`D`, `E`, `F`의 값은 다음과 같다.

| 값 | D, 도는 방향 | E, 퍼뜨리는 쪽 | F, 이어 가는 쪽 |
|---:|---|---|---|
| 1 | 시계 방향 | 양쪽 | 양 끝 |
| 2 | 시계 반대 방향 | 왼쪽만 | A 쪽만 |
| 3 | 온전한 원 | 오른쪽만 | B 쪽만 |
| 4 | - | 퍼뜨리지 않음 | 잇지 않음 |

왼쪽과 오른쪽은 첫 점에 서서 다음 점을 바라보았을 때의 방향이다. `F`는 기계가 기준선의 끝을 지나도 안내를 계속할지를 정하고, 그 너머의 선은 안내 시스템이 늘여 만든다. `E`와 `F`를 적지 않으면 둘 다 1로 본다.

`N`과 `O`를 적지 않으면 퍼뜨리는 수에 제한이 없고 `E`를 따른다. 퍼뜨릴 범위는 자식 [`PLN`](#pln-polygon-d-39)으로도 좁힐 수 있다. 이 경계(BoundaryPolygon)는 필지와 묶음의 경계 안에 들어 있어야 하고, 안쪽 경계를 그려 빼놓을 곳을 나타낼 수도 있다. 이렇게 여러 곳에 적은 내용이 서로 어긋나면 안 된다.

`G`의 방위각은 진북에서 시계 방향으로 잰 각도다. `J`와 `K`는 오차의 추정치(RMS)다. 패턴 전체에 한 번 적어도 되고 점마다 따로 적어도 되는데(`PNT`의 `H`와 `I`), 둘 다 있으면 점에 적은 값이 앞선다.

`I`의 0~8은 [`PTN`](#ptn-position-d-40)의 `D`와 같은 번호이고, 여기에만 쓰는 값이 둘 더 있다. 16은 사무실 컴퓨터에서 만든 자료이고 17은 그 밖의 방법이다. 9~15는 쓰지 않는다.

`L`로 기지국을 가리킬 수 있지만 꼭 필요하지는 않다. 표준은 이 참조가 없어도 안내 화면이 패턴을 쓸 수 있다고 본다. `M`에는 패턴을 만들 때 쓴 좌표계나 투영법을 `EPSG:4326`처럼 기관 이름과 번호로 적는다. 나중에 화면에 다시 그릴 때 참고하는 값일 뿐이다. 이 값이 무엇이든 파일 안의 좌표는 언제나 WGS84의 위도, 경도, 고도다.

```xml
<GPN A="GPN1" B="본밭" C="1" E="3">
  <LSG A="5" C="24000">
    <PNT A="6" C="37.5000" D="127.0000"/>
    <PNT A="7" C="37.5020" D="127.0000"/>
  </LSG>
</GPN>
```

남쪽의 A에서 북쪽의 B로 그은 직선이고, 오른쪽인 동쪽으로만 24 m 간격의 선을 퍼뜨린다.

### GST: GuidanceShift (D.31)

위성 측위는 시간이 지나면 조금씩 흘러서, 아침에 맞춰 둔 선이 오후에는 실제 이랑과 어긋날 수 있다. 이때 안내 패턴을 옮긴 기록이 `GST`다. 옮긴 것은 퍼뜨린 선 모두에 적용해야 한다. [`GAN`](#gan-guidanceallocation-d-28) 안에 놓이고, 버전 4에서 생겼다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (둘 중 하나) | GuidanceGroup<wbr>IdRef | 묶음 [`GGP`](#ggp-guidancegroup-d-29) 참조 |
| B (둘 중 하나) | GuidancePattern<wbr>IdRef | 패턴 [`GPN`](#gpn-guidancepattern-d-30) 참조 |
| C | GuidanceEast<wbr>Shift | 동쪽으로 옮긴 거리(mm) |
| D | GuidanceNorth<wbr>Shift | 북쪽으로 옮긴 거리(mm) |
| E | Propagation<wbr>Offset | 옆으로 밀어낸 거리(mm) |

`A`와 `B`는 둘 가운데 하나가 반드시 있어야 한다. `C`, `D`, `E`의 범위는 모두 −2³¹~2³¹−1이다. 자식으로는 [`ASP`](#asp-allocationstamp-d-2)를 하나 둔다.

옮기는 방법은 둘이고, 결과가 다르다. 그림에서 점선은 옮기기 전, 실선은 옮긴 뒤의 선이다.

![곡선과 피벗을 동쪽과 북쪽으로 옮긴 모습과 수직으로 밀어낸 모습을 견준 네 칸](/images/study-isobus/appendix-part10-guidance-shift-light.png)
![곡선과 피벗을 동쪽과 북쪽으로 옮긴 모습과 수직으로 밀어낸 모습을 견준 네 칸](/images/study-isobus/appendix-part10-guidance-shift-dark.png)

`C`와 `D`는 패턴을 통째로 옮긴다. A점에서 지면에 맞닿은 평면을 그리고, 그 위에서 동쪽과 북쪽으로 잰 거리다. 기준선도 퍼뜨린 선도 모양을 지닌 채 함께 옮겨 간다. 흘러간 위치를 바로잡을 때 주로 쓴다.

`E`는 선을 진행 방향에 수직으로 밀어낸다. 양수면 오른쪽, 음수면 왼쪽이다. 직선에서는 통째로 옮긴 것과 결과가 비슷하다. 곡선과 피벗, 나선에서는 선을 옮기는 것이 아니라, 그만큼 떨어진 자리에 새로 만든다. 그래서 피벗이라면 중심은 그대로 있고 반지름이 바뀐다.

```xml
<GAN A="GGP1">
  <ASP A="2026-04-13T08:00:00+09:00" D="4"/>
  <GST B="GPN1" C="120" D="-50">
    <ASP A="2026-04-13T13:10:00+09:00" D="4"/>
  </GST>
</GAN>
```

묶음 `GGP1`을 아침 8시부터 쓰다가, 오후 1시 10분에 그 안의 패턴 `GPN1`을 동쪽으로 120 mm, 남쪽으로 50 mm 옮겼다는 기록이다.

### ISO11783_TaskData (D.32)

파일의 맨 바깥 요소인 루트다. 이 파일이 어느 버전의 규칙을 따르는지, 누가 만들었는지를 적는다. 다른 요소와 달리 속성 이름을 글자 하나로 줄이지 않는다.

| 속성 | 뜻과 값 |
|---|---|
| VersionMajor (필수) | 따르는 ISO 11783-10의 버전, 0~4 |
| VersionMinor (필수) | 같은 버전 안에서 스키마를 고친 차수, 0~99 |
| ManagementSoftware<wbr>Manufacturer | FMIS를 만든 회사, 최대 32자 |
| Management<wbr>SoftwareVersion | FMIS의 버전, 최대 32자 |
| TaskController<wbr>Manufacturer | TC를 만든 회사, 최대 32자 |
| TaskController<wbr>Version | TC의 버전, 최대 32자 |
| DataTransferOrigin (필수) | 마지막으로 만든 쪽, 1~2 |
| lang | 만든 시스템의 언어, 최대 32자(버전 4) |

`VersionMajor`의 번호는 표준이 나온 차례를 따른다. 표준은 초안(DIS)과 최종 초안(FDIS)을 거쳐 확정판이 되는데, 번호가 그 단계마다 붙어 있다.

| 값 | 가리키는 판 |
|---:|---|
| 0 | 1판의 초안(DIS) |
| 1 | 1판의 첫 최종 초안(FDIS.1) |
| 2 | 1판의 둘째 최종 초안(FDIS.2)과 확정판 |
| 3 | 2판의 초안(DIS) |
| 4 | 2판의 최종 초안(FDIS) |

`DataTransferOrigin`에는 파일 세트를 가장 최근에 만든 쪽을 적는다. 1은 FMIS, 2는 MICS다. FMIS가 보낸 파일을 MICS가 고쳐 돌려보낼 때는 2로 바꿔야 한다. `TaskController`로 시작하는 두 속성은 MICS가 만든 파일에서는 필수이고, FMIS가 만든 파일에서는 쓰지 않는다. `ManagementSoftware`로 시작하는 두 속성에도 같은 각주가 붙어 있는데, 이 부분은 맨 끝의 "표준 안에서 엇갈리는 곳"에 정리했다.

`lang`은 표준의 이름이 DataTransferLanguage이고, 값은 `ko-KR` 같은 언어 코드다(xs:language).

루트 바로 아래에 둘 수 있는 자식은 열아홉 가지다. `TCC`는 MICS가 만든 파일에 꼭 하나 있어야 하고, 나머지는 없어도 되고 여러 개 두어도 된다.

- 파일을 이루는 요소: `AFE`, `XFR`, `TCC`
- 고객, 땅, 사람: `CTR`, `FRM`, `PFD`, `CTP`, `WKR`
- 제품과 작업의 종류: `PGP`, `PDT`, `CPC`, `OTQ`
- 장치, 표시, 코멘트: `DVC`, `VPN`, `CLD`, `CCG`, `CCT`
- 기지국과 태스크: `BSN`, `TSK`

```xml
<ISO11783_TaskData VersionMajor="4" VersionMinor="0"
    ManagementSoftwareManufacturer="StudyFMIS" ManagementSoftwareVersion="1.0"
    TaskControllerManufacturer="StudyTC" TaskControllerVersion="1.0"
    DataTransferOrigin="2" lang="ko-KR">
  <!-- 여기에 자식 요소가 놓인다 -->
</ISO11783_TaskData>
```

### LSG: LineString (D.33)

점을 이어 그린 선이다. 적힌 차례대로 점과 점을 곧은 선으로 잇는다. 필지의 경계도, 배수로와 울타리도, 자동 조향의 기준선도 모두 `LSG`로 그린다. [`PLN`](#pln-polygon-d-39), [`PFD`](#pfd-partfield-d-37), [`GPN`](#gpn-guidancepattern-d-30) 안에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Type | 선의 종류, 1~9 |
| B | ~Designator | 이름이나 코멘트, 최대 32자 |
| C | ~Width | 실제 폭(mm), 0~2³²−2 |
| D | ~Length | 실제 길이(mm), 0~2³²−2 |
| E | ~Colour | 색, 0~254 |
| F | ~Id | ID(버전 4) |

자식으로 [`PNT`](#pnt-point-d-38)를 적어도 하나 두어야 한다. `C`와 `D`는 화면이 아니라 땅에서 잰 크기다. `F`는 이 선이 다각형이나 안내 패턴의 일부가 아닐 때, 곧 `PFD` 바로 아래에 있을 때만 쓴다.

`A`의 종류는 다음과 같다. 9는 버전 4에서 더해졌다.

| 값 | 선의 종류 |
|---:|---|
| 1 | 다각형의 바깥 경계(PolygonExterior) |
| 2 | 다각형의 안쪽 경계(PolygonInterior) |
| 3 | 작업차가 되풀이해 다니는 바퀴 길(TramLine) |
| 4 | 시료를 뜨며 다니는 길(SamplingRoute) |
| 5 | 안내 패턴의 기준선(GuidancePattern) |
| 6 | 배수로(Drainage) |
| 7 | 울타리(Fence) |
| 8 | 코멘트를 붙인 선(Flag) |
| 9 | 장애물(Obstacle) |

경계인 1과 2는 닫혀 있어야 한다. 첫 점을 맨 끝에 한 번 더 적어서 닫으며, 지리 정보를 적는 표준인 GML과 같은 방법이다. 버전 2와 3에서는 첫 점을 되풀이해 적지 않아도 되었고, 그 대신 읽는 쪽이 마지막 점과 첫 점 사이에도 선을 그어야 했다. 옛 파일을 읽을 때는 끝이 열려 있어도 닫힌 선으로 다룬다.

5인 선의 `C`는 선의 굵기가 아니라 이웃한 선 사이의 간격(swathe width)이다. 8을 쓰면 `B`에 적은 글이 선의 모든 자리에 붙는다. FMIS가 적어 보낸 글을 TC가 그 자리에서 운전자에게 알림으로 보여 줄 수 있다. 9는 기계가 다가갈 때 경고를 띄우는 데 쓴다.

### OTQ: OperationTechnique (D.34)

줄뿌림, 흩뿌림, 기체 비료처럼 작업의 방법 하나에 붙인 이름이다. 루트 아래에 놓이며 [`OTP`](#otp-opertechpractice-d-36)와 [`OTR`](#otr-operationtechniquereference-d-35)이 가리킨다. 속성은 `A`(ID)와 `B`(Designator, 방법의 이름, 최대 32자) 둘이고 모두 필수다. 쓰임은 [`CPC`](#cpc-culturalpractice-d-15) 절의 예에 있다.

### OTR: OperationTechniqueReference (D.35)

[`CPC`](#cpc-culturalpractice-d-15) 안에서 그 일에 쓸 수 있는 방법 하나를 가리킨다. 속성은 `A`(OperationTechniqueIdRef, [`OTQ`](#otq-operationtechnique-d-34) 참조) 하나이고 필수다.

### OTP: OperTechPractice (D.36)

이 태스크가 무슨 일을 어떤 방법으로 하는지 적는다. [`TSK`](#tsk-task-d-46) 안에 하나까지 둘 수 있다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | Cultural<wbr>PracticeIdRef | 목적 [`CPC`](#cpc-culturalpractice-d-15) 참조 |
| B | Operation<wbr>TechniqueIdRef | 방법 [`OTQ`](#otq-operationtechnique-d-34) 참조 |

### PFD: Partfield (D.37)

태스크를 붙이는 땅의 단위인 필지다. 땅에 붙박인 구획이 아니라 한 덩어리로 다루기로 정한 땅이어서, 밭 전체일 수도 있고 밭의 일부일 수도 있다. 그렇게 정한 때에 생기고, 새 작물을 심거나 이웃 필지와 합치면 끝난다. 작물은 하나만 있거나 아예 없다. 주된 작물 아래에 다른 작물을 함께 심었다면 주된 작물만 적는다. 루트 아래에 놓이며 [`TSK`](#tsk-task-d-46)가 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B | ~Code | FMIS의 필지 번호, 최대 32자 |
| C (필수) | ~Designator | 필지 이름, 최대 32자 |
| D (필수) | ~Area | 넓이(m²), 0~2³²−2 |
| E | CustomerIdRef | 고객 [`CTR`](#ctr-customer-d-16) 참조 |
| F | FarmIdRef | 농장 [`FRM`](#frm-farm-d-26) 참조 |
| G | CropTypeIdRef | 작물 [`CTP`](#ctp-croptype-d-13) 참조 |
| H | CropVariety<wbr>IdRef | 품종 [`CVT`](#cvt-cropvariety-d-14) 참조 |
| I | FieldIdRef | 부모 필지 `PFD` 참조 |

자식으로 경계인 [`PLN`](#pln-polygon-d-39), 선인 [`LSG`](#lsg-linestring-d-33), 점인 [`PNT`](#pnt-point-d-38), 안내 패턴의 묶음인 [`GGP`](#ggp-guidancegroup-d-29)를 저마다 여러 개 둘 수 있다. 처방 구역에 쓰는 도형은 여기에 두지 않고 [`TZN`](#tzn-treatmentzone-d-50) 안에 둔다.

#### 경계 그리기

땅이 여러 조각이면 조각마다 `PLN` 하나로 경계를 그린다. 다음 그림은 흔한 세 경우다.

![길로 갈라진 두 조각, 연못을 뺀 한 조각, 띠로 나뉜 세 조각의 경계를 PLN으로 그린 세 칸](/images/study-isobus/appendix-part10-partfield-polygons-light.png)
![길로 갈라진 두 조각, 연못을 뺀 한 조각, 띠로 나뉜 세 조각의 경계를 PLN으로 그린 세 칸](/images/study-isobus/appendix-part10-partfield-polygons-dark.png)

떨어진 땅은 `PLN`의 수로, 가운데를 빼놓은 땅은 `PLN` 안에 그린 안쪽 경계로 나타낸다. 한 필지에 드는 조각들은 좁은 띠를 사이에 둔 정도로 서로 가까이 있어야 한다. 버전 3까지는 필지에 경계를 하나만 둘 수 있었다.

#### 필지 안의 필지

한 밭의 두 곳에 다른 품종을 심었다면, 밭 전체를 부모 필지로 두고 작물을 적은 다음 두 곳을 자식 필지로 만들어 품종을 하나씩 적을 수 있다. 자식은 `I`로 부모를 가리킨다. 깊이는 두 단계까지만 된다. 부모는 하나뿐이어야 하고, 그 부모가 다시 다른 필지의 자식이 될 수는 없다.

### PNT: Point (D.38)

점 하나다. [`LSG`](#lsg-linestring-d-33) 안에서는 선을 이루는 점이 되고, [`PFD`](#pfd-partfield-d-37) 안에서는 출입구나 장애물처럼 자리 하나를 알리는 점이 된다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Type | 점의 종류, 1~11 |
| B | ~Designator | 이름, 설명, 코멘트, 최대 32자 |
| C (필수) | ~North | 위도, −90~90 |
| D (필수) | ~East | 경도, −180~180 |
| E | ~Up | 고도(mm), −2³¹+1~2³¹−1 |
| F | ~Colour | 색, 0~254 |
| G | ~Id | ID |
| H | ~Horizontal<wbr>Accuracy | 수평 오차(m), 0.0~65.0 |
| I | ~Vertical<wbr>Accuracy | 수직 오차(m), 0.0~65.0 |
| J | Filename | 바이너리 파일 이름, 8자 |
| K | Filelength | 그 파일의 길이(바이트) |

`G`부터 `K`까지는 버전 4에서 더해졌다. `G`는 이 점이 `LSG`의 일부가 아닐 때만 쓴다. `H`와 `I`는 오차의 추정치(RMS)이고, `K`의 범위는 0~2³²−2다.

`A`의 종류는 다음과 같다. 3부터는 버전 4에서 더해졌다.

| 값 | 점의 종류 |
|---:|---|
| 1 | 코멘트를 붙인 점(Flag) |
| 2 | 그 밖의 점(other) |
| 3 | 필지로 들어가는 곳(Field Access) |
| 4 | 필지에서 제품을 두는 곳(Storage) |
| 5 | 장애물(Obstacle) |
| 6 | 안내 패턴의 시작점 A(Guidance Reference A) |
| 7 | 안내 패턴의 끝점 B(Guidance Reference B) |
| 8 | 피벗의 중심(Guidance Reference Center) |
| 9 | 안내 패턴의 그 밖의 점(Guidance Point) |
| 10 | 필지를 대표하는 자리(Partfield Reference Point) |
| 11 | 작업의 본거지(Homebase) |

경계를 그리는 보통 점에는 2를 쓴다. 1을 쓰면 `LSG`의 8번과 마찬가지로 `B`에 적은 글이 그 자리에 붙어, TC가 운전자에게 알림으로 보여 줄 수 있다. 5도 다가갈 때 경고하는 데 쓰고, 10은 행정 업무에서 필지를 알아보는 데 쓴다.

#### 점을 바이너리 파일로 빼기

버전 4부터는 점이 많을 때 바이너리 파일로 뺄 수 있다. 이때 `LSG` 안에는 `PNT`를 하나만 두고, `J`에 `PNT` 뒤로 숫자 다섯 자리를 붙인 파일 이름을 적는다. 값을 비워 둔 속성은 점마다 파일에 적히고, 값을 적은 속성은 모든 점에 똑같이 적용된다. 이렇게 비워서 파일로 뺄 수 있는 것은 `A`, `C`~`F`, `H`, `I`다(8.6.4).

```xml
<LSG A="1">
  <PNT A="2" C="" D="" J="PNT00001" K="80"/>
</LSG>
```

이 예에서는 위도와 경도만 비워 두었다. 파일에는 점마다 8바이트 정수가 두 개씩 이어지므로, 80바이트면 점이 다섯 개다. 읽는 방법은 [57장](/study/isobus/57-practice-binary-files)에 있다.

### PLN: Polygon (D.39)

넓이가 있는 모양이다. 둘레를 [`LSG`](#lsg-linestring-d-33)로 그려서 필지의 경계나 처방 구역을 나타낸다. [`PFD`](#pfd-partfield-d-37), [`TZN`](#tzn-treatmentzone-d-50), [`GGP`](#ggp-guidancegroup-d-29), [`GPN`](#gpn-guidancepattern-d-30) 안에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Type | 다각형의 종류, 1~12 |
| B | ~Designator | 이름, 최대 32자 |
| C | ~Area | 넓이(m²), 0~2³²−2 |
| D | ~Colour | 색, 0~254 |
| E | ~Id | ID(버전 4) |

자식으로 `LSG`를 적어도 하나 두어야 한다. 바깥 경계는 하나까지만 되고, 안쪽 경계는 여러 개여도 된다. 안쪽 경계는 바깥 경계나 다른 안쪽 경계와 맞닿을 수는 있어도 가로지르면 안 된다. 그래서 버전 4부터 `PLN` 하나는 이어진 땅 한 조각만 나타낸다. 버전 3까지는 바깥 경계를 여러 개 넣어 떨어진 땅을 한꺼번에 그릴 수 있었다.

`A`의 종류는 다음과 같다. 9부터는 버전 4에서 더해졌다.

| 값 | 다각형의 종류 |
|---:|---|
| 1 | 필지 경계(Partfield Boundary) |
| 2 | 처방 구역(TreatmentZone) |
| 3 | 물(WaterSurface) |
| 4 | 건물(Building) |
| 5 | 길(Road) |
| 6 | 장애물(Obstacle) |
| 7 | 코멘트를 붙인 곳(Flag) |
| 8 | 그 밖(Other) |
| 9 | 작물을 기르는 본밭(Mainfield) |
| 10 | 기계가 도는 헤드랜드(Headland) |
| 11 | 환경 규제로 달리 다루는 곳(BufferZone) |
| 12 | 바람을 막는 가장자리(Windbreak) |

본밭은 필지에서 장애물과 물, 헤드랜드를 뺀 나머지다. 헤드랜드에는 보통 본밭과 다른 방향으로 작물을 심는다. 7을 쓰면 `B`에 적은 글이 다각형 안의 모든 자리에 붙는다.

### PTN: Position (D.40)

기계가 잰 위치 하나다. [`ASP`](#asp-allocationstamp-d-2) 안에서는 할당한 자리가 되고, [`TIM`](#tim-time-d-48) 안에서는 그 시간의 위치이면서 함께 적은 값을 잰 자리가 된다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~North | 위도, −90~90 |
| B (필수) | ~East | 경도, −180~180 |
| C | ~Up | 고도(mm), −2³¹~2³¹−1 |
| D (필수) | ~Status | 측위 상태, 0~15 |
| E | PDOP | 위치 정밀도 저하율, 0.0~99.9 |
| F | HDOP | 수평 정밀도 저하율, 0.0~99.9 |
| G | NumberOf<wbr>Satellites | 쓴 위성의 수, 0~254 |
| H | GpsUtcTime | UTC 시각(ms), 0~2³²−2 |
| I | GpsUtcDate | UTC 날짜(일), 0~2¹⁶−2 |

`E`와 `F`는 위성이 하늘에 얼마나 고르게 퍼져 있는지에서 나오는 값이고, 작을수록 위치가 정확하다. `H`는 자정부터 센 밀리초이고, `I`는 1980년 1월 1일부터 센 날수다.

`D`는 위치를 어떤 방법으로 얻었는지를 나타내며, NMEA 2000의 번호를 그대로 쓴다.

| 값 | 측위 상태 |
|---:|---|
| 0 | 위치를 얻지 못함(no GPS fix) |
| 1 | GNSS |
| 2 | DGNSS |
| 3 | 정밀 GNSS(Precise GNSS) |
| 4 | RTK 고정해(fixed integer) |
| 5 | RTK 부동해(float) |
| 6 | 추측 항법(estimated, DR) |
| 7 | 손으로 입력 |
| 8 | 시뮬레이션 |
| 9~13 | 예약 |
| 14 | 오류 |
| 15 | 값 없음 |

3은 일부러 정확도를 떨어뜨리지 않은 신호를 쓰고, 더 정밀한 부호(P-code)와 두 가지 주파수로 대기에서 생기는 지연까지 바로잡은 위치다.

### PDV: ProcessDataVariable (D.41)

[`TZN`](#tzn-treatmentzone-d-50) 안에서 이 DDI는 이 값으로 하라고 정한다. 태스크를 처리하는 TC가 이 값을 작업기에 목표값으로 보낸다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ProcessDataDDI | 값의 DDI |
| B (필수) | Process<wbr>DataValue | 값, −2³¹~2³¹−1 |
| C | ProductIdRef | 제품 [`PDT`](#pdt-product-d-42) 참조 |
| D | Device<wbr>ElementIdRef | 장치 요소 [`DET`](#det-deviceelement-d-21) 참조 |
| E | Value<wbr>Presentation<wbr>IdRef | 표시 방법 [`VPN`](#vpn-valuepresentation-d-51) 참조 |
| F | ActualCultural<wbr>PracticeValue | 이 값을 쓸 작업의 종류(버전 4) |
| G | ElementType<wbr>InstanceValue | 이 값을 쓸 요소의 순번(버전 4) |

`F`와 `G`의 범위는 `B`와 같다. `B`는 정수이고 단위는 DDI가 정한다. DDI 6에 15000을 적으면 15000 mg/m², 곧 150 kg/ha다. type 2 격자([`GRD`](#grd-grid-d-27))의 본보기로 쓰는 `TZN`이라면 실제 값은 바이너리 파일에 있으므로, `B`에는 0을 적어 자리만 채운다.

#### 어느 장치 요소에 보낼지 찾기

FMIS는 보통 어느 작업기를 쓸지 모르는 채로 값을 정한다. 그래서 `D`를 비워 보내는 일이 많다. 이때 TC는 그 DDI를 목표값으로 받을 수 있는 장치가 연결되어 있는지 찾아 값을 할당할 수 있어야 한다.

문제는 후보가 여럿일 때다. 비료 두 가지와 종자를 한 번에 넣는 파종기라면, 세 탱크가 모두 DDI 6을 받는다. DDI만으로는 어느 값이 어느 탱크의 것인지 가릴 수 없으므로 다음 속성이 실마리가 된다.

- `C`: 제품으로 가린다. 그 제품이 파일 세트에 있어야 한다.
- `F`: 작업으로 가린다. 시비는 1, 파종은 2이고, 장치 요소의 DDI 179(Actual Cultural Practice)와 맞춘다.
- `G`: 같은 작업을 하는 요소가 여럿이면 몇 번째인지로 가린다. 장치 요소의 DDI 178(Element Type Instance)과 맞춘다.

태스크를 실행하면서 기계가 정해지면, 어느 요소에 할당했는지 `D`에 적어 남겨도 된다.

앞의 파종기에 줄 처방은 다음과 같다. 셋 다 DDI 6이지만 `F`와 `G`로 갈린다. 다각형을 그리지 않은 구역이라 값 셋을 함께 담을 수 있다.

```xml
<TZN A="1" B="질소, 인산, 종자">
  <PDV A="0006" B="5000" C="PDT1" F="1" G="0"/>
  <PDV A="0006" B="4500" C="PDT2" F="1" G="1"/>
  <PDV A="0006" B="800" C="PDT3" F="2"/>
</TZN>
```

버전 3까지는 `F`와 `G`가 없었다. 제품으로 나누거나 `D`로 장치 요소를 직접 가리키는 수밖에 없었고, `D`를 쓰려면 실제 기계의 `DVC`가 파일 세트에 들어 있어야 했다. 어느 기계로 할지를 계획할 때부터 정해야 했던 셈이다.

#### PDV 안의 PDV

장치 요소 하나에 제품을 여러 가지 할당할 때는 `PDV` 안에 `PDV`를 둔다. 바깥 `PDV`는 장치 요소에 보낼 DDI와 값을 정하고, 안쪽 `PDV`들은 어떤 제품인지를 하나씩 적는다. 안쪽 `PDV`에는 다시 `PDV`를 넣거나 `D`를 적으면 안 된다.

### PDT: Product (D.42)

태스크에서 쓰는 비료, 약제, 종자도, 태스크가 만들어 내는 농산물도 모두 `PDT`로 적는다. 제품 하나일 수도 있고 여러 제품을 섞은 혼합물일 수도 있다. 루트 아래에 놓이며 [`PAN`](#pan-productallocation-d-43), [`PDV`](#pdv-processdatavariable-d-41), [`PRN`](#prn-productrelation-d-45), [`CVT`](#cvt-cropvariety-d-14)가 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 제품 이름, 최대 32자 |
| C | Product<wbr>GroupIdRef | 묶음 [`PGP`](#pgp-productgroup-d-44) 참조 |
| D | Value<wbr>Presentation<wbr>IdRef | 표시 방법 [`VPN`](#vpn-valuepresentation-d-51) 참조 |
| E | QuantityDDI | 양을 나타내는 DDI |
| F | ~Type | 단일(1), 혼합물(2), 임시 혼합물(3) |
| G | MixtureRecipe<wbr>Quantity | 배합표 전체의 양, 0~2³¹−1 |
| H | DensityMass<wbr>PerVolume | 1 l의 무게(mg), 0~2³¹−1 |
| I | DensityMass<wbr>PerCount | 1000개의 무게(mg), 0~2³¹−1 |
| J | DensityVolume<wbr>PerCount | 1000개의 부피(ml), 0~2³¹−1 |

`F`부터 `J`까지는 버전 4에서 더해졌다. `E`에는 양을 재는 세 DDI 가운데 하나를 적어야 한다.

| DDI | 16진수 | 양 | 단위 |
|---:|---:|---|---|
| 72 | `0048` | 부피(Actual Volume Content) | ml |
| 75 | `004B` | 무게(Actual Mass Content) | g |
| 78 | `004E` | 개수(Actual Count Content) | 개 |

이 단위는 살포량을 부피, 무게, 개수 가운데 어느 DDI로 지시할지 고르는 데도 쓴다. `H`, `I`, `J`는 저마다 DDI 121, 122, 123에 해당하는 밀도다. 무게로 정한 목표를 부피로 재는 장치에 줄 때처럼 단위를 바꿔야 하는 자리에 쓴다.

작물의 종자나 수확물이면 `C`로 종류가 CropType인 `PGP`를 가리킨다. 묶음 쪽에는 제품의 목록이 없으므로, 어떤 제품이 드는지는 모든 `PDT`의 `C`를 훑어서 알아내야 한다.

#### 혼합물

여러 제품을 섞었으면 `F`에 2나 3을 적고, 자식 [`PRN`](#prn-productrelation-d-45)으로 재료를 하나씩 적는다. `F`가 없으면 단일 제품으로 본다. 단일 제품에는 `PRN`을 두면 안 되고, 혼합물을 다른 혼합물의 재료로 써도 안 된다.

2와 3은 다시 쓸 생각이 있느냐로 갈린다. 목록에 남겨 두고 다음에도 고를 배합은 2(Mixture)다. 현장에서 한 번 섞고 말 배합은 3(TemporaryMixture)이며, 기록에는 남아도 FMIS나 MICS의 제품 목록에서 고를 수 있으면 안 된다.

`G`에는 태스크에 쓴 양이 아니라 배합표 하나로 나오는 양을 적는다. 재료의 숫자를 더한 값이 아니라 다 섞은 뒤의 양이다. 재료를 천분율로 적은 배합표라면 1000이 된다. 이 값의 단위를 알 수 있도록 혼합물에는 `E`도 있어야 하고, 재료가 되는 단일 제품에도 `E`가 있어야 한다.

```xml
<PDT A="PDT1" B="물" E="0048"/>
<PDT A="PDT2" B="액체 약제" E="0048"/>
<PDT A="PDT3" B="고체 비료" E="004B"/>
<PDT A="PDT4" B="탱크 혼합액" E="0048" F="2" G="200000">
  <PRN A="PDT1" B="195000"/>
  <PRN A="PDT2" B="5000"/>
  <PRN A="PDT3" B="1000"/>
</PDT>
```

물 195 l와 약제 5 l에 고체 비료 1 kg을 녹여 혼합액 200 l를 만드는 배합표다. 비료는 물에 다 녹아 부피를 늘리지 않으므로 `G`에 더하지 않았다. 녹지 않는 고체가 부피를 2 l 늘린다면 `G`는 202000이 된다. 재료가 전체에 얼마나 보태지는지는 파일만으로 알 수 없으니, 맞는 값은 운전자나 FMIS가 셈해서 넣는다.

재료마다 얼마를 썼는지는 FMIS가 계산해야 한다. 쓴 양이 배합표의 몇 배인지를 구해 재료의 양에 곱하면 된다. 태스크에서 혼합액 1500 l를 뿌렸다면 1500 ÷ 200으로 7.5배다. 물은 195 × 7.5로 1462.5 l, 약제는 37.5 l, 비료는 7.5 kg을 쓴 것이다.

### PAN: ProductAllocation (D.43)

태스크에 어떤 제품을 할당했는지, 얼마를 채우고 비웠는지를 적는다. 탱크나 종자통 같은 장치 요소에 이어 두면 어느 통에 무엇이 들었는지 따라갈 수 있다. [`TSK`](#tsk-task-d-46) 안에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ProductIdRef | 제품 [`PDT`](#pdt-product-d-42) 참조 |
| B | QuantityDDI | 양을 나타내는 DDI |
| C | QuantityValue | 양, 0~2³¹−1 |
| D | TransferMode | 채움(1), 비움(2), 남은 양(3) |
| E | Device<wbr>ElementIdRef | 통에 해당하는 [`DET`](#det-deviceelement-d-21) 참조 |
| F | Value<wbr>Presentation<wbr>IdRef | 표시 방법 [`VPN`](#vpn-valuepresentation-d-51) 참조 |

양은 `B`와 `C`를 함께 써서 적고, `B`에는 `PDT`의 `E`처럼 72, 75, 78 가운데 하나를 적어야 한다. 자식으로는 [`ASP`](#asp-allocationstamp-d-2)를 하나 둘 수 있다.

`C`의 뜻은 `D`에 따라 다르다. 채움(filling)과 비움(emptying)이면 통에 넣거나 뺀 양이고, 남은 양(remainder)이면 그때 통에 들어 있던 양이다. 3은 버전 4에서 더해졌다. 작업기가 보고하는 총계를 바탕으로 이 기록을 만든다면, 채우고 비우고 남은 양이 맞도록 TC가 계산해서 적어야 한다.

작업하다가 제품을 바꾸면 이 기록이 꼭 필요하다. [`TIM`](#tim-time-d-48)에 남는 장치의 총계는 제품을 가리지 않고 더한 값이라서, 제품마다 얼마를 썼는지는 FMIS가 `PAN`을 차례로 따라가며 계산해야 한다. 한 통에 두 제품을 차례로 넣은 하루를 예로 들면 다음과 같다. 양은 모두 리터다.

| 시각 | 기록 | 제품과 양 | 알 수 있는 것 |
|---|---|---|---|
| 09:00 | 남은 양(3) | 제초제 5 | 5에서 시작 |
| 09:10 | 채움(1) | 제초제 95 | 통에 100 |
| 11:30 | 남은 양(3) | 제초제 20 | 80을 씀 |
| 11:40 | 비움(2) | 제초제 20 | 통이 빔 |
| 11:50 | 채움(1) | 영양제 60 | 통에 60 |

마지막에 남은 양을 적지 않고 태스크가 끝났으므로, FMIS는 통이 빈 것으로 보고 영양제 60 l를 모두 썼다고 계산한다. 시작할 때도 마찬가지여서, 남은 양이 적혀 있지 않으면 빈 통에서 시작한 것으로 본다. 결과는 제초제 80 l와 영양제 60 l다. 장치의 총계에는 둘을 더한 140 l만 나온다.

### PGP: ProductGroup (D.44)

제품을 종류별로 묶는다. 제초제끼리 묶을 수도 있고, 한 작물의 여러 품종을 묶을 수도 있다. 루트 아래에 놓이며 [`PDT`](#pdt-product-d-42)와 [`CTP`](#ctp-croptype-d-13)가 가리킨다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~Designator | 묶음 이름, 최대 32자 |
| C | ~Type | 제품(1), 작물의 품종(2) |

약제처럼 쓰는 제품의 묶음과 작물의 묶음은 버전 4에서 더해진 `C`로 구별해야 한다. 적지 않으면 1(ProductGroup)로 본다. 2(CropType)인 묶음을 가리키는 `PDT`를 모두 모으면 그 작물의 품종이 되고, 이것이 `CTP`와 `CVT`의 `C`를 거쳐 필지의 작물과 이어진다.

어떤 제품이나 품종을 쓸지는 작업 중에 정하거나 바꿔도 된다. 그때마다 [`PAN`](#pan-productallocation-d-43)을 태스크에 더하므로, 무엇을 언제 썼는지가 모두 남는다.

### PRN: ProductRelation (D.45)

혼합물에 들어가는 재료 하나와 그 양이다. 혼합물인 [`PDT`](#pdt-product-d-42) 안에 재료마다 하나씩 둔다. 버전 4에서 생겼고, 속성은 둘 다 필수다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ProductIdRef | 재료 `PDT` 참조 |
| B (필수) | QuantityValue | 재료의 양, 0~2³¹−1 |

`B`의 단위는 재료가 되는 `PDT`의 `E`를 따른다. 재료는 혼합물이면 안 되고, `PRN`을 담은 `PDT` 자신이어도 안 된다. 혼합물 속에 다시 혼합물이 들거나 끝없이 자기를 가리키는 일을 막기 위해서다.

질소, 인산, 칼리, 황을 알갱이 하나에 넣어 파는 복합 비료는 단일 제품으로 본다. 단일 성분 비료를 농장에서 섞었다면 혼합물이고, 재료마다 `PRN`을 둔다.

### TSK: Task (D.46)

태스크 하나이자 파일 세트의 중심이다. 누구의 어느 땅에서, 누가, 무엇으로, 얼마나 했는지를 다른 요소를 가리키거나 품어서 적는다. 루트 아래에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B | ~Designator | 태스크 이름, 최대 32자 |
| C | CustomerIdRef | 고객 [`CTR`](#ctr-customer-d-16) 참조 |
| D | FarmIdRef | 농장 [`FRM`](#frm-farm-d-26) 참조 |
| E | PartfieldIdRef | 필지 [`PFD`](#pfd-partfield-d-37) 참조 |
| F | Responsible<wbr>WorkerIdRef | 책임자 [`WKR`](#wkr-worker-d-52) 참조 |
| G (필수) | ~Status | 태스크의 상태, 1~6 |
| H | Default<wbr>Treatment<wbr>ZoneCode | 기본 구역의 번호, 0~254 |
| I | PositionLost<wbr>Treatment<wbr>ZoneCode | 위치를 잃었을 때의 구역, 0~254 |
| J | OutOfField<wbr>Treatment<wbr>ZoneCode | 필지 밖의 구역, 0~254 |

`C`, `D`, `E`를 모두 적으면 관계가 겹친다. 필지에도 이미 고객과 농장이 적혀 있기 때문이다. 겹쳐 적는 것은 괜찮지만 서로 어긋나면 안 된다.

`F`는 이 태스크를 책임지는 한 사람이다. 태스크를 만든 사람이나, 자세한 것을 물어볼 수 있는 사람을 적는다. 실제로 일한 사람과 시간은 [`WAN`](#wan-workerallocation-d-53)으로 적어야 하고, 여러 명이어도 된다.

`G`는 태스크가 어디까지 왔는지를 나타낸다. 상태가 바뀌는 길은 [42장](/study/isobus/42-tc-task)에 있다.

| 값 | 상태 |
|---:|---|
| 1 | 계획됨(planned) |
| 2 | 진행 중(running) |
| 3 | 멈춤(paused) |
| 4 | 끝남(completed) |
| 5 | 틀(template, 버전 4) |
| 6 | 철회됨(canceled, 버전 4) |

5만은 진행 단계가 아니라 되풀이할 일의 본보기다. 이런 태스크를 시작하면 그대로 베낀 새 태스크를 만들어 그것을 시작해야 한다.

`H`, `I`, `J`에는 ID가 아니라 이 태스크 안에 있는 [`TZN`](#tzn-treatmentzone-d-50)의 번호를 적는다. 셋이 언제 쓰이는지는 `TZN` 절에 있다.

자식은 모두 선택이다. [`OTP`](#otp-opertechpractice-d-36)와 [`GRD`](#grd-grid-d-27)는 하나까지, 나머지는 여러 개 둘 수 있다.

- 처방과 기록: `TZN`, `GRD`, [`DLT`](#dlt-datalogtrigger-d-17), [`TIM`](#tim-time-d-48), [`TLG`](#tlg-timelog-d-49)
- 할당: `WAN`, [`DAN`](#dan-deviceallocation-d-20), [`PAN`](#pan-productallocation-d-43), [`CAN`](#can-commentallocation-d-10), [`GAN`](#gan-guidanceallocation-d-28), [`CAT`](#cat-controlassignment-d-12)
- 그 밖: `OTP`, [`CNN`](#cnn-connection-d-11)

MICS가 태스크를 시작했고 버스에 시각 정보가 있으면 `TIM`을 적어도 하나 더해야 한다.

### TCC: TaskControllerCapabilities (D.47)

파일 세트를 만든 TC가 무엇을 할 수 있는지 적은 능력표다. FMIS는 이것을 보고 다음 계획을 그 TC에 맞출 수 있다(추론). 루트 아래에 놓이고, MICS가 만든 파일에만 하나까지 둔다. 버전 4에서 생겼다. 속성은 모두 필수다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | TaskController<wbr>Control<wbr>FunctionNAME | TC의 NAME, 16진수 16자리 |
| B (필수) | TaskController<wbr>Designator | TC의 제품 이름, 최대 153자 |
| C (필수) | VersionNumber | 따르는 버전, 0~4 |
| D (필수) | Provided<wbr>Capabilities | 지원하는 기능, 0~63 |
| E (필수) | NumberOfBooms<wbr>SectionControl | 섹션을 제어할 붐 수, 0~254 |
| F (필수) | NumberOf<wbr>Sections<wbr>SectionControl | 제어할 섹션 수, 0~254 |
| G (필수) | NumberOfControl<wbr>Channels | 제어 채널 수, 0~254 |

`B`는 ISO 11783-12의 Product identification 메시지에 담는 제품 이름이다. `C`는 루트의 `VersionMajor`와 같은 번호를 쓴다. `E`, `F`, `G`는 지원할 수 있는 가장 큰 수이고, 그 기능이 없으면 0을 적는다.

`D`에는 지원하는 기능의 값을 모두 더해 적는다.

| 값 | 지원하는 기능 |
|---:|---|
| 1 | 작업 기록(documentation) |
| 2 | 위치에 따라 제어하지는 않는 TC-GEO |
| 4 | 위치에 따라 제어하는 TC-GEO |
| 8 | Peer Control의 짝 맺기(peer control assignment) |
| 16 | 작업기의 섹션 제어 |
| 32 | 다각형으로 그린 처방 맵 |

작업을 기록하고 위치에 따라 살포량을 바꾸며 섹션까지 제어하는 TC라면 1, 4, 16을 더해 21이다.

### TIM: Time (D.48)

태스크가 보낸 시간 한 구간이다. 언제 시작해 언제 끝났는지와 어떤 종류의 시간이었는지를 적고, 그때의 위치와 값도 함께 담을 수 있다. [`TSK`](#tsk-task-d-46) 안에 놓이며, [`TLG`](#tlg-timelog-d-49)가 가리키는 헤더 파일에서는 기록의 틀로도 쓰인다. 트랙터와 작업기의 기능인 TIM(Tractor Implement Management)과는 글자만 같다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | Start | 시작한 시각 |
| B | Stop | 끝난 시각 |
| C | Duration | 걸린 시간(초), 0~2³²−2 |
| D (필수) | Type | 시간의 종류, 1~2, 4~8 |

`A`, `B`, `C`를 적는 방법은 [`ASP`](#asp-allocationstamp-d-2)와 같다. 끝이 있으면 `B`나 `C` 가운데 하나를 적고, 끝을 비워 두어도 된다. 시간대를 붙이는 규칙은 D.1에 있다.

자식으로 [`PTN`](#ptn-position-d-40)을 두 개까지 둘 수 있고, 첫째는 시작한 자리, 둘째는 끝난 자리다. 그때의 값인 [`DLV`](#dlv-datalogvalue-d-18)는 여러 개 둘 수 있다. 다만 여기에는 총계나 한 번만 적는 값만 담아야 하고, 계속 쌓이는 값은 `TLG`로 기록한다(6.2).

`D`에 적는 시간의 종류는 다음과 같다.

| 값 | 시간의 종류 |
|---:|---|
| 1 | 계획(Planned) |
| 2 | 준비와 이동(Preliminary) |
| 4 | 실제 작업(Effective) |
| 5 | 작업하지 않은 시간(Ineffective) |
| 6 | 수리(Repair) |
| 7 | 뒷정리(Clearing) |
| 8 | 전원이 꺼진 시간(Powered Down, 버전 4) |

3(Preparation)은 버전 4에서 없어졌다. 2와 견주어 더 알려 주는 것이 없었기 때문이다. 종류마다의 정확한 뜻은 G.2에 있다.

FMIS가 적는 `TIM`은 모두 1이어야 한다. 태스크를 언제 시작해 얼마나 할지 일정을 잡는 데만 쓰며, 태스크마다 하나까지 둘 수 있다.

MICS는 2부터 8까지로 시간을 나눠 적는다. 이렇게 나누지 못하는 MICS라면 모두 4로 적어야 한다. 이때는 4인 시간을 모두 더한 것이 총 작업 시간이고, 더 잘게 나눠 볼 수는 없다. 8은 TC가 들어 있는 기계의 전원이 꺼진 때를 남긴다.

태스크를 멈췄다가 다시 시작하면 `TIM`을 새로 더한다. 이미 기록한 `TIM`을 고치면 안 된다(6.2).

```xml
<TIM A="2026-04-13T09:30:00+09:00" C="5400" D="4">
  <PTN A="37.5005" B="127.0005" D="4"/>
  <DLV A="0077" B="5400" C="DET1"/>
</TIM>
```

오전 9시 30분부터 5400초, 곧 한 시간 반 동안 작업했다는 기록이다. 그때까지의 총 작업 시간(DDI 119)도 함께 남겼다.

### TLG: TimeLog (D.49)

작업하는 동안 계속 쌓이는 값은 XML에 적기에 너무 많다. 그래서 값은 바이너리 파일에 쌓고, 태스크에는 그 파일의 이름만 `TLG`로 적는다. [`TSK`](#tsk-task-d-46) 안에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | Filename | 파일 이름, 8자 |
| B | Filelength | 로그 파일의 길이(바이트), 0~2³²−2 |
| C (필수) | ~Type | 기록하는 방식, 1 |

`A`에는 `TLG` 뒤에 숫자 다섯 자리를 붙인 이름을 확장자 없이 적는다. 이 이름의 파일이 둘 있다. 하나는 기록의 틀을 적은 XML 헤더 파일이고, 다른 하나는 기록이 든 바이너리 파일이다. 둘 다 다른 파일과 같은 디렉터리에 있어야 하고, 이름은 모든 태스크의 `TLG` 사이에서 겹치면 안 된다. `C`는 나중에 다른 방식을 더할 때를 위한 자리라서 지금은 1만 쓴다.

헤더 파일에는 [`TIM`](#tim-time-d-48) 하나를 둔다. 값을 적은 속성은 모든 기록에 똑같이 적용되고, 비워 둔 속성은 기록마다 바이너리 파일에 값이 적힌다. 여기서 `TIM`의 `D`는 4여야 한다.

```xml
<TIM A="" D="4">
  <PTN A="" B="" D=""/>
  <DLV A="0006" B="" C="DET2"/>
  <DLV A="0007" B="" C="DET2"/>
</TIM>
```

이 헤더라면 기록 하나는 시각, 위도, 경도, 측위 상태, 값의 수로 시작한다. 그 뒤로 값마다 순번과 값이 짝을 지어 이어진다. 순번은 헤더에 적은 [`DLV`](#dlv-datalogvalue-d-18)의 차례를 0부터 센 것이고, 첫째 `DLV`가 0번이다. 바이트 배치는 8.6.3에, 직접 읽어 보는 과정은 [57장](/study/isobus/57-practice-binary-files)에 있다. XML의 시각과 달리 바이너리의 시각은 버전 4에서도 로컬 시간 그대로다.

### TZN: TreatmentZone (D.50)

같은 DDI에 같은 값을 쓸 구역이다. 구역의 모양은 다각형으로 직접 그리거나 격자([`GRD`](#grd-grid-d-27))의 칸으로 정하고, 모양 없이 값만 담아 둘 수도 있다. [`TSK`](#tsk-task-d-46) 안에 놓인다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Code | 구역의 번호, 0~254 |
| B | ~Designator | 이름, 최대 32자 |
| C | ~Colour | 색, 0~254 |

`A`는 파일 세트 전체의 ID가 아니라, 태스크 하나 안에서만 겹치지 않으면 되는 번호다.

자식으로 다각형인 [`PLN`](#pln-polygon-d-39)(종류가 2인 것만)을 여러 개 두고, 구역에 쓸 값인 [`PDV`](#pdv-processdatavariable-d-41)를 둔다.

`PDV`를 몇 개 둘 수 있는지는 모양을 어떻게 정했느냐에 달렸다. 다각형을 그린 구역에는 `PDV`를 하나만 두어야 한다. 비료와 종자처럼 값이 둘이면 구역도 값마다 따로 그린다. 다각형이 없는 구역, 곧 격자가 가리키거나 `TSK`의 `H`, `I`, `J`가 가리키는 구역에는 여러 개 두어도 된다. 버전 3까지는 다각형을 하나만 둘 수 있었고, 대신 `PDV`는 여러 개여도 되었다.

```xml
<TZN A="1" B="기본 구역">
  <PDV A="0006" B="12000"/>
  <PDV A="0001" B="20000"/>
</TZN>
<TZN A="2" B="더 줄 곳" C="2">
  <PDV A="0006" B="15000"/>
  <PLN A="2">
    <LSG A="1">
      <PNT A="2" C="37.5000" D="127.0000"/>
      <PNT A="2" C="37.5010" D="127.0000"/>
      <PNT A="2" C="37.5010" D="127.0010"/>
      <PNT A="2" C="37.5000" D="127.0000"/>
    </LSG>
  </PLN>
</TZN>
```

1번은 모양이 없는 구역이라 값을 두 가지 담았다. 2번은 삼각형으로 그린 구역이라 값이 하나뿐이고, 첫 점을 맨 끝에 한 번 더 적어 경계를 닫았다.

`TSK`가 가리키는 구역은 특별한 때에 쓰인다.

| `TSK`의 속성 | 구역의 이름 | TC가 값을 보내는 때 |
|---|---|---|
| H | Default<wbr>TreatmentZone | 태스크를 시작하거나 재개할 때 |
| I | PositionLost<wbr>TreatmentZone | 위치를 알 수 없게 되었을 때 |
| J | OutOfField<wbr>TreatmentZone | 필지 경계를 벗어났을 때 |

`H`의 값은 태스크 전체에 적용된다. TC는 태스크를 시작하거나 재개할 때 이 구역의 값을 모두, 그 값을 받을 수 있는 모든 작업기에 보낸다. 다각형도 격자도 없어서 어디서나 같은 값을 쓰는 태스크에도 둘 수 있다.

`I`와 `J`는 위치에 따라 값을 바꾸는 태스크를 위한 것이고, 표에 적은 때가 되면 TC가 그 값을 보내야 한다. `J`의 값은 작업기 전체가 아니라 필지 경계의 다각형을 벗어난 장치 요소에 보낸다. 붐의 한쪽 끝처럼 작업기의 일부만 경계를 넘을 수도 있기 때문이다.

### VPN: ValuePresentation (D.51)

[`DVP`](#dvp-devicevaluepresentation-d-25)가 장치의 값에 하는 일을 파일 전체의 값에 한다. 정수 값을 사람이 읽을 값으로 바꾸는 방법이고, 루트 아래에 두면 [`DLT`](#dlt-datalogtrigger-d-17), [`PDV`](#pdv-processdatavariable-d-41), [`PDT`](#pdt-product-d-42), [`PAN`](#pan-productallocation-d-43)이 가리켜 쓴다. 보여 줄 값을 구하는 식과 `C`를 적는 방법도 `DVP`와 같고, 계산한 값은 언제나 `D`에 적은 자릿수로 반올림한다.

```text
보여 줄 값 = (정수 값 + Offset) × Scale
```

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | Offset | 더할 값, −2³¹~2³¹−1 |
| C (필수) | Scale | 곱할 값, 10⁻⁹~10⁸ |
| D (필수) | NumberOf<wbr>Decimals | 소수점 아래 자릿수, 0~7 |
| E | UnitDesignator | 단위, 최대 32자 |
| F | Colour<wbr>LegendIdRef | 색 범례 [`CLD`](#cld-colourlegend-d-8) 참조 |

```xml
<VPN A="VPN1" B="0" C="0.01" D="0" E="kg/ha"/>
```

DDI 6의 단위는 mg/m²라서 15000이라는 값은 읽기 어렵다. 이 `VPN`을 거치면 (15000 + 0) × 0.01로 150 kg/ha가 된다.

### WKR: Worker (D.52)

태스크에 이름을 올릴 수 있는 작업자다. 루트 아래에 놓이고, [`TSK`](#tsk-task-d-46)의 `F`와 [`WAN`](#wan-workerallocation-d-53)이 가리킨다. 둘의 뜻은 다르다. `WAN`은 누가 언제 일했는지를 시각과 함께 남기지만, `TSK`의 `F`는 책임자가 누구인지만 알린다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | ~Id | ID |
| B (필수) | ~LastName | 성, 최대 32자 |
| C | ~FirstName | 이름, 최대 32자 |
| D | ~Street | 도로명 주소, 최대 32자 |
| E | ~POBox | 사서함, 최대 32자 |
| F | ~PostalCode | 우편번호, 최대 10자 |
| G | ~City | 도시, 최대 32자 |
| H | ~State | 주나 도, 최대 32자 |
| I | ~Country | 나라, 최대 32자 |
| J | ~Phone | 전화번호, 최대 20자 |
| K | ~Mobile | 휴대전화, 최대 20자 |
| L | ~LicenseNumber | 면허 번호, 최대 32자 |
| M | ~Email | 이메일, 최대 64자 |

### WAN: WorkerAllocation (D.53)

작업자가 언제부터 언제까지 이 태스크에서 일했는지를 남긴다. [`TSK`](#tsk-task-d-46) 안에 놓인다. 속성은 `A`(WorkerIdRef, [`WKR`](#wkr-worker-d-52) 참조) 하나이고 필수다. 자식으로 둘 수 있는 [`ASP`](#asp-allocationstamp-d-2) 하나가 그 시각을 담으며, 작업자가 바뀌면 `WAN`을 새로 더한다.

```xml
<WAN A="WKR1">
  <ASP A="2026-04-13T09:30:00+09:00" B="2026-04-13T12:00:00+09:00" D="4"/>
</WAN>
<WAN A="WKR2">
  <ASP A="2026-04-13T13:00:00+09:00" D="4"/>
</WAN>
```

오전에는 첫째 작업자가 일했고, 오후 1시부터 둘째 작업자가 일하고 있다.

### XFC: ExternalFileContents (D.54)

내용이 많은 파일 세트는 요소의 일부를 다른 XML 파일로 빼낼 수 있다. XML 파일에는 맨 바깥 요소가 하나만 있어야 하므로, 빼낸 요소들을 `XFC`로 한 번 감싼다. 속성은 없다.

안에 담을 수 있는 요소는 열다섯 가지다. `CCG`, `CCT`, `CLD`, `CPC`, `CTP`, `CTR`, `DVC`, `FRM`, `OTQ`, `PDT`, `PFD`, `PGP`, `TSK`, `VPN`, `WKR`이며, 모두 루트 바로 아래에 두던 요소다.

### XFR: ExternalFileReference (D.55)

빼낸 파일의 이름을 적어 메인 파일과 잇는다. 루트 아래에 놓이고 자식은 없다. 속성은 둘 다 필수다.

| 태그 | 이름 | 뜻과 값 |
|---|---|---|
| A (필수) | Filename | 파일 이름, 8자 |
| B (필수) | Filetype | 파일의 형식, 1(XML) |

`A`에는 담긴 요소의 약어 뒤에 숫자 다섯 자리를 붙인 이름을 확장자 없이 적는다. `CTR00001`이면 고객을 모아 둔 파일이다. 쓸 수 있는 약어는 `XFC`가 담을 수 있는 열다섯 가지다. 고객을 `CTR00001`과 `CTR00002`로 나누거나, 일부는 메인 파일에 남겨 두어도 된다(8.5).

파일 하나에는 한 가지 요소만 담을 수 있다. 고객과 필지를 한 파일에 섞지 못한다는 뜻이다. 빼낸 파일 안에서 다시 다른 파일을 가리키거나 `XFC` 안에 `XFC`를 넣는 것도 안 된다.

고객을 모두 빼냈다면 `TASKDATA.XML`의 루트 안에는 고객 대신 다음 한 줄을 적는다.

```xml
<XFR A="CTR00001" B="1"/>
```

그리고 `CTR00001.XML`에 빼낸 고객을 담는다.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<XFC>
  <CTR A="CTR1" B="Kim"/>
  <CTR A="CTR2" B="Lee"/>
</XFC>
```

## 표준 안에서 엇갈리는 곳

같은 내용을 두 곳에서 다르게 적어, 파일을 만들거나 읽을 때 하나를 골라야 하는 자리가 있다. 파일이 올바른지는 결국 isobus.net에 공개된 [스키마](https://www.isobus.net/isobus/file/supportingDocuments)로 검사한다(8.4). 그래서 지금 공개된 버전 4의 스키마(V4-3, 2018년)가 어느 쪽을 받아들이는지도 함께 적었다.

### structure label의 바이트 순서 (D.12와 D.19)

`DVC`의 설명에서는 라벨의 Byte 1이 가장 낮은 자리라서 글자의 맨 끝에 온다. 그런데 `CAT`의 설명은 같은 라벨의 Byte 1을 가장 높은 자리라고 한다. 그대로 따르면 한 장치의 라벨이 두 요소에서 서로 뒤집혀 적힌다. 정작 표준이 두 요소를 함께 쓴 예에서는 `CAT`의 `C`와 그 장치의 `DVC`에 적힌 `F`가 똑같은 글자다. `CAT`에도 `DVC`의 `F`를 그대로 베껴 적고, 견줄 때도 글자 그대로 견주는 편이 안전하다(추론).

라벨을 늘려 쓴다면 하나 더 조심할 것이 있다. 늘린 바이트는 글자의 앞쪽에 오는데, 스키마는 앞의 7바이트에 `FF`가 없는지를 검사한다. 늘린 바이트에도 `FF`를 쓰지 않으면 문제가 생기지 않는다.

### 채운 양에 적는 값 (D.43)

`PAN`의 설명은 채움에 통으로 들어간 양을 적는다고 한다. 그런데 같은 절의 예는 2 l가 남은 통을 50 l까지 채우고 나서, 넣은 양인 48 l가 아니라 채운 뒤의 양인 50 l를 적었다. 이 페이지는 설명을 따랐다. 상대가 어느 쪽으로 읽을지 알 수 없다면, 채운 직후에 남은 양(3)을 하나 더 기록해 두는 방법이 있다. 그러면 통에 얼마가 들었는지는 어느 쪽으로 읽어도 분명해진다(추론).

### 재료가 되는 제품에 있어야 하는 속성 (D.42와 D.45)

두 절은 모두 혼합물을 다른 혼합물의 재료로 쓰지 못하게 한다. 그러면서 D.42는 재료로 가리킨 제품이 혼합물이면 `E`와 `G`가 있어야 한다고 적었고, D.45는 재료가 되는 모든 제품에 `E`와 함께 배합표의 양이 있어야 한다고 적었다. 단일 제품에는 배합표가 없으니 적을 값도 없다. 이 페이지는 재료에는 `E`만, 혼합물 자신에는 `E`와 `G`가 모두 있어야 한다고 읽었다(추론). 스키마는 둘 다 선택으로 두어 가려 주지 않는다.

### 태스크 하나에 든 작업의 수 (D.27, D.41과 D.46)

`TSK`의 표에 따르면 `OTP`는 하나까지다. 그런데 `GRD`의 설명은 `OTP`가 여러 개인 태스크를 이야기하고, `PDV`의 설명도 시비와 파종을 함께 하는 태스크를 예로 든다. 작업이 여럿이어도 `OTP`는 하나만 적고, 값마다 어느 작업의 것인지를 `PDV`의 `F`로 나누면 두 규칙을 모두 지킬 수 있다(추론).

### 본보기 구역에 적는 값 (D.41과 8.6.2)

type 2 격자에서 본보기로 쓰는 `TZN`에는 값을 정하지 않은 `PDV`가 들어간다. 그 자리를 8.6.2의 예는 `B="0"`으로, D.41의 예는 `B=""`로 적었다. `B`는 반드시 있어야 하는 정수라서 스키마는 빈 값을 받아들이지 않는다. 쓸 때는 0을 적고, 읽을 때는 둘 다 받아들이는 편이 안전하다(추론).

### FMIS의 이름과 버전 (D.32)

루트의 속성 가운데 회사와 버전을 적는 네 개에는, FMIS가 만든 파일에서는 쓰지 않는다는 각주가 붙어 있다. `TaskController`로 시작하는 둘은 그렇게 읽어도 되지만, `ManagementSoftware`로 시작하는 둘은 FMIS가 자기 이름을 적는 자리라서 말이 맞지 않는다. 게다가 같은 절의 예는 FMIS가 만든 파일인데도 넷을 모두 적었다.

스키마는 `ManagementSoftware`의 둘을 언제나 필수로, `TaskController`의 둘을 선택으로 정했다. 그러니 FMIS가 만든 파일에는 앞의 둘을, MICS가 만든 파일에는 넷을 모두 적으면 된다.

### 기록할 범위의 경계 (D.17과 B.2)

`DLT`에서는 `E`와 `F`의 값도 기록할 범위에 든다. 그런데 TC가 이 조건을 작업기에 전할 때 쓰는 측정 명령은, 기준보다 크거나 작을 때 값을 보내라고 한다. 기준과 똑같은 값은 빠지는 셈이다. 경계의 값까지 꼭 기록해야 한다면 기준을 1만큼 넓혀 명령하고, 그래서 범위를 벗어난 값이 오면 버리면 된다(추론).

### MICS가 고치거나 지워도 되는 것 (A.1, D.3과 8.4)

MICS는 coding data를 고치거나 지우면 안 된다(8.4). 그런데 이 규칙과 맞지 않는 자리가 둘 있다.

하나는 첨부 파일이다. 8.4의 표는 `AFE`를 coding data로 분류하지만, D.3은 external data라는 다른 종류로 부르고, `B`가 1이면 TC가 곧바로 지워도 된다고 한다. `AFE`만을 두고 정한 D.3의 규칙이 앞선다고 읽는 것이 자연스럽다(추론).

다른 하나는 장치다. 작업기에서 받은 DDOP가 파일에 이미 있는 `DVC`와 다르면, A.1은 그 `DVC`를 고쳐도 되고 새 `DVC`로 더해도 된다고 한다. FMIS가 만든 `DVC`라면 고치는 쪽은 8.4에 어긋난다. 새로 더하는 쪽은 두 규칙에 모두 맞는다.

### 바이너리 파일의 이름과 헤더 (6.2, 6.8.1.1, 8.5와 D.27, D.49)

파일 이름은 모두 대문자로 써야 한다(8.5). 그런데 확장자를 정한 6.2와 6.8.1.1은 `.bin`과 `.xml`이라고 적었고, `TLG`의 예도 `TLG00001.xml`이다. 쓸 때는 대문자로 적고, 읽을 때는 대소문자를 가리지 않고 찾는 편이 안전하다(추론).

6.8.1.1은 격자에도 로그처럼 바이너리 파일과 XML 헤더 파일이 하나씩 생긴다고 한다. 그러나 `GRD`의 정의와 8.6.2에는 바이너리 파일 하나만 있고, 헤더가 할 일은 `GRD` 요소가 맡는다. 이 페이지는 요소의 정의를 따랐다.

### 그 밖의 작은 차이

- `GST`의 표는 `A`와 `B`를 모두 필수로 표시했지만, 설명과 관계도는 둘 가운데 하나만 있으면 된다고 한다. 스키마는 둘 다 선택으로 두었다.
- `ASP`와 `TIM`에 넣는 `PTN`을 본문과 스키마는 두 개까지, 관계도는 하나까지로 정했다. 버전 3의 스키마가 하나까지였으므로, 관계도에는 옛 규칙이 남은 것으로 보인다(추론).
- 이미 기록한 할당은 고치지 말라는 6.4와 달리, D.10은 continuous 코멘트가 끝나면 같은 `CAN`에 끝난 시각을 더하라고 한다. 아직 끝나지 않은 할당을 마무리하는 것까지 막는 규칙은 아니라고 읽었다(추론).
- 필지를 다른 필지의 자식 요소라고 부르지만, 표에도 스키마에도 `PFD` 안에 `PFD`를 넣는 자리는 없다. 자식 필지가 `I`로 부모를 가리킬 뿐이다. 자식이 둘인 예가 본문에 있는데 관계도는 하나까지로 그렸다.
- `ASP`, `LSG`, `PLN`이 놓이는 곳의 목록에는 버전 4에서 생긴 `CAT`, `GAN`, `GST`, `GGP`, `GPN`이 빠져 있고, 루트의 자식 목록에는 `AFE`와 `BSN`이 빠져 있다. 이 페이지는 품는 쪽의 표를 따랐다.
- `XFC`와 `XFR`에 쓸 수 있는 요소의 목록에 `BSN`이 없지만 스키마는 받아들인다.
- 스키마의 `PAN`에는 표준의 표에 없는 선택 속성이 하나 더 있다. `G`(ProductSubTypeIdRef)이고, 값은 `PDT` 참조다.
- 준비나 수리처럼 일부 시간만 가려내지 못하는 MICS가 그 시간을 무엇으로 적을지도 D.48과 G.2가 다르다. 이 이야기는 [다음 페이지](/study/isobus/appendix-iso-part10-ddop)의 끝에 있다.
- 시각에 붙이는 시간대를 6.2는 있어도 되는 것으로, D.2와 D.48은 알고 있다면 반드시 적어야 하는 것으로 정했다. 이 페이지는 더 엄한 쪽을 따랐다.
- 버전 3의 로그에서 시간대를 구할 때 표준은 UTC에서 로컬 시간을 빼라고 한다. `+09:00` 같은 꼴로 적으려면 거꾸로 로컬 시간에서 UTC를 빼야 한다.
- Curve의 퍼뜨린 선은 `GPN`의 `D`에 달리 적지 않으면 같은 모양으로 본다는데, `D`에는 Pivot에 쓰는 값밖에 없다.
- 부속서 C의 설명에 나오는 TaskHeaderData라는 요소는 어디에도 없다. `TSK`의 속성을 묶어 부르는 말로 읽는다(추론).
