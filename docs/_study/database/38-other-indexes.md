---
title: "다른 모양의 인덱스"
description: "B+Tree로 풀리지 않는 부탁 다섯을 만난다. 해시, 글 속의 낱말과 배열을 뒤집어 적는 인덱스, 셈한 값이나 일부에만 거는 인덱스, 겹치는 기간과 아주 큰 테이블의 인덱스를 재 보고 고른다."
date: 2026-12-24
tags: [데이터베이스, 인덱스, 전문 검색, PostgreSQL]
prev: /study/database/37-index-design
next: /study/database/39-vector-search
---

# 다른 모양의 인덱스

## 면접 질문

::: details Q1. (기본) 해시 인덱스는 언제 쓰고, 왜 기본 인덱스가 되지 못하나?
같은 값인지만 묻는 조회에 쓴다. 값을 해시 함수에 넣어 나온 번호의 버킷으로 곧장 가므로 트리를 내려가지 않고, 긴 글자 대신 짧은 해시값만 적어 인덱스도 작다.

대신 값의 순서를 잃는다. 범위 조건, 정렬, `LIKE 'abc%'`에 쓰지 못하고, PostgreSQL에서는 UNIQUE를 걸 수도 없다. 이런 조회가 흔해서 기본은 B+Tree다. MySQL의 InnoDB는 `USING HASH`라고 적어도 B+Tree를 만든다.
:::

::: details Q2. (기본) 상담 글을 `LIKE '%진딧물%'`로 찾는 화면이 느리다. 어떻게 고치겠는가?
낱말마다 그 낱말이 든 글의 번호를 적어 두는 전문 검색 인덱스를 만든다. B+Tree는 값이 무엇으로 시작하는지를 알아야 쓸 수 있어서 이 조건에는 도움이 되지 않는다.

한국어는 "진딧물이", "진딧물을"처럼 낱말에 조사가 붙으므로, 빈칸으로 자르는 기본 파서로는 많은 글을 놓친다. MySQL이면 두 글자씩 겹쳐 자르는 ngram 파서를, PostgreSQL이면 `pg_trgm`과 GIN을 쓴다. 조사를 떼거나 비슷한 말까지 찾아야 하면 검색 엔진을 따로 둔다.
:::

::: details Q3. (기본) 컬럼을 함수로 감싼 조건에는 인덱스를 쓸 수 없나?
그 컬럼에 만든 보통 인덱스는 쓰지 못한다. 인덱스에는 원래 값이 적혀 있고, 함수를 거친 값은 어디에도 없기 때문이다.

먼저 컬럼을 그대로 두도록 조건을 고칠 수 있는지 본다. `DATE(ordered_at) = …`는 범위 조건으로 바꾸면 된다. `REPLACE(name, ' ', '')`처럼 바꿀 수 없으면 셈한 결과를 적어 두는 인덱스를 그 식에 건다. 쿼리에는 인덱스를 만들 때와 같은 식을 적어야 한다.
:::

::: details Q4. (심화) 주문 100만 건 가운데 아직 보내지 않은 5,000건만 보는 화면이 있다. 인덱스를 어떻게 만들겠는가?
PostgreSQL이라면 `WHERE status = 'paid'`를 붙인 부분 인덱스를 만든다. 조건에 맞는 행만 담아서 작고, 주문을 보내면 항목도 빠져 작은 채로 남는다. 재 보니 상태와 주문 시각을 묶은 인덱스는 30MB, 부분 인덱스는 128KB였다. 쿼리의 조건에도 `status = 'paid'`가 있어야 이 인덱스를 쓴다.

MySQL에는 부분 인덱스가 없다. `(status, ordered_at)`으로 만들고 그만큼의 자리를 내준다.
:::

::: details Q5. (심화) 역색인이란 무엇이고, 보통 인덱스와 무엇이 다른가?
한 칸에 든 낱말이나 원소를 하나씩 떼어, 그것마다 들어 있는 행의 번호를 적어 둔 것이다. MySQL의 전문 검색 인덱스와 PostgreSQL의 GIN이 이 모양이다.

보통 인덱스는 행 하나에 항목이 하나라서 칸의 값 전체를 견줄 때 쓴다. 역색인에서는 행 하나가 여러 낱말 아래에 적히므로 "이 낱말이 들어 있는가"에 답할 수 있다. 대신 글 하나를 넣을 때 고칠 곳이 조각의 수만큼 늘어 쓰기가 느려진다.
:::

::: details Q6. (심화) 시각 순서로 끝없이 쌓이는 테이블에서 날짜로 찾는다. 인덱스가 너무 커지면 무엇을 생각해 볼 수 있나?
PostgreSQL의 BRIN이다. 이어진 페이지 128개마다 가장 작은 값과 가장 큰 값만 적어 두고, 찾는 날짜가 들 수 있는 묶음만 읽는다. 주문 100만 건에서 B+Tree는 21MB, BRIN은 24KB였다.

값의 순서와 저장된 순서가 맞아야 듣는다. 회원 번호처럼 뒤섞인 컬럼에 걸면 어느 묶음에나 들 수 있어서 아무것도 버리지 못한다. 한 건씩 찾는 일에도 B+Tree가 낫다.
:::

::: info 학습 목표
- 조건이 묻는 것을 보고 B+Tree로 되는지, 다른 모양의 인덱스가 필요한지 구분할 수 있다.
- 한글 글에서 낱말을 찾는 인덱스를 만들고, 파서에 따라 빠지는 글이 생기는 까닭을 설명할 수 있다.
- 셈한 값이나 일부 행에만 인덱스를 걸고, 쿼리가 그것을 쓰는 조건을 설명할 수 있다.
- GiST와 BRIN이 맞는 물음과 맞지 않는 데이터를 구분할 수 있다.
:::

::: tip 시작하기 전에
B+Tree의 모양과 `EXPLAIN`의 세 칸은 [34장](/study/database/34-btree-index)에, 인덱스를 쓰지 못하는 조건은 [37장](/study/database/37-index-design)에 있다.
:::

