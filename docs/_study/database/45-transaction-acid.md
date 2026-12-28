---
title: "트랜잭션: 다 되거나, 하나도 안 되거나"
description: "적립금 5,000원을 보내다 끊기자 돈이 사라졌다. 두 문장을 트랜잭션으로 묶어 다시 보내고, ACID의 네 약속과 자동 커밋, 오류가 난 뒤에 남는 것, 앱에서 트랜잭션을 여닫을 자리를 배운다."
date: 2026-12-24
tags: [데이터베이스, 트랜잭션, ACID]
prev: /study/database/44-query-tuning
next: /study/database/46-log-recovery
---

# 트랜잭션: 다 되거나, 하나도 안 되거나

## 면접 질문

::: details Q1. (기본) 트랜잭션이란 무엇이고 왜 필요한가?
여러 문장을 묶어 모두 확정하거나 모두 없던 일로 만드는 단위다. 적립금 5,000원을 보내는 일은 한쪽에서 빼는 `UPDATE`와 다른 쪽에 더하는 `UPDATE`로 이뤄진다. 그 사이에 앱이 멈추면 뺀 것만 남아 돈이 사라진다. 한 트랜잭션으로 묶으면 `COMMIT`하기 전에 끊긴 일을 데이터베이스가 모두 되돌리므로, 반만 된 모습이 남지 않는다.
:::

::: details Q2. (기본) ACID의 네 가지는 저마다 무엇을 약속하는가?
원자성은 묶은 일이 모두 되거나 하나도 안 된다는 약속이고, 일관성은 트랜잭션의 앞뒤로 정해 둔 규칙이 깨지지 않는다는 약속이다. 격리성은 함께 도는 트랜잭션이 서로를 방해하지 않게 하고, 지속성은 커밋했다고 답한 것이 서버가 꺼져도 남게 한다.

일관성만은 데이터베이스 혼자 지키지 못한다. 적립금이 0보다 작아지지 않게 하는 규칙은 CHECK로 걸 수 있다. 하지만 뺀 만큼 더했는지는 앱이 알맞은 문장을 함께 묶어야 지켜진다.
:::

::: details Q3. (기본) 자동 커밋이란 무엇이고, 여러 문장을 묶으려면 어떻게 하는가?
트랜잭션을 열지 않고 보낸 문장을 하나짜리 트랜잭션으로 보고, 끝나는 대로 커밋하는 방식이다. MySQL도 PostgreSQL도 이것이 기본이라, 문장을 보낸 뒤에 `ROLLBACK`을 쳐도 돌아오지 않는다. 묶으려면 `START TRANSACTION`으로 열고 `COMMIT`으로 닫는다. 앱에서는 연결의 자동 커밋을 끄는데, Spring의 `@Transactional`이 이 일을 대신한다.
:::

::: details Q4. (심화) 트랜잭션 안의 문장 하나가 오류를 냈다. 앞에서 한 일은 어떻게 되는가?
DBMS마다 다르다. MySQL은 대개 틀린 문장만 취소하고 트랜잭션을 열어 둔다. 앱이 오류를 넘기고 `COMMIT`을 보내면 나머지가 그대로 확정된다. PostgreSQL은 트랜잭션 전체를 실패로 보고 뒤에 온 문장을 모두 거절하며, `COMMIT`을 보내도 되돌린다. 오류를 받으면 언제나 `ROLLBACK`을 보내도록 짜 두면 어느 쪽에서도 안전하다.
:::

::: details Q5. (심화) `@Transactional`을 붙였는데 예외가 나도 되돌아가지 않는다. 무엇부터 보겠는가?
셋을 차례로 본다. 첫째, 빠져나온 것이 체크 예외인지 본다. 기본 설정에서는 `RuntimeException`과 `Error`에만 롤백하고 체크 예외에는 커밋한다. 둘째, 메서드 안에서 예외를 잡아 삼켰는지 본다. 밖으로 나오지 않은 예외를 Spring은 알지 못한다. 셋째, 같은 클래스의 다른 메서드에서 불렀는지 본다. 그러면 트랜잭션을 여는 프록시를 거치지 않아 문장마다 따로 커밋된다.
:::

::: details Q6. (심화) 트랜잭션 안에서 문자 발송이나 결제 API를 부르면 무엇이 문제인가?
답을 기다리는 동안 고친 행의 락과 연결을 쥐고 있어서, 같은 행을 고치려는 요청이 줄줄이 기다린다. 더 큰 문제는 되돌릴 수 없다는 것이다. 문자를 보낸 뒤에 롤백되면 하지도 않은 일을 알린 셈이 된다. 그래서 데이터베이스의 일을 먼저 커밋하고 바깥일을 한다. 결제처럼 결과를 받아 적어야 하는 일은 앞뒤로 짧은 트랜잭션 둘로 나눈다.
:::