봄 예약이 끝난 주에 소라의 책상에는 쪽지가 다섯 장 쌓였다. 개발자는 로그인한 사람을 확인하는 인덱스가 너무 크다고 했고, 준호는 지난봄에 진딧물을 어떻게 답했는지 찾을 수가 없다고 했다. 꼬리표로 상담을 모으는 화면과 붙여 쓴 이름으로 회원을 찾는 화면은 열 때마다 테이블을 통째로 읽었다. 농기계를 빌려주는 사람은 날짜가 겹치는 대여를 찾아 달라고 했다. 소라는 37장에서 세운 기준대로 컬럼을 골라 인덱스를 붙여 보았다. 그런데 어떤 것은 아예 쓰이지 않았고, 어떤 것은 쓰여도 덩치만 컸다.

지금까지 만든 인덱스는 모두 B+Tree였다. B+Tree는 값을 순서대로 세워 둔 찾아보기라서, 순서로 답할 수 있는 물음에 강하다. 같은가, 어디부터 어디까지인가, 무엇으로 시작하는가. 쪽지 다섯 장은 여기서 조금씩 벗어난 것을 묻고 있었다. 물음이 다르면 찾아보기의 모양도 달라야 한다. 갖춘 것이 서로 달라서 MySQL과 PostgreSQL을 오가며 하나씩 풀어 본다.

## 1. 같은지만 묻는다면: 해시

회원이 로그인하면 서버는 아무도 짐작하지 못할 긴 글자를 하나 만들어 브라우저에 내준다. 토큰이라고 하는 이 글자를 브라우저가 화면을 열 때마다 함께 보내면, 서버는 그것을 `login_session`에서 찾아 누구인지 알아본다.

```sql
SELECT member_id
FROM login_session
WHERE token = 'c7a42298b1dc5b7ed91b81fb3254fb5bb87eaa93132d5f281fab6daab73133cc';
```

답은 1042번 회원이다. 토큰은 64글자이고, 30만 명이 한 번씩 로그인했다고 치고 PostgreSQL에 만들어 보니 이 컬럼의 인덱스가 27MB였다. 64글자를 빠짐없이 적어 차례까지 맞춰 두었기 때문이다. 그런데 토큰을 두고 묻는 것은 이것과 같은가 하나뿐이다. 무엇으로 시작하는지, 무엇보다 뒤인지는 물을 일이 없다. 쓰지도 않을 차례를 지키느라 자리를 내주고 있는 셈이다.

::: details 토큰 30만 개를 만드는 SQL
PostgreSQL의 `shop_big`에서 돌린다. 번호마다 정해진 글자가 나오게 했으니 누가 만들어도 토큰이 같다. 진짜 토큰은 짐작할 수 없는 값으로 만든다.

```sql
CREATE TABLE login_session AS
SELECT encode(sha256(('session' || n)::bytea), 'hex') AS token, n AS member_id
FROM generate_series(1, 300000) AS n;

CREATE INDEX idx_token ON login_session (token);
```
:::

34장에서 잠깐 본 해시는 차례를 버린다. 값을 계산식에 넣어 짧은 수로 바꾼 다음, 그 수로 정해지는 자리에 적는다. 계산식을 해시 함수, 나온 수를 해시값, 적는 자리를 **버킷**(bucket)이라고 한다. 같은 값을 넣으면 늘 같은 수가 나오므로, 찾을 때도 한 번만 셈하면 어느 버킷을 열지 안다.

![글자 순서로 이웃한 토큰 넷이 해시 함수를 거쳐 278번, 394번, 506번, 896번 버킷으로 흩어지는 모습](/images/study-database/38-hash-buckets-light.png)
![글자 순서로 이웃한 토큰 넷이 해시 함수를 거쳐 278번, 394번, 506번, 896번 버킷으로 흩어지는 모습](/images/study-database/38-hash-buckets-dark.png)

실제 인덱스에서 읽은 값이다. 나란히 서 있던 토큰 넷이 서로 먼 버킷으로 흩어졌다. 층을 내려가지 않고 버킷 하나로 곧장 가는 대가로 이웃을 잃은 것이다. PostgreSQL에서는 `USING hash`를 붙이면 이런 인덱스가 된다.

```sql
CREATE INDEX idx_token_hash ON login_session USING hash (token);
```

| 재 본 것 | B+Tree | 해시 |
|---|---:|---:|
| 인덱스의 크기(MB) | 27 | 8 |
| 한 번 찾을 때 읽은 페이지 | 4 | 2 |
| 이어서 10만 번 찾은 시간(초) | 0.55 | 0.36 |