::: info 학습 목표
- 함께 되거나 함께 안 되어야 하는 문장들을 찾아 트랜잭션으로 묶을 수 있다.
- ACID의 네 약속을, 깨졌을 때 생기는 일로 설명할 수 있다.
- 트랜잭션 안에서 오류가 났을 때 MySQL과 PostgreSQL에 무엇이 남는지 비교할 수 있다.
- 앱에서 트랜잭션을 열고 닫을 자리를 고르고 그 까닭을 설명할 수 있다.
:::

::: tip 시작하기 전에
`BEGIN`으로 열고 `ROLLBACK`으로 무르는 법은 [15장](/study/database/15-dml)에, CHECK와 외래 키로 규칙을 거는 법은 [10장](/study/database/10-constraints)에 있다.
:::

회원이 늘자 모종 가게는 적립금을 만들었다. 모종을 사면 조금씩 쌓이고, 다른 농장에 선물할 수도 있다. 적립금을 연 지 사흘째 되던 날 민지가 전화를 걸어 왔다. 초록영농조합에 5,000원을 보냈는데, 자기 적립금만 줄고 저쪽은 받은 것이 없다는 것이다.

소라가 들여다보니 정말 그랬다. 50,000원이던 민지네 농장은 45,000원이 되었고 초록영농조합은 20,000원 그대로였다. 둘을 더하면 70,000원이어야 하는데 65,000원뿐이다. 앱의 기록을 뒤진 개발자가 까닭을 찾았다. 민지가 보내기 단추를 누른 바로 그때, 고친 앱을 올리느라 앱 서버를 껐다 켰다는 것이다.

## 1. 적립금을 옮기다 끊기면

그날의 일을 연습용 데이터베이스 `practice`에서 되풀이해 보자. 먼저 적립금을 담을 테이블을 만든다. 적립금이 0보다 작아질 수 없다는 규칙을 걸고, 없는 회원의 적립금이 생기지 않게 외래 키도 건다.

```sql
CREATE TABLE point_account (
  member_id INT PRIMARY KEY,
  balance   INT NOT NULL,
  CONSTRAINT balance_not_negative CHECK (balance >= 0),
  FOREIGN KEY (member_id) REFERENCES member (id)
);

INSERT INTO point_account (member_id, balance)
VALUES (1042, 50000), (1043, 20000);
```

1042번이 민지네 농장, 1043번이 초록영농조합이다. 5,000원을 보내는 일은 문장 둘로 이뤄진다. 보내는 쪽에서 5,000원을 빼고, 받는 쪽에 5,000원을 더한다. 그날 앱은 첫 문장을 보내고 둘째 문장을 보내기 전에 꺼졌다. 첫 문장만 보내고 `exit`로 대화창을 닫으면 똑같은 일이 된다.

```sql
UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042;
```

다시 접속해서 두 농장의 적립금을 본다.

```sql
SELECT member_id, balance
FROM point_account
ORDER BY member_id;
```

| member_id | balance |
|---:|---:|
| 1042 | 45000 |
| 1043 | 20000 |

민지가 본 그대로다. 문장이 틀린 것은 아니다. 첫 문장은 하라는 대로 5,000원을 뺐고, 둘째 문장은 아예 도착하지 않았다. 탈은 두 문장 사이의 틈에서 났는데, 이 틈은 없앨 수가 없다. 앱이 멀쩡해도 네트워크가 끊길 수 있고, 데이터베이스가 도는 기계의 전원이 나갈 수도 있다.

틈을 없애지 못한다면 끊겼을 때 어떻게 할지를 미리 말해 두면 된다. 둘째 문장까지 마쳤으면 둘 다 남기고, 그 전에 끊겼으면 첫 문장도 없던 일로 해 달라는 것이다. 이렇게 모두 되거나 하나도 안 된 것으로 만들려고 묶은 단위가 **트랜잭션**(transaction)이다. 정보처리기사에서는 하나의 논리적 기능을 수행하는 작업의 단위라고 풀이한다. 논리적이라는 말은 문장의 수가 아니라 일의 뜻으로 묶는다는 것이다. 데이터베이스에는 문장 둘이지만 민지에게는 선물 한 번이다.

![5,000원을 보내다 끊겼을 때, 따로 보낸 문장은 하나만 남고 트랜잭션으로 묶은 문장은 처음으로 돌아간 모습](/images/study-database/45-cut-transfer-light.png)
![5,000원을 보내다 끊겼을 때, 따로 보낸 문장은 하나만 남고 트랜잭션으로 묶은 문장은 처음으로 돌아간 모습](/images/study-database/45-cut-transfer-dark.png)

위에서는 첫 문장이 끝나자마자 확정되었다. `COMMIT`이라고 적은 사람이 없는데도 그런 까닭은 4절에서 본다. 아래에서는 `START TRANSACTION`으로 연 묶음이 `COMMIT`에 닿지 못했으므로, 끊기면서 첫 문장까지 되돌아갔다. 정말 그런지는 3절에서 직접 끊어 보기로 하고, 사라진 5,000원부터 채워 놓는다.

```sql
UPDATE point_account
SET balance = 50000
WHERE member_id = 1042;
```

## 2. 네 가지 약속

트랜잭션을 열면 데이터베이스는 네 가지를 약속한다. 영어 이름의 머리글자를 모아 **ACID**라고 부른다. 뜻풀이만 읽으면 다 비슷하게 들리니, 하나씩 깨졌을 때 민지의 선물에 무슨 일이 생기는지를 보자.

### 반만 되는 일은 없다

첫째는 **원자성**(Atomicity)이다. 원자는 더 쪼갤 수 없는 것이라는 뜻이고, 여기서 쪼개지지 않는 것은 묶음이다. 이 약속이 깨지면 1절의 일이 벌어진다. 왜 끊겼는지는 가리지 않는다. 앱이 꺼졌든, 전원이 나갔든, 마음이 바뀌어 `ROLLBACK`을 보냈든 묶음은 통째로 없던 일이 된다.

### 규칙이 깨지지 않는다

둘째는 **일관성**(Consistency)이다. 트랜잭션의 앞뒤로 정해 둔 규칙이 깨지지 않는다는 약속이다. 적립금에는 규칙이 둘 있다. 0보다 작아지지 않아야 하고, 선물을 보내기 전과 보낸 뒤에 두 농장의 합이 같아야 한다. 앞의 규칙은 테이블에 적어 두었으니, 가진 것보다 많이 보내려 하면 데이터베이스가 막는다.

```sql
UPDATE point_account
SET balance = balance - 60000
WHERE member_id = 1042;
```

```text
ERROR 3819 (HY000): Check constraint 'balance_not_negative' is violated.
```

뒤의 규칙은 데이터베이스가 모른다. 5,000원을 빼고 500원만 더하는 코드를 보내도 두말없이 커밋한다. 그러니 일관성은 나눠 지키는 약속이다. 데이터베이스는 알려 준 규칙을 지키고, 알려 줄 수 없는 규칙은 앱이 알맞은 문장을 한 묶음에 넣어 지킨다.

CHECK로 적어 둔 앞의 규칙은 문장마다 그 자리에서 살핀다. 합에 대한 뒤의 규칙은 묶음의 앞과 뒤에서만 맞으면 된다. 빼고 나서 더하기 전까지 두 농장의 합은 잠깐 65,000원이 되지만, 끝나면 70,000원으로 돌아온다. 곤란한 것은 그 잠깐을 남이 볼 때다.

### 서로 끼어들지 않는다

하필 그 순간에 장부를 적는 프로그램이 두 농장의 적립금을 더했다고 하자. 장부에는 65,000원이라고 남는다. 이런 일을 막는 셋째 약속이 **격리성**(Isolation)이다. 함께 도는 트랜잭션이 서로를 방해하지 않게 하겠다는 것이다. 선물이 커밋되기 전에 다른 창에서 적립금을 읽으면 아직 50,000원과 20,000원이 보인다.

이 약속은 얼마나 지킬지를 고르게 되어 있다. 빈틈없이 지키려면 트랜잭션을 한 번에 하나씩 돌려야 하는데, 그러면 손님들이 줄을 서야 하기 때문이다. [47장](/study/database/47-isolation-levels)부터 51장까지가 이 약속의 이야기다.

### 됐다고 했으면 남는다

넷째는 **지속성**(Durability)이다. 커밋했다고 답한 것은 그 뒤에 서버가 꺼져도 남는다. 깨지면 민지의 화면에는 보냈다고 떴는데, 서버를 다시 켜니 보낸 적이 없는 일이 된다. 전원이 나가면 메모리에 있던 것은 모두 사라지는데 어떻게 이 약속을 지킬까? 답은 [46장](/study/database/46-log-recovery)에서 서버를 정말로 꺼 보며 찾는다.

어느 약속이 깨졌는지는 벌어진 일을 보면 가려낼 수 있다.

| 약속 | 깨지면 생기는 일 | 이어서 배우는 곳 |
|---|---|---|
| 원자성 | 빠지기만 하고 들어오지 않는다 | 46장 |
| 일관성 | 적립금이 0보다 작아진다 | 10장 |
| 격리성 | 장부에 65,000원이 적힌다 | 47~51장 |
| 지속성 | 보냈다던 선물이 사라진다 | 46장 |

정보처리기사에서는 격리성을 독립성, 지속성을 영속성이라고도 적는다.

## 3. COMMIT, ROLLBACK, SAVEPOINT

이제 선물을 묶어서 보낸다. 먼저 1절과 같은 자리에서 끊어 보자. `START TRANSACTION`으로 열고, 첫 문장만 보낸 다음 적립금을 읽는다.

```sql
START TRANSACTION;

UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042;

SELECT member_id, balance
FROM point_account
ORDER BY member_id;
```

| member_id | balance |
|---:|---:|
| 1042 | 45000 |
| 1043 | 20000 |