크기가 3분의 1로 준 것은 64글자 대신 [4바이트짜리 해시값만 적기 때문이다](https://www.postgresql.org/docs/18/hash-index.html). 글자가 길수록 차이가 벌어진다. 해시값이 우연히 같은 토큰이 있어도 답은 틀리지 않는다. 찾아간 행의 토큰을 한 번 더 견준 다음에 내놓기 때문이다. 시간의 차이는 크기만큼 벌어지지 않는다. 한 번 찾는 데 드는 시간으로 나누면 둘 다 0.01밀리초가 되지 않는다.

소라는 그래도 B+Tree를 그대로 두었다. 두 사람의 토큰이 같으면 남의 계정으로 들어가게 되니 겹치지 않는다는 약속이 있어야 하는데, PostgreSQL의 해시 인덱스에는 UNIQUE를 걸 수 없다. UNIQUE가 만든 B+Tree가 어차피 있어야 한다면 해시는 자리만 더 차지한다. 해시가 맞는 곳은 이보다 좁다. 글자가 길고, 같은지만 묻고, 겹치지 않는다는 약속까지는 필요 없는 컬럼이다. 전에 올라온 사진인지 가려내려고 파일마다 적어 두는 긴 지문이 그런 예다.

### MySQL에서 USING HASH라고 적으면

MySQL에서도 같은 말을 적을 수는 있다.

```sql
CREATE TABLE login_try (
  token     CHAR(64) NOT NULL,
  member_id BIGINT NOT NULL,
  INDEX idx_token (token) USING HASH
);
```

오류 없이 끝나니 해시 인덱스가 생긴 줄 알기 쉽다. 이어서 `SHOW WARNINGS`를 쳐 보면 알림이 한 줄 남아 있다.

```text
Note 3502: This storage engine does not support the HASH index algorithm, storage engine default was used instead.
```

InnoDB는 해시를 지원하지 않아 기본 모양으로 만들었다는 말이다. 만들어진 것은 B+Tree다. MySQL에서 해시를 골라 쓸 수 있는 대표적인 자리는 데이터를 메모리에만 두는 [MEMORY 엔진](https://dev.mysql.com/doc/refman/8.4/en/memory-storage-engine.html)인데, 서버를 껐다 켜면 행이 모두 사라진다.

InnoDB가 스스로 해시를 만드는 일은 있다. 자주 찾는 페이지를 눈여겨보다가, 메모리에 해시를 하나 얹어 트리를 내려가는 걸음을 건너뛴다. 이것이 **적응형 해시 인덱스**(Adaptive Hash Index)다. 사람은 켜고 끄기만 할 뿐 어디에 만들지는 고르지 못한다. 여러 연결이 한꺼번에 쓰면 [서로 기다리게 만들기도 해서](https://dev.mysql.com/doc/refman/8.4/en/innodb-adaptive-hash.html) 득이 되는지는 재 보아야 안다. MySQL 8.4에서는 기본으로 꺼져 있고, 켤지 정하는 법은 [DB 성능 최적화 12장](/study/db-optimization/12-mysql-innodb)에 있다.

## 2. 글 속에서 낱말 찾기: 전문 검색

준호의 쪽지에는 "지난봄에 진딧물을 뭐라고 답했더라?"라고 적혀 있었다. [28장](/study/database/28-conceptual-design)에서 설계한 재배 상담이 몇 해 지나 5만 건으로 불어난 뒤의 일이다. 소라는 먼저 11장에서 배운 대로 찾아보았다.

```sql
SELECT id, question
FROM consult
WHERE question LIKE '%진딧물%'
ORDER BY id
LIMIT 3;
```

| id | question |
|---:|---|
| 50 | 고추 진딧물을 없애고 싶어요. 비가 온 뒤로 그래요 |
| 100 | 딸기 모종에 진딧물 약을 쳐도 되나요. 지난주부터 그래요 |
| 150 | 상추 새순에 붙은 게 진딧물인가요. 옆 밭은 멀쩡해요 |

`LIMIT`을 떼고 세면 모두 1,000건이다. 그 1,000건을 고르려고 MySQL은 5만 건을 모두 읽었다. 낱말이 글의 어디에 있을지 정해지지 않았으니, 37장에서 보았듯 `question`에 인덱스를 만들어 두어도 쓰이지 않는다.

::: details 상담 5만 건을 만드는 SQL
MySQL의 `shop_big`에서 돌린다. 지어낸 문장을 섞어 만든 것이라 앞뒤가 맞지 않는 글도 있다.

```sql
CREATE TABLE consult (
  id       INT PRIMARY KEY,
  question VARCHAR(200) NOT NULL
);

INSERT INTO consult (id, question)
SELECT id, CONCAT(
  ELT(1 + id % 7, '토마토', '고추', '딸기', '상추', '오이', '호박', '배추'), ' ',
  IF(id % 50 = 0,
     ELT(1 + id DIV 50 % 5, '잎 뒤에 진딧물이 붙었어요', '진딧물을 없애고 싶어요',
         '모종에 진딧물 약을 쳐도 되나요', '새순에 붙은 게 진딧물인가요',
         '잎에 복숭아혹진딧물이 보여요'),
     ELT(1 + id % 13, '아래쪽 잎이 노래져요', '이파리가 누렇게 떠요', '잎 끝이 말라요',
         '모종이 축 처져요', '꽃이 자꾸 떨어져요', '열매가 갈라져요',
         '모종은 언제 옮겨 심나요', '물은 며칠마다 주나요', '웃거름은 언제 주나요',
         '잎에 흰 가루가 앉았어요', '줄기가 가늘게 웃자라요', '곁순은 언제 따나요',
         '뿌리가 갈색으로 변했어요')), '. ',
  ELT(1 + id % 11, '어떻게 해야 하나요', '지난주부터 그래요', '사진 붙였습니다',
      '작년에는 괜찮았는데요', '하우스 온도는 낮에 25도예요', '거름은 두 번 줬어요',
      '비가 온 뒤로 그래요', '옆 밭은 멀쩡해요', '급합니다', '전화 부탁드려요',
      '농약은 안 쓰고 싶어요'))
FROM member
WHERE id <= 50000;
```
:::

책 뒤의 찾아보기를 다시 떠올려 보자. "흰가루병 … 12, 48, 103"처럼 낱말 하나에 쪽 번호가 여럿 붙어 있다. 이메일 인덱스는 칸에 든 값을 통째로 한 항목에 적었지만, 책의 찾아보기는 글을 낱말로 잘라 낱말마다 그것이 나온 곳을 적은 것이다. 원래는 글마다 낱말이 들어 있는데 이를 뒤집어 적었다고 해서 **역색인**(Inverted Index)이라고 한다. 이것으로 글에서 낱말을 찾는 일이 **전문 검색**(Full-Text Search)이다.

MySQL에서는 `FULLTEXT`를 붙여 만들고, 찾을 때는 `LIKE` 대신 `MATCH`와 `AGAINST`를 쓴다.

```sql
CREATE FULLTEXT INDEX idx_word ON consult (question);

SELECT COUNT(*) AS cnt
FROM consult
WHERE MATCH(question) AGAINST('진딧물');
```

1,000이 나와야 하는데 200이 나온다. 나머지 800건은 어디로 갔을까?

### 조사가 붙은 낱말

MySQL이 글을 자르는 자리는 빈칸과 문장 부호다. 영어라면 이것으로 충분하다. 그런데 한국어에서 "진딧물이 붙었어요"를 자르면 "진딧물이"가 한 낱말이 된다. "진딧물을"과 "진딧물인가요"도 저마다 다른 낱말로 적힌다. 찾아보기에 "진딧물"로 올라간 것은 "진딧물 약을"처럼 뒤를 띄어 쓴 200건뿐이었다. 두 글자인 "딸기"는 사정이 더 나빠서 한 건도 나오지 않는다. [세 글자보다 짧은 낱말](https://dev.mysql.com/doc/refman/8.4/en/fulltext-fine-tuning.html)은 아예 적지 않기 때문이다.

글을 낱말로 자르는 부품을 파서(parser)라고 한다. MySQL에는 빈칸만으로 낱말이 갈리지 않는 한국어, 중국어, 일본어를 위해 [ngram 파서](https://dev.mysql.com/doc/refman/8.4/en/fulltext-search-ngram.html)가 함께 들어 있다. 파서를 바꿔 인덱스를 다시 만든다.

```sql
DROP INDEX idx_word ON consult;

CREATE FULLTEXT INDEX idx_question ON consult (question) WITH PARSER ngram;
```

이 파서는 무엇이 낱말인지 따지지 않고 글자를 둘씩 겹쳐 가며 자른다. "진딧물이"는 "진딧", "딧물", "물이"가 된다. 찾는 말도 똑같이 잘라 "진딧"과 "딧물"이 나란히 든 글을 고른다.

![상담 네 건을 두 글자 조각으로 잘라 조각마다 글 번호를 적고, 진딧과 딧물로 세 글을 찾는 모습](/images/study-database/38-inverted-light.png)
![상담 네 건을 두 글자 조각으로 잘라 조각마다 글 번호를 적고, 진딧과 딧물로 세 글을 찾는 모습](/images/study-database/38-inverted-dark.png)

상담 네 건만 놓고 그린 것이다. 뒤에 무엇이 붙었든 "진딧물"이 든 글 셋은 두 조각 아래에 빠짐없이 적혀 있다. 5만 건에서 다시 세어 본다. 이번에는 조각이 나란히 이어진 글만 세도록 `IN BOOLEAN MODE`를 붙인다. 빼면 어떻게 되는지는 곧 본다.

```sql
SELECT COUNT(*) AS cnt
FROM consult
WHERE MATCH(question) AGAINST('진딧물' IN BOOLEAN MODE);
```

빠짐없이 1,000이 나왔다. 찾는 방법마다 센 것을 모으면 빠진 글이 어떤 것인지 드러난다.

| 찾는 방법 | 찾은 글 |
|---|---:|
| `LIKE '%진딧물%'` | 1,000 |
| 기본 파서로 `진딧물` | 200 |
| 기본 파서로 `진딧물*` | 800 |
| ngram 파서로 `진딧물` | 1,000 |

셋째 줄의 별표는 "진딧물"로 시작하는 낱말을 모두 달라는 말이다. 뒤에 붙은 조사는 이것으로 풀리지만 200건이 모자란다. "복숭아혹진딧물이"처럼 앞에 다른 말이 붙은 글이다. ngram은 둘 다 놓치지 않으면서 읽는 글을 5만 건에서 1,000건으로 줄였고, 시간은 12밀리초에서 4밀리초가 됐다. 드문 말일수록 차이가 벌어진다. `LIKE`는 몇 건을 찾든 5만 건을 읽지만, 인덱스는 그 조각이 든 글만 읽는다.

### BOOLEAN MODE가 하는 일

`IN BOOLEAN MODE`를 빼면 뜻이 달라진다. "노래져요"를 그냥 찾으면 15,077건이나 나온다. "노래", "래져", "져요" 가운데 [하나라도 든 글을 모두](https://dev.mysql.com/doc/refman/8.4/en/fulltext-search-ngram.html) 고르기 때문이다. "모종이 축 처져요"도 "열매가 갈라져요"도 "져요" 하나로 걸려 나온다. 대신 이쪽은 글마다 점수를 매겨 많이 맞는 글을 위로 올려 준다. 손님이 낱말을 대충 쳐 넣는 검색 칸이라면 이 편이 낫다. 준호처럼 그 말이 든 글을 빠짐없이 모으려면 `BOOLEAN MODE`를 붙인다. 그러면 조각이 나란히 이어진 3,770건만 남는다.

편한 만큼 쓰는 쪽이 느려진다. 글 하나에서 조각이 열두 개쯤 나오므로 상담 한 건을 넣을 때마다 찾아보기의 열두 곳을 고쳐야 한다. 상담 1만 건을 한꺼번에 넣어 보니 인덱스가 없을 때 0.03초, ngram 인덱스가 있을 때 0.14초가 걸렸다. "잎"처럼 한 글자인 말은 조각보다 짧아서 찾지 못한다는 것도 알아 두어야 한다.

::: info PostgreSQL에서는
PostgreSQL에는 필요한 기능을 골라 더하는 확장이 있다. 그 가운데 `pg_trgm`은 글자를 셋씩 자르고, 자른 조각을 GIN이라는 역색인에 담게 해 준다. 쿼리는 `LIKE`를 그대로 두어도 인덱스를 쓴다. 상담을 만드는 SQL은 MySQL의 것이라, PostgreSQL에서는 그 5만 건을 옮겨 담고 쟀다. 결과만 보면 된다.

```sql
CREATE EXTENSION pg_trgm;

CREATE INDEX idx_question ON consult USING gin (question gin_trgm_ops);
```

세 글자씩 자르므로 "진딧물"은 빨라진다. "노래"처럼 두 글자인 말은 [꺼낼 조각이 없어](https://www.postgresql.org/docs/18/pgtrgm.html) 5만 건을 모두 읽었다. 리뷰 98만 건으로 재 본 기록은 [LIKE 검색 최적화](/posts/database/2025-09-30-likesearch)에 있다.
:::

이 인덱스들은 글자를 맞춰 볼 뿐 말뜻은 모른다. 조사를 떼어 낱말의 원래 꼴을 찾거나 오타까지 받아 주려면 [3장](/study/database/03-database-kinds)에서 본 검색 엔진을 따로 둔다. "노래져요"로 찾으면 "누렇게 떠요"라고 적은 상담이 빠지는 문제는 [39장](/study/database/39-vector-search)에서 푼다.

## 3. 한 칸에 값이 여럿일 때: 배열과 JSON

셋째 쪽지는 꼬리표 이야기다. 상담사는 답을 달면서 꼬리표를 붙인다. "모종에 진딧물 약을 쳐도 되나요"라는 글에 "벌레"라는 말은 없지만, 꼬리표에는 `["벌레", "진딧물", "약"]`이 남는다. 칸마다 값을 하나만 둔다는 5장의 약속대로라면 꼬리표마다 한 행씩 적는 테이블을 따로 두는 것이 정석이다. 개발자는 짧은 이름 몇 개라며 `consult`의 JSON 컬럼 `tags`에 배열로 담아 두었다. 벌레 상담만 모아 보려 하자 그 대가가 드러났다.

```sql
SELECT COUNT(*) AS cnt
FROM consult
WHERE '벌레' MEMBER OF (tags);
```

`MEMBER OF`는 배열에 그 값이 들어 있는지 묻는다. 답은 1,000인데 이번에도 5만 건을 모두 읽었다. 앞 절의 글과 사정이 같다. 글에 낱말이 여럿 들었듯 이 칸에도 값이 여럿 들었고, 칸 전체를 한 항목으로 적는 인덱스는 그 속을 들여다보지 못한다.

::: details 꼬리표를 붙이는 SQL
```sql
ALTER TABLE consult ADD COLUMN tags JSON;

UPDATE consult
SET tags = CASE
  WHEN question LIKE '%진딧물%' THEN JSON_ARRAY('벌레', '진딧물', ELT(1 + id % 3, '잎', '약', '하우스'))
  WHEN question LIKE '%흰 가루%' THEN JSON_ARRAY('흰가루병', '잎', '약')
  WHEN question LIKE '%노래%' OR question LIKE '%누렇게%' THEN JSON_ARRAY('잎', '거름')
  WHEN question LIKE '%물은%' THEN JSON_ARRAY('물')
  ELSE JSON_ARRAY('기르기')
END;
```
:::

푸는 방법도 같다. 배열을 풀어 원소마다 항목을 하나씩 적으면 된다. MySQL에서는 이런 인덱스를 **다중 값 인덱스**(Multi-Valued Index)라고 하고, 배열의 원소를 어떤 타입으로 볼지 `CAST`로 밝혀 만든다.

```sql
CREATE INDEX idx_tags ON consult ((CAST(tags AS CHAR(20) ARRAY)));
```

같은 쿼리에 `EXPLAIN`을 붙여 보면 `ALL`이던 `type`이 `ref`로 바뀌고, 5만 가까이 되던 `rows`가 답과 같은 1,000이 되었다. 모양은 여전히 B+Tree인데 행 하나에 항목이 여럿이다. 상담 5만 건에 꼬리표가 모두 67,078개라서 항목도 그만큼 적힌다. 꼬리표 둘이 다 붙은 상담은 `JSON_CONTAINS(tags, '["벌레", "약"]')`로, 하나라도 붙은 상담은 `JSON_OVERLAPS(tags, '["벌레", "약"]')`로 찾는다. 다중 값 인덱스는 [이 셋으로 물을 때만](https://dev.mysql.com/doc/refman/8.4/en/create-index.html) 쓰인다.

PostgreSQL에서는 컬럼을 `JSONB`로 두고 GIN을 건다. 앞에서 글자 조각을 담던 그 역색인이다. 여기서도 옮겨 담은 상담으로 쟀다.

```sql
CREATE INDEX idx_tags ON consult USING gin (tags);

SELECT COUNT(*) AS cnt
FROM consult
WHERE tags @> '["벌레", "약"]';
```

`@>`는 왼쪽이 오른쪽을 담고 있는지 묻는 연산자다. 답은 333이다. GIN은 배열만이 아니라 이름과 값의 짝도 함께 풀어 적는다. 그래서 [9장](/study/database/09-date-other-types)의 상품 설명에서 재질로 찾는 `spec @> '{"material": "스테인리스"}'`도 `spec`에 건 GIN 하나로 빨라진다. MySQL에서 JSON 속의 이름 하나로 찾는 방법은 다음 절에 나온다.

## 4. 셈한 값에 걸고, 일부에만 건다

넷째 쪽지는 [14장](/study/database/14-functions-case)에서 만난 배송 담당의 것이다. 그때 "민지네농장"처럼 붙여 쓴 이름으로도 찾게 하려고 `REPLACE`로 빈칸을 없앤 이름과 견주었다. 회원이 여섯일 때는 괜찮던 이 조건이 30만 명이 되자 찾을 때마다 0.06초를 쓴다.

```sql
SELECT id, name
FROM member
WHERE REPLACE(name, ' ', '') = '농장012345';
```

| id | name |
|---:|---|
| 12345 | 농장012345 |

한 명을 찾으면서 30만 명의 이름을 모두 고쳐 견준다. `name`에 인덱스를 만들어도 소용이 없다. 거기에는 저장된 이름이 적혀 있고, 빈칸을 없앤 이름은 어디에도 없기 때문이다. 그렇다면 빈칸을 없앤 이름을 인덱스에 적으면 된다.

```sql
CREATE INDEX idx_name_joined ON member ((REPLACE(name, ' ', '')));
```

괄호가 두 겹인 것은 컬럼의 이름이 아니라 식이라는 표시다. 이렇게 셈한 결과에 거는 인덱스를 MySQL에서는 [함수 기반 인덱스](https://dev.mysql.com/doc/refman/8.4/en/create-index.html)(Functional Index), PostgreSQL에서는 [식 인덱스](https://www.postgresql.org/docs/18/indexes-expressional.html)(Expression Index)라고 부른다. 이제 `EXPLAIN`을 붙이면 한 행만 들여다보겠다고 나온다.

```text
+------+-----------------+------+
| type | key             | rows |
+------+-----------------+------+
| ref  | idx_name_joined |    1 |
+------+-----------------+------+
```

걸리는 시간은 0.1밀리초 안쪽이 되었다. 회원의 이름이 바뀌면 MySQL이 식을 다시 셈해 인덱스도 함께 고친다. 쓰는 쪽에서 지킬 것은 하나, 쿼리에도 인덱스를 만들 때와 같은 식을 적는 것이다. 지울 빈칸을 두 개로 잘못 적어 `REPLACE(name, '  ', '')`라고만 해도 다른 식이 되어 다시 30만 명을 모두 읽는다.

37장에서 미뤄 둔 이메일도 같은 방법으로 푼다. 대소문자를 가리는 PostgreSQL에서는 소문자로 바꾼 이메일을 인덱스에 적는다.

```sql
CREATE INDEX idx_email_lower ON member ((LOWER(email)));
```

로그인 쿼리가 `WHERE LOWER(email) = 'user12345@customer.example'`로 물으면, 30만 명을 모두 읽던 것이 한 명만 읽고 끝난다. `CREATE UNIQUE INDEX`로 만들면 대소문자만 다른 이메일로 또 가입하는 일까지 막는다.

JSON 속의 값 하나로 찾을 때도 이 방법을 쓴다. 9장에서 `practice`에 만든 `product_spec`이라면, 재질로 찾는 인덱스를 MySQL에서 이렇게 만든다.

```sql
CREATE INDEX idx_material
ON product_spec ((CAST(spec->>'$.material' AS CHAR(20)) COLLATE utf8mb4_bin));
```

쿼리에는 `WHERE spec->>'$.material' = '스테인리스'`라고만 적는다. 같은 식을 적으라고 했는데 여기에는 `CAST`가 없다. `CAST`만은 예외여서, MySQL이 쓸 인덱스를 고를 때 [인덱스의 식에서 벗겨 내고 견준다](https://dev.mysql.com/doc/refman/8.4/en/create-index.html). JSON에서 꺼낸 글자는 길이가 정해져 있지 않아 그대로는 인덱스에 담지 못한다. 그래서 인덱스를 만들 때만 스무 글자까지라고 정해 준 것이다.

`COLLATE`는 벗겨 주지 않으니 미리 맞춰 둔다. 8장에서 본 대로 콜레이션은 글자를 견주는 규칙이고, JSON의 글자는 `utf8mb4_bin`을 쓴다. 이것을 빼도 인덱스는 만들어지지만 위의 조건이 쓰지 않는다. 견주는 규칙이 다르면 다른 식으로 보기 때문이다.

### 몇 안 되는 행만 담기

배송 담당이 날마다 여는 화면이라면 37장의 "보낼 주문"도 있다. 결제는 끝났는데 아직 보내지 않은 주문을 오래된 것부터 스무 건 보여 주는 목록이다. 같은 쿼리를 PostgreSQL의 큰 가게에서 돌려 보자.

```sql
SELECT id, member_id, ordered_at
FROM orders
WHERE status = 'paid'
ORDER BY ordered_at
LIMIT 20;
```

37장에서처럼 `status`와 `ordered_at`을 묶으면 빨라진다. 그런데 이 인덱스가 30MB다. 주문 100만 건의 항목이 모두 들어가기 때문이다. 이 화면이 보는 `paid`는 그 가운데 5,000건, 0.5퍼센트뿐이다. 95만 건은 이미 끝난 `done`인데, 이렇게 많은 행을 고를 때는 인덱스가 오히려 느리다는 것을 37장에서 보았다. 쓰이지도 않을 항목이 자리를 거의 다 차지하고 있다. PostgreSQL에서는 조건에 맞는 행만 담은 인덱스를 만들 수 있다.

```sql
CREATE INDEX idx_paid ON orders (ordered_at)
WHERE status = 'paid';
```

`CREATE INDEX`에 `WHERE`가 붙었다. 이것이 **부분 인덱스**(Partial Index)다. 크기는 128KB로 앞의 것의 240분의 1이고, 수십 밀리초 걸리던 목록이 0.1밀리초쯤에 나온다. 주문을 보내 상태가 바뀌면 그 항목도 빠지므로, 주문이 1,000만 건이 되어도 밀린 주문이 늘지 않는 한 인덱스는 커지지 않는다. 대신 쿼리의 조건에 [인덱스의 조건이 담겨 있어야](https://www.postgresql.org/docs/18/indexes-partial.html) 쓰인다. `status = 'shipping'`으로 물으면 이 인덱스에는 답이 없다.

부분 인덱스에 UNIQUE를 붙이면 일부끼리만 겹치지 않게 할 수도 있다. [29장](/study/database/29-logical-design)에서 탈퇴한 회원을 표시만 해 두면 같은 이메일로 다시 가입할 수 없다고 했다. 탈퇴하지 않은 행에만 UNIQUE를 걸면 풀린다. MySQL에는 부분 인덱스가 없어서 다른 길로 돌아가는데, 두 방법 모두 [DB 성능 최적화 5장](/study/db-optimization/05-soft-delete)에 있다.

## 5. 겹치는 기간과 아주 큰 테이블

마지막 쪽지는 봄마다 빌려주는 농기계 이야기다. "3월 10일부터 사흘 동안 나가 있는 기계가 뭐죠?" PostgreSQL에 옮겨 둔 대여 기록 54,600건에는 빌려 간 시각과 돌려준 시각이 적혀 있다. 그 사흘에 조금이라도 걸친 대여는 시작이 13일 0시보다 앞이고 끝이 10일 0시보다 뒤인 것이다.

```sql
SELECT COUNT(*) AS cnt
FROM rental
WHERE start_at < '2026-03-13'
  AND end_at > '2026-03-10';
```

답은 375다. 소라는 두 컬럼을 묶어 `(start_at, end_at)`에 인덱스를 만들어 보았다. 그런데 375건을 세는 데 인덱스의 절반이 넘는 페이지 128개를 읽었다. 어느 기계인지 보려고 `COUNT(*)`를 `machine_id`로 바꾸자, PostgreSQL은 이 인덱스를 제쳐 두고 테이블을 모두 읽었다.

::: details 대여 기록 54,600건을 만드는 SQL
PostgreSQL의 `shop_big`에서 돌린다. 기계 300대를 두 해 동안 하루에서 사흘씩 빌려준 것으로 지어냈다.

```sql
CREATE TABLE rental (
  id         INT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  machine_id INT NOT NULL,
  start_at   TIMESTAMP NOT NULL,
  end_at     TIMESTAMP NOT NULL
);

INSERT INTO rental (machine_id, start_at, end_at)
SELECT m, s, s + make_interval(days => 1 + (m * 7 + k * 3) % 3, mins => (m * 13 + k * 5) % 300)
FROM generate_series(0, 181) AS k
CROSS JOIN generate_series(1, 300) AS m
CROSS JOIN LATERAL (
  SELECT TIMESTAMP '2025-01-01 08:00'
       + make_interval(days => k * 4 + m % 4, mins => (m * 37 + k * 11) % 540) AS s
) AS t;

CREATE INDEX idx_start_end ON rental (start_at, end_at);

VACUUM ANALYZE rental;
```
:::

왜 이렇게 많이 읽는지 보려고, 대여를 빌려 간 순서로 세워 그렸다.

![대여 열두 건을 시작한 순서로 세운 그림. B+Tree는 열 건을 지나가고 GiST는 겹치는 묶음 하나만 편다](/images/study-database/38-rental-overlap-light.png)
![대여 열두 건을 시작한 순서로 세운 그림. B+Tree는 열 건을 지나가고 GiST는 겹치는 묶음 하나만 편다](/images/study-database/38-rental-overlap-dark.png)

막대 하나가 대여 한 건이고, 찾는 사흘에 걸친 것을 진하게 칠했다. 3월 13일보다 앞에 시작한 대여는 맨 처음 것부터 모두 해당한다. 그림에서는 열 건이지만 실제로는 32,700건이다. [36장](/study/database/36-composite-covering)에서 보았듯 범위 조건 뒤에 오는 컬럼으로는 더 좁히지 못하므로, 진작에 돌아온 대여까지 하나씩 지나가야 한다. 돌려준 시각으로 세우면 이번에는 3월 10일 뒤에 돌아온 22,275건을 지나가야 한다. 기간은 시작과 끝 두 값으로 되어 있어서, 한 줄로 세우면 언제나 한쪽을 놓친다.

**GiST**(Generalized Search Tree)는 가까운 것끼리 묶고, 묶음마다 그 안의 것을 모두 덮는 기간을 적어 둔다. 그림 왼쪽의 상자가 그 묶음이다. 찾는 기간과 겹치지 않는 묶음은 펴 보지도 않고 버린다. 층을 내려가는 트리라는 점은 B+Tree와 같은데, 이정표에 값 대신 범위가 적혀 있는 셈이다.

```sql
CREATE INDEX idx_during ON rental USING gist (tsrange(start_at, end_at));

SELECT COUNT(*) AS cnt
FROM rental
WHERE tsrange(start_at, end_at) && tsrange('2026-03-10', '2026-03-13');
```

`tsrange`는 두 시각을 기간 하나로 묶는 함수이고, `&&`는 두 기간이 겹치는지 묻는 연산자다. 앞 절에서 배운 식 인덱스를 기간에 건 것이다. 답은 그대로 375이고, 읽은 인덱스 페이지는 128개에서 7개로 줄었다. `machine_id`를 물어도 이번에는 이 인덱스로 찾아 테이블의 페이지를 5개만 더 읽는다. 대여 기록은 해마다 쌓이므로 이 차이도 해마다 벌어진다.

[10장](/study/database/10-constraints)에서 온실을 겹쳐 빌려주지 못하게 막던 `WITHOUT OVERLAPS`도 [속에 GiST를 둔다](https://www.postgresql.org/docs/18/sql-createtable.html). 새 행이 들어올 때마다 겹치는 기간이 있는지 찾아보아야 하기 때문이다. 지도에서 어느 구역 안의 농장을 찾는 일도 겹치는지를 묻는 일이라 같은 모양으로 푼다. MySQL에는 기간에 거는 인덱스는 없지만 지도의 좌표에 거는 [SPATIAL 인덱스](https://dev.mysql.com/doc/refman/8.4/en/creating-spatial-indexes.html)는 있다.

### 차례대로 쌓인 테이블: BRIN

쪽지를 다 치우고 나니 소라가 혼자 품고 있던 걱정이 하나 남았다. 주문 100만 건의 `ordered_at`에 인덱스를 만들면 21MB다. 주문이 백 배로 늘면 2GB가 된다. 날짜로 찾는 일은 하루치를 통째로 셀 때뿐인데 그만한 자리를 내주어야 할까?

주문은 들어온 차례대로 쌓인다. 테이블의 앞쪽 페이지에는 이른 주문이, 뒤쪽 페이지에는 늦은 주문이 있다. **BRIN**(Block Range Index)은 이 성질에 기댄다. 이어진 페이지 128개를 한 묶음으로 보고, 묶음마다 가장 이른 시각과 가장 늦은 시각만 적는다.

```sql
CREATE INDEX idx_ordered_brin ON orders USING brin (ordered_at);
```

![페이지 128개씩 묶은 주문 테이블의 묶음 58개 가운데 12월 8일이 들 수 있는 마지막 두 묶음만 읽는 모습](/images/study-database/38-brin-light.png)
![페이지 128개씩 묶은 주문 테이블의 묶음 58개 가운데 12월 8일이 들 수 있는 마지막 두 묶음만 읽는 모습](/images/study-database/38-brin-dark.png)

2026년 12월 8일의 주문을 센다고 하자. 그날은 칠한 두 묶음에만 있을 수 있으니 나머지 56묶음은 읽지 않고 버린다. 남은 두 묶음에서는 행을 하나씩 확인한다. 그렇게 그날의 1,393건을 세는 일을 세 가지로 재 보았다.

| 재 본 것 | 인덱스 없이 | BRIN | B+Tree |
|---|---:|---:|---:|
| 인덱스의 크기 | 없음 | 24KB | 21MB |
| 읽은 페이지 | 7,418 | 255 | 7 |
| 걸린 시간(밀리초) | 53 | 1.8 | 0.1 |

빠르기로는 B+Tree를 따라가지 못한다. 하지만 900분의 1 크기로 읽을 양을 29분의 1로 줄였다. 하루치를 통째로 세는 일이라면 이것으로 충분하다.

아무 컬럼에나 듣는 것은 아니다. `member_id`에 BRIN을 걸어 보니 한 묶음도 버리지 못했다. 회원 번호는 주문이 들어온 차례와 상관이 없어서, 묶음마다 1번 언저리부터 30만 번 언저리까지 골고루 들어 있었다. 적은 시각이나 차례로 매긴 번호처럼 값의 순서와 쌓인 순서가 맞는 컬럼에만 쓴다. MySQL에는 BRIN이 없다. 시각으로 토막을 내 두고 필요한 토막만 읽는 [파티션](/study/database/56-partitioning)이 비슷한 일을 한다.

### 무엇을 고를까

쪽지마다 다른 답이 나왔지만 고르는 방법은 한결같았다. 조건이 무엇을 묻는지 먼저 본다.

| 묻는 것 | MySQL | PostgreSQL |
|---|---|---|
| 같은가(긴 글자) | B+Tree 그대로 | 해시 |
| 이 말이 들어 있나 | `FULLTEXT`와 ngram | GIN과 `pg_trgm` |
| 배열에 이 값이 있나 | 다중 값 인덱스 | GIN |
| 셈한 값이 같은가 | 함수 기반 인덱스 | 식 인덱스 |
| 몇 안 되는 행 가운데서 | 없음 | 부분 인덱스 |
| 기간이 겹치나 | 없음 | GiST |
| 차례로 쌓인 것의 어디쯤 | 파티션(56장) | BRIN |

이 표를 펴기 전에 할 일이 있다. 조건을 고쳐서 B+Tree로 풀 수 있는지 보는 것이다. 날짜를 함수로 감싼 조건은 범위로 바꾸면 되고, 앞부분을 알고 있으면 `LIKE '진딧물%'`로 충분하다. B+Tree 하나는 여러 쿼리가 나눠 쓰지만, 이 장의 인덱스는 대개 물음 하나에만 듣는다. 하나 늘 때마다 쓰기가 느려지는 것은 어느 모양이든 같다.

뒤의 장은 이 인덱스들이 없는 상태에서 시작한다. 회원과 주문에 만든 것은 MySQL에서 `DROP INDEX idx_name_joined ON member`로, PostgreSQL에서 `DROP INDEX idx_email_lower, idx_paid, idx_ordered_brin`으로 지우고 넘어간다. 새로 만든 테이블은 두어도 된다.

::: tip 핵심 정리
- B+Tree는 순서로 답할 수 있는 물음에 쓴다. 들어 있는가, 겹치는가를 물으면 다른 모양이 필요하다.
- 해시 인덱스는 긴 글자를 짧은 수로 바꿔 적어 작다. 같은지만 답하고, InnoDB에서는 `USING HASH`라고 적어도 B+Tree가 된다.
- 전문 검색, 다중 값 인덱스, GIN은 한 칸의 값을 풀어 낱말이나 원소마다 행을 적는다. 한글은 기본 파서가 아니라 ngram으로 자른다.
- 셈한 값으로 찾으면 그 식에 인덱스를 걸고 쿼리에도 같은 식을 적는다. 보는 행이 정해져 있으면 부분 인덱스로 그 행만 담는다.
- GiST는 겹치는 기간을, BRIN은 차례대로 쌓인 아주 큰 테이블의 구간을 찾는다. 값이 뒤섞여 쌓인 컬럼에는 BRIN이 듣지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
상담 다섯 건이 든 테이블에 `CREATE FULLTEXT INDEX idx_word ON consult (question);`으로 기본 파서의 인덱스를 만들었다. `MATCH(question) AGAINST('토마토')`로 찾으면 몇 건이 나오는가?

- 토마토 잎이 노래져요
- 토마토가 갈라져요
- 방울토마토는 언제 심나요
- 고추, 토마토, 오이 모종 있나요
- 토마토에 물은 얼마나 주나요

답: 2 | 2건 | 두 건 | 둘

기본 파서는 빈칸과 문장 부호에서만 자른다. "토마토"가 홀로 선 첫째와 넷째 글만 걸린다. 나머지 셋에는 "토마토가", "방울토마토는", "토마토에"라는 다른 낱말이 적혀 있다.

`WITH PARSER ngram`으로 만들고 `IN BOOLEAN MODE`로 찾으면 다섯 건이 모두 나온다. "토마", "마토"가 나란히 든 글을 찾기 때문이다.
:::

::: quiz 확인
PostgreSQL에 `CREATE INDEX idx_paid ON orders (ordered_at) WHERE status = 'paid';`로 부분 인덱스를 만들었다. 다음 가운데 이 인덱스로 답할 수 있는 조건은?

1. `WHERE ordered_at >= '2026-12-18'`
2. `WHERE status IN ('paid', 'shipping') AND ordered_at >= '2026-12-18'`
3. `WHERE status = 'paid' AND ordered_at >= '2026-12-18'`
4. `WHERE status <> 'done' AND ordered_at >= '2026-12-18'`

답: 3

이 인덱스에는 `paid`인 주문만 적혀 있다. 그러니 `paid`가 아닌 행을 하나라도 돌려줄 수 있는 조건에는 쓰지 못한다. 3번만 `paid`인 행으로 끝난다.

1번은 상태를 묻지 않으니 완료된 주문도 답에 들어야 한다. 2번은 배송 중인 주문을, 4번은 배송 중이거나 취소된 주문을 빠뜨리게 된다.
:::

::: quiz 확인
하우스마다 1분에 한 번씩 온도를 적는 PostgreSQL 테이블이 3억 행으로 자랐다. 행은 늘 뒤에 붙고 고치거나 지우지 않는다. 쿼리는 어느 하루의 기록을 통째로 읽어 평균을 내는 것 하나이고, 디스크에 남은 자리가 얼마 없다. 알맞은 인덱스는?

1. 온도에 거는 BRIN
2. 적은 시각에 거는 해시 인덱스
3. 하우스 번호에 거는 BRIN
4. 적은 시각에 거는 BRIN

답: 4

적은 시각은 쌓인 순서와 같으므로 페이지 묶음마다 시각이 좁은 구간에 모여 있다. BRIN은 묶음마다 처음과 끝만 적어 아주 작고, 그날이 들 수 없는 묶음을 모두 버린다.

2번의 해시는 같은 시각인지만 답할 수 있어 하루라는 구간을 묻지 못한다. 1번과 3번은 값이 쌓인 순서와 맞지 않는다. 모든 하우스가 1분마다 함께 적으니 어느 묶음에나 모든 하우스 번호가 들어 있다.
:::

## 다음 챕터

낱말로 찾는 인덱스는 "노래져요"와 "누렇게 떠요"가 같은 말인 줄 모른다. [뜻이 비슷한 것 찾기: 벡터 검색](/study/database/39-vector-search)에서는 글을 숫자의 줄로 바꿔 뜻이 가까운 상담을 찾는다.