묶음 안에서는 내가 고친 값이 보인다. 여기서 `exit`로 창을 닫았다가 다시 접속한다.

```sql
SELECT member_id, balance
FROM point_account
ORDER BY member_id;
```

| member_id | balance |
|---:|---:|
| 1042 | 50000 |
| 1043 | 20000 |

되돌리라고 한 적이 없는데 처음 값이 나왔다. `COMMIT`을 받지 못한 채 연결이 끊기자 데이터베이스가 스스로 없던 일로 돌린 것이다. 그날의 앱도 이렇게 보냈다면 민지는 단추를 한 번 더 누르기만 하면 됐다. 다만 `COMMIT`을 보내고 답을 받기 전에 끊겼다면 됐는지 안 됐는지 앱도 모른다. 그때 다시 눌러도 두 번 나가지 않게 하는 방법은 [64장](/study/database/64-distributed-transaction)에 있다.

끊기지 않으면 둘째 문장까지 보내고 `COMMIT`으로 닫는다.

```sql
START TRANSACTION;

UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042;

UPDATE point_account
SET balance = balance + 5000
WHERE member_id = 1043;

COMMIT;

SELECT member_id, balance
FROM point_account
ORDER BY member_id;
```

| member_id | balance |
|---:|---:|
| 1042 | 45000 |
| 1043 | 25000 |

5,000원이 옮겨 갔고 합은 70,000원 그대로다. `COMMIT` 자리에 `ROLLBACK`을 적었다면 둘 다 물러졌을 것이다. 커밋한 다음에는 그럴 수 없다. 선물을 잘못 보냈다면 반대로 5,000원을 보내는 트랜잭션을 새로 만들어야 한다. 지워 버린 주문처럼 되돌릴 값을 모르는 일이라면 백업에서 되살린다([58장](/study/database/58-restore-pitr)). 이번에는 초록영농조합이 돌려보낸 것으로 하고 처음 값으로 돌아간다.

```sql
START TRANSACTION;

UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1043;

UPDATE point_account
SET balance = balance + 5000
WHERE member_id = 1042;

COMMIT;
```

### 일부만 되돌리기

민지네 농장이 이번에는 두 곳에 5,000원씩 보내기로 했다. 초록영농조합과 들꽃마을(1045번)이다. 그런데 들꽃마을은 아직 모종을 산 적이 없어서 `point_account`에 행이 없다. 보낼 수 없는 한 곳 때문에 초록영농조합의 몫까지 물러야 할까?

트랜잭션 안에 돌아올 자리를 표시해 두면 그러지 않아도 된다. 이 표시가 **저장점**(savepoint)이다. 초록영농조합에 보낸 다음 저장점을 찍고, 들꽃마을에 보내다 안 되면 거기까지만 되돌린다.

```sql
START TRANSACTION;

UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042;

UPDATE point_account
SET balance = balance + 5000
WHERE member_id = 1043;

SAVEPOINT before_wildflower;

UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042;

UPDATE point_account
SET balance = balance + 5000
WHERE member_id = 1045;

ROLLBACK TO SAVEPOINT before_wildflower;

COMMIT;

SELECT member_id, balance
FROM point_account
ORDER BY member_id;
```

| member_id | balance |
|---:|---:|
| 1042 | 45000 |
| 1043 | 25000 |

![저장점을 찍은 뒤 들꽃마을에 보낸 5,000원만 되돌리고 초록영농조합에 보낸 것은 커밋하는 흐름과 단계마다의 적립금](/images/study-database/45-savepoint-light.png)
![저장점을 찍은 뒤 들꽃마을에 보낸 5,000원만 되돌리고 초록영농조합에 보낸 것은 커밋하는 흐름과 단계마다의 적립금](/images/study-database/45-savepoint-dark.png)

40,000원까지 줄었던 민지네 농장이 저장점으로 돌아가면서 45,000원이 되었다. `ROLLBACK TO SAVEPOINT`는 이름과 달리 [트랜잭션을 끝내지 않는다](https://dev.mysql.com/doc/refman/8.4/en/savepoint.html). 그래서 마지막에 `COMMIT`을 따로 보내야 초록영농조합의 몫이 확정된다.

### 오류가 없다고 된 것은 아니다

들꽃마을에 5,000원을 더하는 문장은 무엇이라고 답했을까? 오류가 아니다. `Query OK, 0 rows affected`다. 1045번 행이 없으니 고칠 것도 없었다는 말이고, PostgreSQL도 `UPDATE 0`이라고만 답한다.

이 답을 흘려 넘기고 커밋하면, 트랜잭션으로 묶고도 5,000원을 잃는다. 데이터베이스는 받은 문장을 모두 처리했으니 약속을 어긴 것이 아니다. 문장이 뜻한 일을 했는지는 앱만 안다. 그래서 앱은 고친 행이 정말 하나인지 확인하고, 아니면 되돌린다.

## 4. 켜져 있는 줄 몰랐던 자동 커밋

`COMMIT`을 적지 않았는데도 1절의 첫 문장은 확정되었다. 트랜잭션을 열지 않고 보낸 문장은 그 문장 하나로 된 트랜잭션으로 다뤄지고, [끝나는 대로 저절로 커밋되기](https://dev.mysql.com/doc/refman/8.4/en/commit.html) 때문이다. 이것을 **자동 커밋**(autocommit)이라고 한다. 15장에서 `BEGIN` 없이 보낸 문장이 하나하나 저절로 확정된다고 한 것이 이 일이다. `SELECT @@autocommit;`을 보내면 켜져 있다는 뜻으로 1이 나온다.

덕분에 문장 하나는 따로 묶지 않아도 원자적이다. 천 행을 고치는 `UPDATE`가 도중에 끊겨도 오백 행만 고쳐진 채 남지는 않는다. 지켜지지 않는 것은 문장과 문장 사이다.

이것을 모르면 두 방향으로 당한다. 켜진 줄 모르는 사람은 무를 수 있다고 믿고 고친다.

```sql
UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042;

ROLLBACK;

SELECT balance
FROM point_account
WHERE member_id = 1042;
```

답은 40000이다. `ROLLBACK`이 왔을 때는 이미 커밋된 뒤라 되돌릴 것이 없었다. 그런데도 MySQL은 `Query OK`라고 답하니 된 줄 알기 쉽다. PostgreSQL은 열린 트랜잭션이 없다고 경고해 준다.

꺼진 줄 모르는 사람은 고친 것을 잃는다. 파이썬의 데이터베이스 드라이버는 자동 커밋을 [끈 채로 시작하기로 정해져 있다](https://peps.python.org/pep-0249/#commit). `UPDATE`를 보내 한 행이 바뀌었다는 답까지 받은 다음 `commit()`을 부르지 않고 연결을 닫게 해 보니, 적립금은 그대로였다. 분명히 고쳤는데 다른 창에서는 옛 값이 보인다면 이것부터 살핀다. 자바의 JDBC는 반대로 [켠 채로 시작한다](https://docs.oracle.com/en/java/javase/21/docs/api/java.sql/java/sql/Connection.html).

### @Transactional이 하는 일

그래서 자바로 짠 앱이 두 문장을 묶으려면 연결의 자동 커밋을 끄고, 다 보낸 뒤에 `commit()`을, 탈이 나면 `rollback()`을 불러야 한다. 묶을 때마다 같은 코드를 적게 되니 Spring은 이것을 표시 하나로 줄였다.

```java
@Transactional
public void send(long fromId, long toId, int amount) {
    pointRepository.add(fromId, -amount);
    pointRepository.add(toId, amount);
}
```

이 메서드를 부르는 동안 연결에 무엇이 오가는지 받아 적어 보았다.

```text
setAutoCommit(false)
UPDATE point_account SET balance = balance + ? WHERE member_id = ?
UPDATE point_account SET balance = balance + ? WHERE member_id = ?
commit()
setAutoCommit(true)
```

들어갈 때 자동 커밋을 끄고, 무사히 나오면 커밋한다. 그러면 도중에 예외가 났을 때는 어떨까? 적립금을 50,000원과 20,000원으로 돌려 놓고, 첫 문장을 보낸 뒤에 일부러 예외를 던져 보았다. 예외가 어떤 모습이냐에 따라 끝이 갈렸다.

| 예외의 모습 | 마지막에 부른 것 | 남은 적립금 |
|---|---|---|
| `RuntimeException`이 나왔다 | `rollback()` | 50,000원과 20,000원 |
| 체크 예외가 나왔다 | `commit()` | 45,000원과 20,000원 |
| 안에서 잡아 삼켰다 | `commit()` | 45,000원과 20,000원 |

체크 예외는 `IOException`처럼 잡거나 던진다고 코드에 꼭 적어야 하는 예외다. Spring은 [여기에는 롤백하지 않는 것을 기본으로](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/rolling-back.html) 삼는다. 이때도 되돌리려면 `@Transactional(rollbackFor = Exception.class)`라고 적는다. 메서드 안에서 잡아 삼킨 예외는 Spring이 알 길이 없다.

표시를 붙였는데 트랜잭션이 아예 열리지 않기도 한다. Spring은 이 객체 앞에 **프록시**(proxy)라는 객체를 세워 두고, 부탁을 먼저 받은 프록시가 자동 커밋을 끄고 켠다. 그런데 같은 클래스의 다른 메서드에서 `send()`를 부르면 옆에 있는 제 메서드를 바로 부르는 것이라 [프록시를 거치지 않는다](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html). 그렇게 불러 보니 `setAutoCommit(false)`도 `commit()`도 없이 문장 둘만 나갔다. 1절의 앱으로 돌아간 셈이다.

## 5. 오류가 난 뒤의 트랜잭션

민지가 이번에는 6,000원을 보내려다 0을 하나 더 눌렀다. 가진 것은 50,000원인데 60,000원을 보내라고 했으니 첫 문장이 CHECK에 걸린다. 앱이 이 오류를 기록만 하고, 남은 문장과 `COMMIT`을 그대로 보냈다면 무엇이 남을까? 적립금을 처음 값으로 돌려 놓고 두 DBMS에서 해 본다.

```sql
UPDATE point_account
SET balance = CASE member_id WHEN 1042 THEN 50000 ELSE 20000 END;
```

::: tabs

@tab MySQL
```text
mysql> START TRANSACTION;
mysql> UPDATE point_account SET balance = balance - 60000 WHERE member_id = 1042;
ERROR 3819 (HY000): Check constraint 'balance_not_negative' is violated.
mysql> UPDATE point_account SET balance = balance + 60000 WHERE member_id = 1043;
Query OK, 1 row affected
mysql> COMMIT;
Query OK, 0 rows affected
```

@tab PostgreSQL
```text
practice=# BEGIN;
BEGIN
practice=*# UPDATE point_account SET balance = balance - 60000 WHERE member_id = 1042;
ERROR:  new row for relation "point_account" violates check constraint "balance_not_negative"
practice=!# UPDATE point_account SET balance = balance + 60000 WHERE member_id = 1043;
ERROR:  current transaction is aborted, commands ignored until end of transaction block
practice=!# COMMIT;
ROLLBACK
```

:::

MySQL에서는 없던 돈이 생겼다. 민지네 농장은 50,000원 그대로인데 초록영농조합이 80,000원이 되어, 합이 130,000원으로 불었다. MySQL은 틀린 문장만 취소하고 트랜잭션을 이어 간다. 그만둘지 말지를 앱에 맡기는 것이다. 그러니 오류를 받은 앱은 남은 문장을 보내지 말고 `ROLLBACK`을 보내야 한다. [모든 오류가 이렇지는 않아서](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html), [50장](/study/database/50-deadlock)의 데드락은 트랜잭션을 통째로 되돌린다.

PostgreSQL에는 50,000원과 20,000원이 그대로 남았다. 문장 하나가 틀리면 트랜잭션 전체를 실패로 보고, 뒤에 온 문장은 들여다보지도 않고 거절한다. 마지막의 `COMMIT`에도 `ROLLBACK`이라고 답했다. 틀릴 수 있는 문장이 있는데 앞의 일은 살리고 싶다면, 그 문장 앞에 저장점을 찍어 두고 거기로 돌아간다.

실험을 마쳤으면 위의 `CASE` 문장을 한 번 더 보내 처음 값으로 돌려 둔다. 46장이 50,000원과 20,000원에서 이어진다.

### 다섯 가지 상태

PostgreSQL의 대화창을 다시 보면 `=#`이던 자리가 트랜잭션을 열자 `=*#`이 되고, 오류가 나자 `=!#`으로 바뀌었다. 트랜잭션이 지금 [어떤 상태인지](https://www.postgresql.org/docs/18/app-psql.html#APP-PSQL-PROMPTING) 보여 주는 표시다. 정보처리기사에서는 이 상태를 다섯으로 나눈다.

![활동에서 부분 완료를 거쳐 완료로 가는 길과, 오류가 나거나 꺼져서 실패를 거쳐 철회로 가는 길](/images/study-database/45-states-light.png)
![활동에서 부분 완료를 거쳐 완료로 가는 길과, 오류가 나거나 꺼져서 실패를 거쳐 철회로 가는 길](/images/study-database/45-states-dark.png)

문장을 실행하는 동안은 활동(Active)이다. 마지막 문장까지 마치고 `COMMIT`을 보내면 부분 완료(Partially Committed)가 된다. 할 일을 다 했는데도 부분이라고 하는 까닭은, 확정한 기록이 아직 디스크에 남지 않았기 때문이다. 기록이 남은 다음에야 완료(Committed)다. 도중에 오류가 나거나 기록이 남기 전에 서버가 꺼지면 실패(Failed)로 가고, 한 일을 모두 되돌리고 나면 철회(Aborted)가 된다.

방금 본 두 DBMS의 차이도 이 그림에서 짚을 수 있다. PostgreSQL은 오류가 나는 순간 실패로 옮겨 가서 철회 말고는 갈 곳이 없다. MySQL은 활동에 머문 채 앱의 결정을 기다린다.

## 6. 짧게, 알맞은 자리에서

적립금을 묶어 보내게 되자 개발자가 하나를 더 얹었다. 선물을 받은 농장에 문자를 보내는 일이다. 마침 `send()`에 `@Transactional`이 붙어 있으니, 그 안에 한 줄을 넣으면 문자까지 함께 묶일 것 같았다.

```java
@Transactional
public void send(long fromId, long toId, int amount) {
    pointRepository.add(fromId, -amount);
    pointRepository.add(toId, amount);
    smsClient.send(toId, amount);   // 문자 회사가 답하는 데 1초
}
```

얼마 뒤 공동 구매를 마친 농장 넷이 한꺼번에 초록영농조합으로 5,000원씩 보냈다. 이 일을 흉내 내, 문자를 트랜잭션 안에서 보낼 때와 커밋한 다음에 보낼 때를 재 보았다.

![문자를 트랜잭션 안에서 보내면 네 농장이 차례로 1초씩 기다리고, 커밋한 다음에 보내면 모두 1초에 끝나는 모습](/images/study-database/45-message-wait-light.png)
![문자를 트랜잭션 안에서 보내면 네 농장이 차례로 1초씩 기다리고, 커밋한 다음에 보내면 모두 1초에 끝나는 모습](/images/study-database/45-message-wait-dark.png)

네 선물은 모두 초록영농조합의 행을 고친다. 15장에서 보았듯 고친 행은 트랜잭션이 끝날 때까지 잠겨 있다. 앞의 선물이 문자를 보내는 1초 동안 다음 선물은 그 행을 기다릴 수밖에 없고, 넷째 농장은 4초가 걸렸다. 커밋한 다음에 문자를 보내자 행을 쥔 시간이 0.01초도 되지 않았고 넷 다 1초 만에 끝났다. 문자는 똑같이 느린데 남까지 세워 두지는 않게 된 것이다.

락만이 아니다. 트랜잭션은 열려 있는 동안 세 가지를 쥐고 있다. 15장에서 트랜잭션이 치르는 값이라고 한 것이 이것이고, 오래 열어 둘수록 커진다.

- 고친 행의 락: 같은 행을 고치려는 요청이 기다린다([49장](/study/database/49-locks)).
- 연결 하나: 앱이 돌려 쓰는 연결은 수가 정해져 있어서 다른 요청의 몫이 준다([54장](/study/database/54-connection-pool)).
- 고치기 전의 옛 행: 이 트랜잭션이 읽을지 몰라서 치우지 못하고 쌓아 둔다([48장](/study/database/48-mvcc)).

### 되돌릴 수 없는 일은 밖으로

느린 것보다 곤란한 점이 있다. 문자는 `ROLLBACK`되지 않는다. 문자를 보낸 다음에 커밋이 실패하면, 초록영농조합은 들어오지도 않은 5,000원을 받았다는 문자를 읽게 된다. 그러니 데이터베이스 밖에서 하는 일은 커밋한 다음에 한다.

```java
public void gift(long fromId, long toId, int amount) {
    pointService.send(fromId, toId, amount);   // 돌아오면 커밋까지 끝나 있다
    smsClient.send(toId, amount);
}
```

`send()`에서는 문자를 보내던 줄을 뺐다. `gift()`에는 `@Transactional`을 붙이지 않았고, 4절의 함정을 피하려고 `send()`와 다른 클래스에 두었다. 문자가 실패하면 문자만 다시 보내면 된다. 커밋된 뒤에만 불리는 이벤트로 나누는 방법도 있는데, 그렇게 고쳐 본 기록이 [SpringEvent에서 트랜잭션 범위 설정](/posts/spring/2025-10-22-eventhandler)에 있다.

카드 결제는 문자처럼 뒤로 미룰 수 없다. 결제가 되었는지를 알아야 주문을 받을지 정하기 때문이다. 이런 일은 트랜잭션을 앞뒤로 나눈다. 결제를 기다리는 주문을 적어 커밋하고, 결제를 부탁하고, 돌아온 결과를 새 트랜잭션으로 적는다. 그 사이에 앱이 멈추면 어떻게 마저 하는지는 [64장](/study/database/64-distributed-transaction)에서 다룬다.

사람을 기다리는 일도 밖에 둔다. 고치는 화면을 열 때 트랜잭션을 열고 저장 단추를 누를 때 닫게 하면, 점심을 먹으러 간 사람이 한 시간 동안 행을 쥐고 있게 된다. 이럴 때 쓰는 방법은 [52장](/study/database/52-stock-concurrency)에 있다.

### 어디까지 묶을까

그렇다고 잘게 쪼개기만 하면 1절로 돌아간다. 고를 때 물을 것은 하나다. 이 가운데 하나가 빠진 채로 남아도 말이 되는가? 빼기만 하고 더하지 않은 선물은 말이 되지 않으니 함께 묶는다. 문자가 가지 않은 선물은 아쉬워도 말이 되니 밖에 둔다. 주문이라면 재고를 빼고, 주문을 적고, 담은 상품을 적는 일이 한 묶음이다.

거꾸로 반만 되어도 말이 되는 일은 굳이 묶지 않는다. 오래된 기록 몇십만 행을 지우는 일이 그렇다. 15장에서 한 대로 1만 행씩 끊어 커밋하면 남을 오래 세워 두지 않는다.

::: tip 핵심 정리
- 트랜잭션은 여러 문장을 묶어 모두 되거나 하나도 안 된 것으로 만든다. `COMMIT`하기 전에 끊기면 데이터베이스가 스스로 되돌린다.
- 원자성은 반만 되는 일을, 일관성은 규칙이 깨지는 일을, 격리성은 서로 끼어드는 일을, 지속성은 커밋한 것이 사라지는 일을 막는다.
- 트랜잭션을 열지 않으면 문장마다 저절로 커밋된다. 그 뒤에 보낸 `ROLLBACK`은 아무것도 되돌리지 못한다.
- 문장 하나가 틀리면 MySQL은 그 문장만 취소하고 이어 가며, PostgreSQL은 전체를 실패로 본다. 앱은 오류를 받으면 롤백한다.
- 오류가 없어도 고친 행이 0일 수 있으니 바뀐 행의 수를 확인한다.
- 하나라도 빠지면 말이 안 되는 것끼리만 묶고, 문자나 결제 같은 바깥일은 트랜잭션 밖에서 한다.
:::

## 문제로 확인하기

::: quiz 확인
적립금은 민지네 농장(1042번)이 50,000원, 초록영농조합(1043번)이 20,000원이다. 자동 커밋이 켜진 창에서 다음을 차례로 돌리면 초록영농조합의 적립금은 몇 원이 되는가?

```sql
START TRANSACTION;
UPDATE point_account SET balance = balance - 3000 WHERE member_id = 1042;
UPDATE point_account SET balance = balance + 3000 WHERE member_id = 1043;
SAVEPOINT first_gift;
UPDATE point_account SET balance = balance - 2000 WHERE member_id = 1042;
UPDATE point_account SET balance = balance + 2000 WHERE member_id = 1043;
ROLLBACK TO SAVEPOINT first_gift;
COMMIT;

UPDATE point_account SET balance = balance + 1000 WHERE member_id = 1043;
ROLLBACK;
```

답: 24000 | 24,000 | 24000원 | 24,000원

저장점으로 돌아가면서 2,000원은 없던 일이 되고, 그 앞의 3,000원은 `COMMIT`으로 확정된다. 여기까지 23,000원이다.

마지막 1,000원은 트랜잭션이 끝난 다음에 보냈다. 묶음 밖의 문장이라 끝나는 대로 저절로 커밋되고, 뒤따른 `ROLLBACK`은 되돌릴 것이 없다. 그래서 24,000원이다.
:::

::: quiz 확인
주문을 받는 앱이 트랜잭션을 열고 `orders`에 주문을 한 행 넣었다. 이어서 재고를 빼는 `UPDATE`가 CHECK에 걸려 오류가 났는데, 앱은 오류를 기록만 하고 `COMMIT`을 보냈다. 넣은 주문은 어떻게 되는가?

1. MySQL에도 PostgreSQL에도 남는다
2. MySQL에는 남고 PostgreSQL에는 남지 않는다
3. MySQL에는 남지 않고 PostgreSQL에는 남는다
4. MySQL에도 PostgreSQL에도 남지 않는다

답: 2

MySQL은 틀린 `UPDATE`만 취소하고 트랜잭션을 열어 둔다. 그 상태에서 `COMMIT`을 받았으니 재고는 그대로인데 주문만 확정된다. PostgreSQL은 오류가 난 때부터 트랜잭션 전체를 실패로 보므로 `COMMIT`을 받아도 되돌린다.

4번처럼 되기를 바랐다면 오류를 받은 앱이 `ROLLBACK`을 보냈어야 한다. 데이터베이스가 알아서 해 주리라고 믿으면 DBMS를 바꿀 때 어긋난다.
:::

::: quiz 확인
주문 하나를 받을 때 앱이 하는 일은 넷이다. (가) 재고를 뺀다. (나) 주문을 적는다. (다) 담은 상품을 적는다. (라) 확인 메일을 보내고 2초쯤 답을 기다린다. 어떻게 묶는 것이 알맞은가?

1. (가)부터 (라)까지 한 트랜잭션으로 묶는다
2. 넷을 저마다 커밋하고 실패한 것만 다시 한다
3. (가)를 먼저 커밋하고 나머지 셋을 묶는다
4. (가), (나), (다)를 묶어 커밋하고 메일을 보낸다

답: 4

재고만 빠지고 주문이 없거나, 주문은 있는데 담은 상품이 없으면 말이 되지 않는다. 그래서 앞의 셋은 함께 되거나 함께 안 되어야 한다. 메일은 늦게 가도 주문이 틀어지지 않는다.

1번은 메일의 답을 기다리는 2초 동안 상품의 행을 쥐고 있어서 같은 상품을 사려는 손님이 모두 기다린다. 메일을 보낸 뒤에 롤백되면 있지도 않은 주문을 알린 셈이 되기도 한다. 2번과 3번은 도중에 끊기면 재고만 빠진 채 남는다.
:::

## 다음 챕터

[꺼져도 잃지 않는 법: 로그와 회복](/study/database/46-log-recovery)에서는 커밋하자마자 서버를 정말로 꺼 보고, 데이터베이스가 무엇을 보고 남길 것과 되돌릴 것을 가려내는지 따라간다.
