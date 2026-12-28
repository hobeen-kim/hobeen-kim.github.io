---
title: "N+1 쿼리 문제: 쿼리 1번이 N+1번이 되는 이유"
description: "ORM의 지연 로딩 때문에 쿼리 1번이 N+1번으로 불어나는 원리를 실제 SQL 로그로 확인하고, Fetch Join, @EntityGraph, Batch Size, DTO 조회로 푸는 방법과 그 함정을 익힌다."
date: 2026-04-14
tags: [DB최적화, N+1, JPA, ORM, fetchjoin]
prev: /study/db-optimization/02-index-not-used
next: /study/db-optimization/04-query-refactoring
---

# N+1 쿼리 문제: 쿼리 1번이 N+1번이 되는 이유

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) N+1 문제란 무엇인가?
목록을 가져오는 쿼리 1번 뒤에, 목록의 항목 N개마다 연관 데이터를 가져오는 쿼리가 1번씩 더 나가서 모두 N+1번의 쿼리가 실행되는 문제다. 게시글 10개를 조회한 뒤 화면에 작성자 이름을 찍으면, 글마다 `SELECT ... FROM members WHERE id = ?`가 한 번씩 나가 쿼리가 11번 실행된다.

쿼리 하나하나는 빠르다. 문제는 애플리케이션과 DB 사이를 N+1번 오간다는 점이다. 한 번 오가는 데 2ms가 걸리는 환경이라면 N이 100일 때 오가는 시간만 약 200ms다(예시). 데이터가 늘수록 N이 커지므로 응답이 선형으로 느려지고, 그동안 커넥션 풀의 커넥션도 붙잡고 있다. 개발 환경은 데이터가 적고 DB가 가까워 티가 안 나다가 운영에서 터지는 경우가 많다.

주로 JPA(Hibernate) 같은 ORM에서 지연 로딩된 연관 엔티티를 반복문에서 건드릴 때 생긴다. ORM 없이 반복문 안에서 쿼리를 직접 불러도 똑같이 생긴다.

면접 팁: "1번 + N번"이라는 정의에 "쿼리 수보다 왕복 횟수가 문제다"를 붙이고, SQL 로그로 직접 확인해 본 경험이 있으면 덧붙인다.
:::

::: details Q2. (기본) N+1은 왜 생기는가?
지연 로딩(LAZY) 때문이다. 지연 로딩은 엔티티를 조회할 때 연관 엔티티를 바로 가져오지 않고, 그 자리에 프록시(id만 아는 빈 껍데기 객체)를 넣어 두었다가 값을 실제로 꺼낼 때 SELECT를 보내는 방식이다.

`select p from Post p`로 글 10개를 가져오면 SQL도 `posts` 테이블만 읽는다. 각 글의 `author` 필드에는 프록시가 들어 있다. 반복문에서 `post.getAuthor().getName()`을 부르는 순간 그 프록시를 채우려고 `members`에 SELECT가 한 번 나간다. 글이 10개면 10번이다. JPQL(엔티티를 대상으로 쓰는 JPA의 조회 언어)은 쓴 그대로 SQL로 바뀌므로, 연관 엔티티를 함께 가져오라고 따로 적지 않으면 N+1이 된다.

참고로 영속성 컨텍스트(한 트랜잭션 동안 조회한 엔티티를 담아 두는 1차 캐시)에 이미 올라온 회원은 다시 조회하지 않는다. 그래서 N은 정확히는 "서로 다른 연관 엔티티의 수"다. 글 10개의 작성자가 모두 같은 사람이면 추가 쿼리는 1번뿐이다.
:::

::: details Q3. (기본) 즉시 로딩(EAGER)으로 바꾸면 N+1이 해결되는가?
해결되지 않는다. JPQL로 목록을 조회하면 N+1이 반복문에서가 아니라 조회하는 그 순간에 일어날 뿐이다.

JPQL `select p from Post p`는 쓴 그대로 `posts`만 읽는 SQL이 된다. 그런데 `author`가 EAGER라서 Hibernate는 결과를 돌려주기 전에 작성자를 반드시 채워야 한다. 그래서 글을 읽은 직후 작성자마다 SELECT를 한 번씩 더 보낸다. Hibernate 6.6.11로 실행해 보면 반복문이 없는데도 쿼리가 1 + 10번 나간다. 반면 `em.find()`로 한 건을 조회할 때는 EAGER 연관을 LEFT JOIN 한 번으로 가져온다. 그래서 "단건 조회는 괜찮은데 목록 조회가 느리다"는 일이 생긴다.

EAGER는 연관이 필요 없는 화면에서도 항상 함께 읽게 만들고, 연관이 꼬리를 물면 예상하지 못한 쿼리가 늘어난다. 그래서 실무에서는 연관을 모두 LAZY로 두고, 필요한 곳에서만 Fetch Join이나 @EntityGraph로 함께 가져온다. JPA 기본값이 `@ManyToOne`, `@OneToOne`은 EAGER이므로 `fetch = FetchType.LAZY`를 직접 적어야 한다.

면접 팁: "EAGER는 N+1을 없애는 게 아니라 시점을 앞당길 뿐이다"라고 한 문장으로 말한 뒤 이유를 붙인다.
:::

::: details Q4. (기본) N+1을 푸는 방법에는 무엇이 있고, 어떻게 다른가?
연관 데이터를 "처음 조회할 때 조인으로 함께" 가져오거나, "N번 따로 묻지 않고 모아서 한 번에" 가져온다. 대표적인 네 가지는 다음과 같다.

| 방법 | 쿼리 수 | 특징 |
|---|---|---|
| Fetch Join | 1 | JPQL에 `join fetch`를 써서 조인 한 번으로 함께 가져온다. 컬렉션이면 페이징과 함께 쓰기 어렵다 |
| @EntityGraph | 1 | Spring Data JPA 메서드에 애너테이션으로 붙인다. 동작은 Fetch Join과 같고 LEFT JOIN을 쓴다 |
| Batch Size | 1 + ⌈N / 배치 크기⌉ | 프록시를 모아 `IN`(PostgreSQL은 `= any(?)`)으로 한 번에 가져온다. 페이징과 함께 쓸 수 있다 |
| DTO 조회 | 1 | 필요한 컬럼만 골라 DTO로 바로 받는다. 엔티티가 아니라서 수정이나 지연 로딩은 안 된다 |

다대일(ManyToOne)처럼 한 건짜리 연관은 Fetch Join이 가장 단순하다. 일대다(OneToMany) 컬렉션에 페이징까지 필요하면 부모만 페이징하고 컬렉션은 Batch Size로 가져온다. 화면에 보여 줄 값만 필요하면 DTO 조회가 가장 가볍다. 자세한 비교는 본문 3절에 있다.
:::

::: details Q5. (기본) Fetch Join과 일반 JOIN은 무엇이 다른가?
일반 JOIN은 조건을 거는 데만 쓰이고 SELECT 대상 엔티티만 채운다. Fetch Join은 조인한 연관 엔티티까지 한 번에 채운다.

JPQL `select p from Post p join p.author a where a.name like '회원%'`는 SQL에서 `members`를 조인해 조건을 걸지만, SELECT 목록에는 `posts`의 컬럼만 들어간다. 그래서 돌려받은 글의 `author`는 여전히 프록시다. 반복문에서 이름을 꺼내면 N+1이 그대로 생긴다(실측: 조인 쿼리 1번 + 회원 조회 10번). `join fetch p.author`로 바꾸면 SELECT 목록에 회원 컬럼까지 들어가 쿼리 1번으로 끝난다.

정리하면 "조인을 했다"와 "연관 엔티티를 가져왔다"는 다른 이야기다. 조건으로 거르는 것이 목적이면 일반 JOIN, 연관 엔티티를 함께 쓰는 것이 목적이면 Fetch Join을 쓴다.
:::

::: details Q6. (심화) 컬렉션 Fetch Join과 페이징을 함께 쓰면 무슨 일이 생기는가?
DB에서 LIMIT 없이 조인 결과를 전부 읽어 온 뒤 애플리케이션 메모리에서 페이징한다. 데이터가 많으면 메모리 부족(OOM)과 큰 지연으로 이어진다.

일대다 조인 결과는 "주문 1건 = 행 여러 개"다. SQL에서 행 기준으로 LIMIT을 걸면 주문 하나의 항목 목록이 중간에 잘릴 수 있다. 그래서 Hibernate는 SQL에서 LIMIT/OFFSET을 빼고 전부 가져와 엔티티로 묶은 다음, 메모리에서 잘라 낸다. 이때 경고를 남긴다. Hibernate 5는 `HHH000104: firstResult/maxResults specified with collection fetch; applying in memory!`, Hibernate 6은 `HHH90003004: firstResult/maxResults specified with collection fetch; applying in memory`다.

해결은 두 가지다. (1) 부모(주문)만 페이징으로 조회하고 컬렉션은 Batch Size로 가져온다. (2) 먼저 부모 id만 페이징으로 뽑은 뒤 그 id들로 Fetch Join한다. 실수를 막으려면 `hibernate.query.fail_on_pagination_over_collection_fetch=true`를 켠다. 그러면 메모리 페이징 대신 예외가 난다. 다대일(ToOne) Fetch Join은 행 수가 늘지 않으므로 페이징과 함께 써도 SQL에 LIMIT이 그대로 들어간다.

면접 팁: 경고 번호는 몰라도 된다. "행 기준 LIMIT이 부모 기준 페이징과 맞지 않아서"라는 이유를 말할 수 있어야 한다.
:::

::: details Q7. (심화) 컬렉션 두 개를 함께 Fetch Join하면 어떤 예외가 나고, 어떻게 피하는가?
`List` 타입 컬렉션 두 개 이상을 한 쿼리에서 Fetch Join하면 `MultipleBagFetchException: cannot simultaneously fetch multiple bags`가 난다. bag은 Hibernate에서 순서 정보 없이 중복을 허용하는 컬렉션, 즉 순서 컬럼(`@OrderColumn`)이 없는 `List`를 말한다.

주문 1건에 항목 3개, 결제 2건이 있으면 두 컬렉션을 함께 조인한 결과는 3 × 2 = 6행이다(카테시안 곱). bag은 중복을 허용하므로 Hibernate는 6행 가운데 무엇이 진짜 원소이고 무엇이 곱하기로 생긴 중복인지 가려낼 수 없다. 그래서 아예 막는다.

피하는 방법은 다음과 같다.
- 컬렉션 하나만 Fetch Join하고 나머지는 Batch Size로 가져온다. 가장 무난하다.
- 컬렉션을 `Set`으로 바꾼다. 예외는 사라지지만 SQL 결과는 여전히 곱으로 불어나므로, 컬렉션이 크면 오히려 느려진다.
- 컬렉션마다 쿼리를 나눈다.
:::

::: details Q8. (심화) default_batch_fetch_size는 어떻게 동작하고, 값은 얼마로 잡는가?
아직 채워지지 않은 프록시와 컬렉션을 영속성 컨텍스트에 모아 두었다가, 그중 하나를 처음 건드릴 때 최대 배치 크기만큼의 id를 묶어 한 번에 조회하는 설정이다. 그래서 N+1이 1 + ⌈N / 배치 크기⌉번으로 줄어든다.

글 10개의 작성자가 모두 다르고 배치 크기가 3이면 작성자 조회가 3명, 3명, 3명, 1명씩 4번 나간다(실측). 배치 크기가 100이면 1번이다. Hibernate 6.6.11 실측에서 PostgreSQL에는 배열 파라미터 하나로 `where m1_0.id = any (?)`를, MySQL에는 `where m1_0.id in (?,?,...)`를 보냈다. MySQL의 IN 목록은 실제 id가 10개여도 배치 크기(100)만큼 `?`를 채웠다.

값은 보통 100~500 사이에서 고른다. 너무 크면 IN 목록이 길어지고 한 번에 많은 행을 메모리에 올린다. Oracle은 IN 목록에 1,000개까지만 넣을 수 있으므로 1,000 이하로 둔다. 전역 설정은 `hibernate.default_batch_fetch_size`, 개별 설정은 `@BatchSize`다. `@BatchSize`는 엔티티 클래스나 컬렉션 필드에 붙인다. `@ManyToOne` 필드에 붙이면 Hibernate 6.4.4에서는 조용히 무시되고(N+1 그대로), 6.6.11에서는 애플리케이션이 시작할 때 예외가 난다(둘 다 실측).
:::

::: info 학습 목표
- ORM, 엔티티, 지연 로딩, 프록시가 무엇인지 쉬운 말로 설명할 수 있다.
- SQL 로그를 보고 N+1이 생긴 곳을 찾고, 쿼리가 왜 1 + N번 나가는지 설명할 수 있다.
- 즉시 로딩(EAGER)이 N+1의 해결책이 아닌 이유를 설명할 수 있다.
- Fetch Join, @EntityGraph, Batch Size, DTO 조회의 차이를 알고 상황에 맞게 고를 수 있다.
- 컬렉션 Fetch Join과 페이징, MultipleBagFetchException, 카테시안 곱, IN 절 개수 같은 함정을 피할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 17장 테이블 잇기: JOIN](/study/database/17-join), [1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query)
- 이 장에서 처음 나오는 말
  - ORM: 테이블의 행을 프로그래밍 언어의 객체로 바꿔 주는 도구. Java에서는 JPA 표준과 그 구현체인 Hibernate를 주로 쓴다
  - 엔티티: 테이블 하나에 대응하는 클래스. 객체 하나가 행 하나다
  - 지연 로딩(LAZY): 연관된 엔티티를 실제로 쓰는 순간까지 조회를 미루는 방식
  - 프록시: 지연 로딩할 자리에 대신 들어가는 빈 껍데기 객체. id만 알고, 다른 값을 꺼내면 그때 SELECT를 보낸다
  - 왕복(round trip): 애플리케이션이 DB에 쿼리를 보내고 결과를 받기까지 한 번 오가는 것
  - Fetch Join: 연관 엔티티를 조인으로 한 번에 함께 가져오라는 JPQL 문법
:::

게시판 첫 화면에 글 10개를 제목과 작성자 이름으로 보여 준다고 하자. 도서관 사서에게 "최신 책 10권 목록을 주세요"라고 해서 목록을 받은 다음, 책마다 다시 찾아가 "이 책 저자는 누구예요?"라고 10번 더 묻는 모습과 같다. 처음에 "저자 이름까지 적어서 주세요"라고 했으면 한 번에 끝났다. 이 장은 ORM을 쓰는 코드에서 이런 일이 왜 저절로 생기는지 실제 SQL 로그로 확인하고, 처음부터 함께 가져오거나 모아서 가져오는 방법과 각 방법의 함정을 정리한다.

::: info 이 장의 실험 환경
SQL 로그는 Spring 없이 Hibernate 6.6.11만으로 엔티티를 만들어 `hibernate.show_sql`로 찍은 것이다. Spring Boot 3.x도 Hibernate 6.x를 쓰므로 같은 SQL이 나간다. DB는 PostgreSQL 18.6과 MySQL 8.4.13이다. 데이터는 글 10개와 회원 10명(글 i의 작성자는 회원 i), 주문 3건(주문 항목 3개, 2개, 1개와 결제 2건, 1건, 1건)이다.
:::

## 1. 바탕 개념: ORM, 엔티티, 지연 로딩

N+1을 이해하려면 ORM이 테이블을 어떻게 객체로 바꾸는지, 그리고 연관된 객체를 언제 읽어 오는지 알아야 한다. 이 절은 JPA를 처음 보는 독자를 위해 그 바탕을 푼다. JPA를 이미 쓰고 있다면 2절로 건너뛰어도 된다.

### ORM과 엔티티

관계형 데이터베이스는 데이터를 테이블의 행으로 저장하고, Java 같은 언어는 데이터를 객체로 다룬다. 둘 사이를 오가려면 SELECT 결과의 컬럼 값을 객체의 필드에 하나씩 옮겨 담는 코드가 필요하다. ORM(Object-Relational Mapping, 객체와 관계형 테이블을 짝지어 주는 도구)은 이 옮겨 담는 일을 대신해 준다.

Java에서는 JPA(Jakarta Persistence API, ORM을 쓰는 방법을 정한 표준)가 규칙을 정하고, Hibernate가 그 규칙을 실제로 구현한다. Spring Data JPA는 그 위에서 `findAll()`, `findByStatus()` 같은 조회 메서드를 메서드 이름만으로 만들어 준다. 셋의 관계는 "표준 규칙(JPA) → 구현(Hibernate) → 편의 도구(Spring Data JPA)"다.

엔티티(entity)는 테이블 하나에 대응하는 클래스다. 객체 하나가 행 하나다. 게시글(posts)과 회원(members) 테이블이 다음과 같다고 하자(실습 데이터 10행 중 앞 3행).

posts 테이블

| id | title | author_id |
|---|---|---|
| 1 | 글1 | 1 |
| 2 | 글2 | 2 |
| 3 | 글3 | 3 |

members 테이블

| id | name |
|---|---|
| 1 | 회원1 |
| 2 | 회원2 |
| 3 | 회원3 |

`posts.author_id`는 `members.id`를 가리키는 외래 키(FK)다. 이 두 테이블을 엔티티로 옮기면 다음과 같다.

```java
@Entity
@Table(name = "members")
public class Member {
    @Id
    private Long id;
    private String name;
}

@Entity
@Table(name = "posts")
public class Post {
    @Id
    private Long id;
    private String title;

    @ManyToOne(fetch = FetchType.LAZY)   // 글 여러 개가 작성자 한 명을 가리킨다
    @JoinColumn(name = "author_id")      // posts.author_id 컬럼으로 연결한다
    private Member author;
}
```

코드를 줄 단위로 읽으면 다음과 같다.
- `@Entity`는 이 클래스가 테이블과 짝을 이룬다는 표시이고, `@Table`은 그 테이블 이름이다.
- `@Id`는 기본 키(PK) 필드다.
- `author` 필드가 이 장의 주인공이다. 테이블에는 `author_id`라는 숫자 컬럼만 있지만, 객체에서는 `Member` 객체를 바로 가리킨다. `@ManyToOne`은 "글 여러 개가 회원 한 명을 가리키는" 다대일 관계라는 뜻이다.

반대 방향인 일대다(`@OneToMany`)는 "주문 하나가 주문 항목 여러 개를 가진다"처럼 컬렉션(`List`, `Set`)으로 나타낸다. 이 장 뒤쪽의 주문(Order), 주문 항목(OrderItem), 결제(Payment) 예제가 이 모양이다. 객체 사이의 이런 연결을 JPA에서는 연관관계라고 한다.

### 지연 로딩과 프록시

글을 조회할 때 작성자까지 함께 읽을지는 `fetch` 옵션으로 정한다.

| 옵션 | 뜻 | JPA 기본값인 연관 |
|---|---|---|
| `FetchType.LAZY` (지연 로딩) | 글만 읽고, 작성자는 실제로 쓰는 순간에 따로 읽는다 | `@OneToMany`, `@ManyToMany` |
| `FetchType.EAGER` (즉시 로딩) | 글을 읽을 때 작성자도 반드시 함께 읽는다 | `@ManyToOne`, `@OneToOne` |

지연 로딩에서는 글을 읽어도 `author` 자리에 진짜 `Member` 대신 프록시(proxy)가 들어 있다. 프록시는 `Member`처럼 보이는 빈 껍데기 객체로, 외래 키에서 얻은 id만 안다. `getName()`처럼 아직 모르는 값을 처음 꺼내는 순간, Hibernate가 `SELECT ... FROM members WHERE id = ?`를 보내 껍데기를 채운다. 송장 번호(id)만 붙은 택배 상자가 와 있고, 상자를 여는 순간 창고에 내용물을 가지러 다녀오는 것과 같다.

![지연 로딩: 글을 조회하면 작성자 자리에 id만 아는 프록시가 들어 있고, getName()을 부를 때 SELECT가 나가 채워진다](/images/study-db-optimization/03-lazy-proxy-light.png)
![지연 로딩: 글을 조회하면 작성자 자리에 id만 아는 프록시가 들어 있고, getName()을 부를 때 SELECT가 나가 채워진다](/images/study-db-optimization/03-lazy-proxy-dark.png)

지연 로딩에는 알아 둘 성질이 두 가지 있다.
1. 프록시를 채우는 SELECT는 영속성 컨텍스트가 열려 있을 때만 나갈 수 있다. 영속성 컨텍스트는 한 트랜잭션 동안 조회한 엔티티를 담아 두는 1차 캐시이고, 보통 트랜잭션과 함께 열리고 닫힌다. 닫힌 뒤에 프록시를 건드리면 `LazyInitializationException`이 난다.
2. 영속성 컨텍스트에 이미 올라온 엔티티는 다시 조회하지 않는다. 같은 작성자가 쓴 글이 여러 개여도 그 작성자의 SELECT는 한 번이다.

지연 로딩 자체는 나쁜 것이 아니다. 필요 없는 데이터를 읽지 않게 해 주는 좋은 기본값이다. 문제는 지연 로딩된 연관을 목록 전체에 대해 하나씩 건드릴 때 생긴다. 다음 절이 그 이야기다.

## 2. N+1 문제란

이 절에서는 N+1을 정의하고, 실제로 어떤 SQL이 몇 번 나가는지 로그로 확인한다. 그리고 쿼리 하나하나는 빠른데 왜 치명적인지, 즉시 로딩으로 바꾸면 왜 해결되지 않는지 본다.

### 정의

N+1 문제는 <strong>부모 엔티티를 1번 조회한 후, 각 부모의 연관 엔티티를 N번 추가 조회</strong>하는 패턴이다. 여기서 부모는 목록으로 조회한 엔티티(주문, 글)이고, 연관 엔티티는 부모가 가리키는 엔티티(회원, 작성자)다. 주문 목록을 조회한 뒤 주문마다 회원 이름을 찍는 코드를 보자.

```java
// Order → Member (ManyToOne, LAZY)
List<Order> orders = orderRepository.findAll();  // 1번 쿼리

for (Order order : orders) {
    // orders가 100건이면 여기서 100번 쿼리 발생
    System.out.println(order.getMember().getName());
}
```

실제로 실행되는 SQL은 다음과 같다.

```sql
-- 1번: 전체 주문 조회
SELECT * FROM orders;

-- N번: 각 주문의 회원 조회 (orders 결과 수만큼 반복)
SELECT * FROM members WHERE id = 1;
SELECT * FROM members WHERE id = 2;
SELECT * FROM members WHERE id = 3;
-- ... 100번 반복
```

`findAll()`은 주문 테이블만 읽는다(1번). 각 주문의 `member`는 프록시이므로, 반복문에서 `getName()`을 부를 때마다 회원 SELECT가 하나씩 나간다(N번). 이름의 "N+1"은 이 "1번 + N번"에서 왔다. 읽는 순서를 따지면 "1+N"이 더 정확하지만 관례상 N+1이라고 부른다.

### 실제 SQL 로그로 확인하기

이번에는 글 10개와 작성자로 실제 Hibernate가 보내는 SQL을 찍어 보자. 코드는 위와 같은 모양이다.

```java
List<Post> posts = em.createQuery("select p from Post p order by p.id", Post.class)
        .getResultList();                                   // 쿼리 1번
for (Post p : posts) {
    System.out.println(p.getTitle() + " / " + p.getAuthor().getName());  // 글마다 1번
}
```

`em`은 JPA의 `EntityManager`(엔티티를 조회하고 저장하는 창구)다. Spring Data JPA의 `postRepository.findAll()`도 안에서는 같은 일을 한다. 실행하면 다음 로그가 찍힌다(Hibernate 6.6.11, PostgreSQL 18.6).

```text
Hibernate: select p1_0.id,p1_0.author_id,p1_0.title from posts p1_0 order by p1_0.id
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
글1 / 회원1
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
글2 / 회원2
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
글3 / 회원3
(글4 ~ 글9도 같은 모양으로 반복)
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
글10 / 회원10
```

로그를 읽는 법은 다음과 같다.
- `p1_0`, `m1_0`은 Hibernate 6이 붙이는 테이블 별칭이다. `posts p1_0`은 "posts 테이블을 p1_0이라고 부른다"는 뜻이다.
- 첫 줄은 `posts`만 읽는다. `author_id` 숫자는 가져오지만 `members`는 건드리지 않는다. 이 숫자가 프록시의 id가 된다.
- 반복문이 `getName()`을 부를 때마다 `where m1_0.id=?`가 한 번씩 나간다. `?`는 바인드 파라미터(값이 들어갈 자리)이고, 실제 값 1, 2, 3...은 아래 "N+1을 찾는 법"의 설정을 켜면 따로 찍힌다.
- 모두 1 + 10 = 11번이다.

그림으로 그리면 애플리케이션과 DB 사이를 11번 오간다.

![N+1: 글 목록 조회 1번 뒤에 작성자 조회가 글마다 1번씩 이어져 모두 11번 오간다](/images/study-db-optimization/03-n-plus-one-roundtrips-light.png)
![N+1: 글 목록 조회 1번 뒤에 작성자 조회가 글마다 1번씩 이어져 모두 11번 오간다](/images/study-db-optimization/03-n-plus-one-roundtrips-dark.png)

컬렉션도 똑같다. 주문 3건을 조회한 뒤 주문마다 `getOrderItems()`로 항목을 꺼내면, 주문 항목 SELECT가 주문 수만큼 나간다.

```text
Hibernate: select o1_0.id,o1_0.member_id,o1_0.status from orders o1_0 order by o1_0.id
Hibernate: select oi1_0.order_id,oi1_0.id,oi1_0.productName from order_items oi1_0 where oi1_0.order_id=?
Hibernate: select oi1_0.order_id,oi1_0.id,oi1_0.productName from order_items oi1_0 where oi1_0.order_id=?
Hibernate: select oi1_0.order_id,oi1_0.id,oi1_0.productName from order_items oi1_0 where oi1_0.order_id=?
```

### 왜 치명적인가

쿼리 하나하나는 PK로 한 행을 찾는 아주 빠른 쿼리다. 그런데도 N+1이 치명적인 이유는 쿼리마다 왕복 비용이 붙기 때문이다. 단순히 쿼리 수가 많은 것이 아니라 <strong>DB 왕복(round-trip)이 N번 발생</strong>한다는 것이 핵심이다.

왕복 한 번에는 쿼리를 네트워크로 보내고, DB가 해석하고 실행하고, 결과를 다시 받는 시간이 모두 들어간다. 왕복 한 번에 걸리는 시간(레이턴시)에 따라 100번 왕복의 비용을 어림하면 다음과 같다(예시 수치).

- 로컬 환경(레이턴시 0.1ms)에서는 100번 왕복 = 10ms
- 클라우드 환경(레이턴시 2ms)에서는 100번 왕복 = 200ms
- 로드가 있는 환경(레이턴시 10ms)에서는 100번 왕복 = 1000ms = 1초

N이 커질수록(데이터 증가) 선형적으로 느려지며, 커넥션 풀도 그만큼 오래 점유한다. 커넥션 풀은 미리 만들어 둔 DB 연결 몇 개를 여러 요청이 돌려 쓰는 장치다. 한 요청이 커넥션을 오래 쥐고 있으면 다른 요청이 커넥션을 기다리며 줄을 선다(자세한 내용은 [8장 커넥션 관리](/study/db-optimization/08-connection-pool)). 그래서 N+1은 그 요청 하나만 느리게 하는 데서 그치지 않고 서버 전체의 처리량을 떨어뜨린다.

개발 환경에서 잘 안 보이는 이유도 같은 계산으로 설명된다. 개발 DB는 보통 같은 컴퓨터에 있어 레이턴시가 0.1ms 안팎이고, 테스트 데이터도 몇 건뿐이라 N이 작다. 그래서 운영 데이터와 운영 네트워크를 만나고 나서야 문제가 드러난다.

### N+1을 찾는 법: SQL 로그 켜기

N+1은 코드만 봐서는 잘 안 보인다. `order.getMember().getName()`은 평범한 getter 호출처럼 생겼기 때문이다. 그래서 개발할 때 실행되는 SQL을 로그로 보는 습관이 가장 확실한 방법이다. Spring Boot라면 다음과 같이 켠다.

```yaml
logging:
  level:
    org.hibernate.SQL: debug            # 실행하는 SQL을 로그로 찍는다
    org.hibernate.orm.jdbc.bind: trace  # ? 자리에 들어간 값을 찍는다 (Hibernate 6)
```

`spring.jpa.show-sql: true`도 SQL을 찍지만 로거를 거치지 않고 표준 출력으로 바로 쓴다. 그래서 로그 수준이나 출력 위치를 조절하기 어렵다. 위의 로거 설정이 낫다.

로그에서 <strong>같은 모양의 SELECT가 `?` 값만 바꿔 줄줄이 찍히면</strong> N+1이다. 테스트 코드에서 쿼리 수를 확인하려면 `hibernate.generate_statistics=true`를 켜고 `Statistics.getPrepareStatementCount()`로 실행한 SQL 문장 수를 세어 단언할 수 있다. 운영에서는 APM(애플리케이션 성능 모니터링 도구)의 트랜잭션 추적 화면에서 한 요청 안에 같은 쿼리가 수십 번 찍힌 것으로 찾는다.

### 즉시 로딩(EAGER)으로는 해결되지 않는다

N+1을 처음 만나면 "지연 로딩이 원인이니 즉시 로딩(EAGER)으로 바꾸면 되겠다"고 생각하기 쉽다. 결론부터 말하면 해결되지 않는다. 실험에서는 `author`를 `FetchType.EAGER`로 매핑한 같은 모양의 엔티티(`PostEager`, 테이블 `posts_eager`)를 만들어 목록을 조회했다. 반복문은 돌리지 않았다.

```text
Hibernate: select pe1_0.id,pe1_0.author_id,pe1_0.title from posts_eager pe1_0 order by pe1_0.id
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
(같은 SELECT가 모두 10번)
```

반복문이 없는데도 쿼리가 1 + 10번 나갔다. 순서는 이렇다.
1. JPQL `select p from PostEager p`는 쓴 그대로 SQL이 된다. JPQL에 조인이 없으니 SQL에도 조인이 없다.
2. 그런데 `author`가 EAGER라서 Hibernate는 결과를 돌려주기 전에 작성자를 반드시 채워야 한다.
3. 그래서 글을 읽은 직후 작성자마다 SELECT를 따로 보낸다.

즉 EAGER는 N+1을 없애는 것이 아니라 그 시점을 "값을 꺼낼 때"에서 "조회할 때"로 앞당길 뿐이다. 반면 같은 엔티티를 `em.find(PostEager.class, 1L)`로 한 건만 조회하면 조인 한 번으로 가져온다.

```text
Hibernate: select pe1_0.id,a1_0.id,a1_0.name,pe1_0.title from posts_eager pe1_0 left join members a1_0 on a1_0.id=pe1_0.author_id where pe1_0.id=?
```

`find()`는 Hibernate가 SQL을 직접 짜므로 EAGER 연관을 조인에 넣을 수 있지만, JPQL은 개발자가 쓴 쿼리를 따르기 때문이다. 그래서 "단건 조회는 괜찮은데 목록만 느리다"는 일이 생긴다.

EAGER의 더 큰 문제는 연관이 필요 없는 곳에서도 항상 함께 읽는다는 점이다. 회원 목록만 보여 주는 화면에서도 회원의 EAGER 연관을 전부 따라 읽고, 그 연관의 EAGER 연관까지 꼬리를 문다. 그래서 실무 원칙은 "연관은 모두 LAZY로 두고, 함께 필요한 곳에서만 3절의 방법으로 가져온다"다. `@ManyToOne`과 `@OneToOne`은 JPA 기본값이 EAGER이므로 `fetch = FetchType.LAZY`를 직접 적는다.

## 3. 해결 전략 비교

이 절에서는 N+1을 푸는 네 가지 방법을 비교한다. 아이디어는 두 갈래다. 하나는 처음 조회할 때 연관 데이터를 조인으로 함께 가져오는 것(Fetch Join, @EntityGraph, DTO 조회)이고, 다른 하나는 N번 따로 묻지 않고 모아서 한 번에 묻는 것(Batch Size)이다.

![해결 전략별 쿼리 수: N+1은 11번, Fetch Join과 DTO 조회는 조인 1번, Batch Size는 목록 1번 + IN 묶음 1번](/images/study-db-optimization/03-fix-strategies-light.png)
![해결 전략별 쿼리 수: N+1은 11번, Fetch Join과 DTO 조회는 조인 1번, Batch Size는 목록 1번 + IN 묶음 1번](/images/study-db-optimization/03-fix-strategies-dark.png)

### 전략별 장단점

| 전략 | 발생 쿼리 수 | 페이징 | 컬렉션 여러 개 | 주의사항 |
|------|------------|--------|--------------|---------|
| Fetch Join (JPQL) | 1 | 불가 (컬렉션) | 불가 (2개 이상) | 카테시안 곱, DISTINCT 필요 |
| @EntityGraph | 1 | 불가 (컬렉션) | 불가 (2개 이상) | Fetch Join과 동일한 제약 |
| Batch Size | 1 + N/배치크기 | 가능 | 가능 | IN 절 크기 제한 |
| DTO 조회 | 1 | 가능 | 해당 없음 (행 단위로 받음) | 엔티티가 아니라서 수정, 지연 로딩 불가 |

표를 읽을 때 몇 가지를 덧붙인다.
- "페이징 불가 (컬렉션)"은 일대다 컬렉션을 Fetch Join할 때의 이야기다. 다대일 연관은 Fetch Join과 페이징을 함께 써도 된다(5절).
- "컬렉션 여러 개 불가 (2개 이상)"는 `List` 컬렉션 두 개 이상을 한 쿼리에서 Fetch Join할 때다(MultipleBagFetchException, 5절).
- "DISTINCT 필요"는 Hibernate 5까지의 이야기다. Hibernate 6부터는 조인 때문에 생긴 부모 엔티티 중복을 Hibernate가 메모리에서 알아서 없앤다(아래 Fetch Join 절의 실측).
- Batch Size의 "1 + N/배치크기"에서 나눗셈은 올림이다. N이 10이고 배치 크기가 3이면 1 + 4 = 5번이다.

### Fetch Join

JPQL에서 JOIN FETCH를 사용하면 연관 엔티티를 한 번의 쿼리로 가져온다. 일반 SQL의 JOIN과 비슷해 보이지만, 조인한 연관 엔티티의 컬럼까지 SELECT 목록에 넣고 그 값으로 연관 엔티티를 채운다는 점이 다르다.

```sql
-- 생성되는 SQL
SELECT o.*, m.*
FROM orders o
INNER JOIN members m ON o.member_id = m.id;
```

글과 작성자로 실제 로그를 보면 다음과 같다. JPQL은 `select p from Post p join fetch p.author order by p.id`다.

```text
Hibernate: select p1_0.id,a1_0.id,a1_0.name,p1_0.title from posts p1_0 join members a1_0 on a1_0.id=p1_0.author_id order by p1_0.id
```

SELECT 목록에 회원 컬럼(`a1_0.id`, `a1_0.name`)이 들어갔다. 그래서 반복문에서 `getName()`을 불러도 쿼리가 더 나가지 않는다. 11번이 1번이 됐다. `join`은 INNER JOIN이므로 작성자가 없는 글(`author_id`가 NULL)은 결과에서 빠진다. 작성자가 없는 글도 보여야 하면 `left join fetch`를 쓴다.

일반 JOIN과 비교하면 차이가 분명하다. `select p from Post p join p.author a where a.name like '회원%'`처럼 `fetch` 없이 조인하면 로그가 이렇게 나온다.

```text
Hibernate: select p1_0.id,p1_0.author_id,p1_0.title from posts p1_0 join members a1_0 on a1_0.id=p1_0.author_id where a1_0.name like '회원%' escape '' order by p1_0.id
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
(같은 SELECT가 모두 10번)
```

SQL에 조인은 있지만 SELECT 목록에는 `posts` 컬럼만 있다. 일반 JOIN은 조건을 거는 데만 쓰이고 연관 엔티티를 채우지 않는다. 그래서 N+1이 그대로 남는다.

<strong>특징</strong>

- 1번의 쿼리로 부모 + 연관 엔티티를 함께 로드한다.
- 컬렉션(OneToMany)을 fetch join하면 조인 결과가 부모 한 건당 자식 수만큼의 행으로 불어난다(아래 "카테시안 곱 주의"). Hibernate 5까지는 같은 부모가 결과 목록에 여러 번 들어가서 DISTINCT로 걸러야 했다. Hibernate 6부터는 Hibernate가 자동으로 걸러 준다.
- 컬렉션 fetch join과 페이징을 함께 사용하면 Hibernate가 메모리에서 페이징을 수행하여 위험하다(5절).

Hibernate 6의 자동 중복 제거를 실제로 확인해 보자. 주문 3건(항목 3개, 2개, 1개)을 `select o from Order o join fetch o.orderItems order by o.id`로 조회했다.

```text
Hibernate: select o1_0.id,o1_0.member_id,oi1_0.order_id,oi1_0.id,oi1_0.productName,o1_0.status from orders o1_0 join order_items oi1_0 on o1_0.id=oi1_0.order_id order by o1_0.id
결과 목록 크기: 3, 주문별 항목 수: [3, 2, 1]
```

SQL 결과는 3 + 2 + 1 = 6행이지만, 돌려받은 `List<Order>`의 크기는 3이다. 중복 주문이 없다. 같은 쿼리에 `distinct`를 붙이면 결과는 같고 SQL에 `select distinct`가 그대로 붙는다.

```text
Hibernate: select distinct o1_0.id,o1_0.member_id,oi1_0.order_id,oi1_0.id,oi1_0.productName,o1_0.status from orders o1_0 join order_items oi1_0 on o1_0.id=oi1_0.order_id order by o1_0.id
```

`select distinct`는 DB가 모든 컬럼을 비교해 중복 행을 찾게 만든다. 조인 결과의 각 행은 항목 id가 달라서 어차피 중복이 아니므로, DB 입장에서는 헛수고다. Hibernate 6 사용자 가이드도 이 목적으로 distinct를 쓰지 말라고 한다. Hibernate 5를 쓰는 프로젝트라면 여전히 DISTINCT(또는 `Set`)가 필요하다.

### @EntityGraph

`@EntityGraph`는 JPA 표준으로, Spring Data JPA 메서드에 쉽게 적용할 수 있다. 엔티티 그래프(entity graph)는 "이 조회에서는 이 연관까지 함께 가져온다"는 목록이다. JPQL을 직접 쓰지 않고 메서드에 애너테이션으로 붙인다.

<strong>특징</strong>

- 코드 가독성이 높다.
- 내부적으로 Fetch Join과 동일하게 동작한다.
- 동일한 페이징 제약이 있다.

같은 조회를 엔티티 그래프로 하면 로그가 이렇다. Spring Data JPA의 `@EntityGraph`는 기본으로 JPA의 `jakarta.persistence.fetchgraph` 힌트를 쓰는데, 실험도 같은 힌트로 했다.

```text
Hibernate: select p1_0.id,a1_0.id,a1_0.name,p1_0.title from posts p1_0 left join members a1_0 on a1_0.id=p1_0.author_id order by p1_0.id
```

Fetch Join과 거의 같지만 `left join`이다. 이 실험에서 엔티티 그래프는 LEFT OUTER JOIN으로 가져왔으므로 작성자가 없는 글도 결과에 남는다. 반면 `join fetch`는 INNER JOIN이라 그런 글이 빠진다. 결과 행이 달라질 수 있으니 둘을 바꿔 쓸 때는 SQL 로그로 확인한다.

### Batch Size

연관 엔티티를 IN 절로 묶어서 조회한다. 지연 로딩은 그대로 두되, 프록시를 하나 채울 때 아직 채우지 않은 다른 프록시들의 id까지 모아서 한 번에 가져오는 방식이다. 사서에게 책마다 따로 묻는 대신 "이 10권의 저자를 한꺼번에 알려 주세요"라고 묻는 것과 같다.

```sql
-- Batch Size 100 설정 시
-- 1번: 주문 조회
SELECT * FROM orders LIMIT 20;

-- 2번: 20명의 member를 IN 절로 한 번에 조회
SELECT * FROM members WHERE id IN (1, 2, 3, ..., 20);
```

<strong>특징</strong>

- 페이징과 함께 사용할 수 있다.
- 컬렉션이 여러 개여도 각각 IN 절로 처리되어 MultipleBagFetchException이 발생하지 않는다.
- 쿼리 수는 `1 + ceil(N / batch_size)`개이다.

`hibernate.default_batch_fetch_size`를 100으로 켜고 글 10개를 다시 조회하면 PostgreSQL 로그가 이렇게 바뀐다.

```text
Hibernate: select p1_0.id,p1_0.author_id,p1_0.title from posts p1_0 order by p1_0.id
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id = any (?)
```

11번이 2번이 됐다. PostgreSQL에서는 IN 목록 대신 id 10개를 배열 하나에 담아 `= any (?)`로 보냈다. 뜻은 `IN (1, 2, ..., 10)`과 같다. 같은 설정으로 MySQL에서 돌리면 IN 목록이 나온다.

```text
Hibernate: select p1_0.id,p1_0.author_id,p1_0.title from posts p1_0 order by p1_0.id
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id in (?,?,?, ... ?)
```

MySQL 쪽 IN 목록에는 `?`가 정확히 100개 있었다(로그가 길어 가운데를 줄였다). 채울 id는 10개뿐인데도 자리표시자는 배치 크기만큼 만들었다. IN 목록 길이를 생각할 때 "실제 id 수"가 아니라 "배치 크기"를 기준으로 봐야 하는 이유다.

배치 크기를 3으로 줄이면 공식대로 1 + ⌈10 / 3⌉ = 5번이 나간다(PostgreSQL 실측).

```text
Hibernate: select p1_0.id,p1_0.author_id,p1_0.title from posts p1_0 order by p1_0.id
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id = any (?)
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id = any (?)
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id = any (?)
Hibernate: select m1_0.id,m1_0.name from members m1_0 where m1_0.id=?
```

3명, 3명, 3명씩 묶고 마지막 1명은 `=?`로 따로 조회했다. MySQL에서는 같은 자리에 `in (?,?,?)`가 세 번, `=?`가 한 번 나갔다.

Batch Size는 Fetch Join보다 쿼리가 한두 번 많다. 대신 원래 쿼리(부모 조회)를 전혀 바꾸지 않으므로 페이징, 컬렉션 여러 개와 함께 써도 문제가 없다. 그래서 "전역으로 Batch Size를 켜 두고, 꼭 필요한 곳에만 Fetch Join"이 흔한 기본 설정이다.

### DTO 조회

엔티티 대신 화면에 필요한 값만 담는 DTO(Data Transfer Object, 데이터를 옮기기 위한 단순한 객체)로 바로 받는 방법이다. 연관 엔티티를 채울 필요가 없으므로 프록시도 지연 로딩도 없다.

```java
public record PostDto(String title, String authorName) {}

List<PostDto> rows = em.createQuery(
        "select new com.example.PostDto(p.title, m.name) " +
        "from Post p join p.author m order by p.id", PostDto.class)
    .getResultList();
```

`select new 패키지.클래스(...)`는 결과 행마다 DTO 생성자를 불러 객체를 만들라는 JPQL 문법이다. 실제 로그는 이렇다.

```text
Hibernate: select p1_0.title,a1_0.name from posts p1_0 join members a1_0 on a1_0.id=p1_0.author_id order by p1_0.id
```

쿼리 1번에 필요한 컬럼 두 개만 읽는다. Fetch Join이 회원의 모든 컬럼을 읽고 엔티티를 만들어 영속성 컨텍스트에 등록하는 것과 비교하면 가장 가볍다. 대신 DTO는 엔티티가 아니므로 값을 바꿔도 DB에 반영되지 않고, 다른 연관을 지연 로딩할 수도 없다. 그래서 목록 화면이나 통계처럼 읽기 전용인 조회에 맞다. Spring Data JPA에서는 인터페이스 프로젝션(메서드 반환 타입을 getter만 있는 인터페이스로 두는 방법)으로도 같은 일을 할 수 있다.

## 4. 실전 코드 패턴

이 절에서는 3절의 전략을 Spring Data JPA 코드로 옮긴다. 주문(Order)은 회원(Member)과 다대일, 주문 항목(OrderItem)과 결제(Payment)와 각각 일대다 관계다.

### Fetch Join - @Query + JOIN FETCH

`@Query`에 JPQL을 직접 쓰고 `JOIN FETCH`를 넣는다.

```java
@Repository
public interface OrderRepository extends JpaRepository<Order, Long> {

    // 단건 연관: Member fetch join
    @Query("SELECT o FROM Order o JOIN FETCH o.member WHERE o.id = :id")
    Optional<Order> findByIdWithMember(@Param("id") Long id);

    // 컬렉션 fetch join + DISTINCT
    @Query("SELECT DISTINCT o FROM Order o JOIN FETCH o.orderItems WHERE o.status = :status")
    List<Order> findAllWithItemsByStatus(@Param("status") OrderStatus status);
}
```

- 첫 메서드는 다대일 연관(`member`)을 Fetch Join한다. 행 수가 늘지 않으므로 아무 제약이 없다.
- 두 번째 메서드는 컬렉션(`orderItems`)을 Fetch Join한다. `DISTINCT`는 Hibernate 5에서 중복 주문을 없애려고 넣은 것이다. Hibernate 6이라면 빼도 결과가 같고, 빼는 편이 SQL에 불필요한 `distinct`가 붙지 않아 낫다(3절).

```java
// 서비스 레이어 사용
@Transactional(readOnly = true)
public List<OrderResponse> getOrdersByStatus(OrderStatus status) {
    List<Order> orders = orderRepository.findAllWithItemsByStatus(status);
    return orders.stream()
        .map(OrderResponse::from)
        .collect(Collectors.toList());
}
```

`@Transactional(readOnly = true)`는 이 메서드를 읽기 전용 트랜잭션 안에서 실행한다. 트랜잭션 안이므로 `OrderResponse::from`에서 연관 엔티티를 건드려도 `LazyInitializationException`이 나지 않는다. 다만 Fetch Join으로 가져오지 않은 연관을 건드리면 그 자리에서 다시 N+1이 생긴다. 응답 DTO가 쓰는 연관을 전부 Fetch Join했는지 확인한다.

### @EntityGraph

메서드 이름으로 만드는 쿼리(쿼리 메서드)에 `@EntityGraph`를 붙여 함께 가져올 연관을 적는다.

```java
@Repository
public interface OrderRepository extends JpaRepository<Order, Long> {

    // 단일 연관 엔티티
    @EntityGraph(attributePaths = {"member"})
    List<Order> findByStatus(OrderStatus status);

    // 중첩 연관 엔티티
    @EntityGraph(attributePaths = {"member", "orderItems", "orderItems.product"})
    Optional<Order> findWithAllById(Long id);
}
```

`attributePaths`에는 필드 이름을 적고, 연관의 연관은 `orderItems.product`처럼 점으로 잇는다. 두 번째 메서드는 주문 하나에 회원, 주문 항목, 각 항목의 상품까지 조인 한 번으로 가져온다. 컬렉션(`orderItems`)이 하나뿐이고 단건 조회라서 페이징 문제도 MultipleBagFetchException도 없다.

```java
// Named EntityGraph 방식 (엔티티에 정의)
@Entity
@NamedEntityGraph(
    name = "Order.withMember",
    attributeNodes = @NamedAttributeNode("member")
)
public class Order {
    // ...
}

// Repository에서 참조
@EntityGraph("Order.withMember")
List<Order> findByCreatedAtBetween(LocalDateTime from, LocalDateTime to);
```

자주 쓰는 그래프는 엔티티에 이름을 붙여 정의해 두고, 리포지토리에서 이름으로 가져다 쓸 수 있다. 여러 메서드가 같은 그래프를 쓸 때 편하다.

### Batch Size 설정

<strong>전역 설정 (application.yml)</strong>

```yaml
spring:
  jpa:
    properties:
      hibernate:
        default_batch_fetch_size: 100
```

이 한 줄로 모든 지연 로딩 연관(다대일 프록시와 컬렉션 모두)에 배치 조회가 적용된다. 기본값은 꺼져 있어서, 켜지 않으면 `@BatchSize`를 붙인 곳에만 적용된다.

<strong>엔티티 개별 설정</strong>

```java
@Entity
public class Order {

    @BatchSize(size = 100)
    @OneToMany(mappedBy = "order", fetch = FetchType.LAZY)
    private List<OrderItem> orderItems = new ArrayList<>();

    @BatchSize(size = 50)
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "member_id")
    private Member member;
}
```

::: warning @ManyToOne 필드의 @BatchSize는 동작하지 않는다
위 코드에서 컬렉션(`orderItems`)에 붙인 `@BatchSize`는 맞다. 그러나 `member` 같은 다대일 필드에 붙인 `@BatchSize`는 동작하지 않는다. `@BatchSize`는 엔티티 클래스와 컬렉션에만 붙이는 애너테이션이기 때문이다. 같은 모양의 매핑(`@BatchSize(size = 50)`을 붙인 `@ManyToOne author`)으로 직접 확인한 결과는 다음과 같다.

- Hibernate 6.4.4: 오류 없이 시작하지만 설정이 무시된다. 글 10개의 작성자를 조회하는 SQL이 `where m1_0.id=?`로 10번 나갔다(N+1 그대로).
- Hibernate 6.6.11: 애플리케이션이 시작하다가 `AnnotationException: Property 'author' may not be annotated '@BatchSize'`로 멈춘다. Hibernate 6.5부터 이 검사가 들어갔다.
:::

다대일 연관의 배치 크기는 대상 엔티티(여기서는 `Member`) 클래스에 붙인다.

```java
@Entity
@BatchSize(size = 50)   // 이 엔티티의 프록시를 50개씩 묶어서 채운다
public class Member {
    // ...
}
```

실험에서는 `@BatchSize(size = 50)`을 붙인 회원 엔티티(테이블 `members_bs`)와 그 회원을 가리키는 글 엔티티(테이블 `posts_bs2`)를 따로 만들어 확인했다. 전역 설정 없이도 작성자 조회가 한 번으로 묶였다.

```text
Hibernate: select pb1_0.id,pb1_0.author_id,pb1_0.title from posts_bs2 pb1_0 order by pb1_0.id
Hibernate: select mb1_0.id,mb1_0.name from members_bs mb1_0 where mb1_0.id = any (?)
```

<strong>페이징과 함께 사용하는 패턴</strong>

```java
@Repository
public interface OrderRepository extends JpaRepository<Order, Long> {

    // Batch Size 적용 상태에서 페이징 가능
    Page<Order> findByStatus(OrderStatus status, Pageable pageable);
}
```

```java
@Transactional(readOnly = true)
public Page<OrderResponse> getOrders(OrderStatus status, int page, int size) {
    Pageable pageable = PageRequest.of(page, size, Sort.by("createdAt").descending());
    Page<Order> orderPage = orderRepository.findByStatus(status, pageable);

    // 페이지의 Order들에 대해 orderItems를 IN 절로 일괄 조회 (Batch Size 동작)
    return orderPage.map(OrderResponse::from);
}
```

`Pageable`은 "몇 번째 페이지를, 몇 건씩, 무엇으로 정렬해서" 달라는 요청 정보이고, `Page`는 그 페이지의 내용과 전체 건수를 담은 결과다. 부모(주문)만 조회하므로 SQL에 LIMIT/OFFSET이 정상으로 들어간다. 그 뒤 `OrderResponse::from`이 항목과 결제를 건드리는 순간 Batch Size가 동작한다. 전역 배치 크기 100에서 주문 2건짜리 페이지를 조회한 실제 로그(PostgreSQL)는 다음과 같다.

```text
Hibernate: select o1_0.id,o1_0.member_id,o1_0.status from orders o1_0 order by o1_0.id offset ? rows fetch first ? rows only
Hibernate: select oi1_0.order_id,oi1_0.id,oi1_0.productName from order_items oi1_0 where oi1_0.order_id = any (?)
Hibernate: select p1_0.order_id,p1_0.id,p1_0.amount from payments p1_0 where p1_0.order_id = any (?)
```

`offset ? rows fetch first ? rows only`는 PostgreSQL에서 LIMIT/OFFSET과 같은 뜻의 표준 SQL 문법이다(MySQL에서는 `limit ?,?`로 나갔다). 페이지 조회 1번, 항목 1번, 결제 1번으로 끝났다. 컬렉션이 두 개인데도 예외가 없다. Spring Data JPA의 `Page`는 전체 건수도 알려 줘야 하므로, 실제 애플리케이션에서는 여기에 전체 건수를 세는 `select count(...)` 쿼리가 하나 더 나간다(첫 페이지의 결과가 페이지 크기보다 적어 전체 건수를 바로 알 수 있으면 생략한다).

## 5. 주의사항

Fetch Join과 Batch Size는 강력하지만 잘못 쓰면 N+1보다 더 큰 문제를 만든다. 이 절은 면접과 실무에서 자주 걸리는 함정 다섯 가지를 다룬다.

### 컬렉션 Fetch Join과 페이징: 메모리에서 페이징한다

가장 위험한 함정이다. 컬렉션을 Fetch Join한 쿼리에 페이징(`setFirstResult`, `setMaxResults` 또는 Spring Data의 `Pageable`)을 걸면, Hibernate는 SQL에서 LIMIT/OFFSET을 빼 버린다. 주문 3건 중 앞의 2건만 달라고 해 본 실제 로그다.

```text
WARN: HHH90003004: firstResult/maxResults specified with collection fetch; applying in memory
Hibernate: select o1_0.id,o1_0.member_id,oi1_0.order_id,oi1_0.id,oi1_0.productName,o1_0.status from orders o1_0 join order_items oi1_0 on o1_0.id=oi1_0.order_id order by o1_0.id
결과 목록 크기: 2
```

SQL 끝에 `offset ... fetch first ...`가 없다. DB에서 조인 결과를 전부 가져온 다음 애플리케이션 메모리에서 앞의 2건을 잘라 냈다는 뜻이고, 경고 문구가 정확히 그 말이다("applying in memory", 메모리에서 적용한다). 주문이 100만 건이면 100만 건과 그 항목 전부를 메모리에 올린 뒤 20건만 쓰고 버린다. 메모리 부족(OOM)으로 서버가 죽을 수도 있다.

Hibernate가 이렇게 하는 이유는 행과 부모의 수가 다르기 때문이다. 조인 결과에서 주문 1은 3행, 주문 2는 2행, 주문 3은 1행이다. "주문 2건"을 원하는데 SQL에서 행 기준으로 `LIMIT 2`를 걸면 주문 1의 항목 2개만 오고, 주문 1의 항목 목록이 잘린 채 엔티티가 만들어진다. 틀린 데이터를 돌려줄 수는 없으니 Hibernate는 전부 읽고 메모리에서 부모 기준으로 자른다.

![컬렉션 Fetch Join의 결과는 주문 하나가 여러 행이라 SQL에서 LIMIT을 걸면 항목이 잘린다. 그래서 Hibernate는 전체를 읽고 메모리에서 자른다](/images/study-db-optimization/03-collection-paging-light.png)
![컬렉션 Fetch Join의 결과는 주문 하나가 여러 행이라 SQL에서 LIMIT을 걸면 항목이 잘린다. 그래서 Hibernate는 전체를 읽고 메모리에서 자른다](/images/study-db-optimization/03-collection-paging-dark.png)

알아 둘 점은 다음과 같다.
- 경고 문구는 버전마다 다르다. Hibernate 5는 `HHH000104: firstResult/maxResults specified with collection fetch; applying in memory!`, Hibernate 6은 위 로그의 `HHH90003004`다. 경고일 뿐이라 테스트는 통과하고 운영에서 데이터가 쌓여야 드러난다.
- `@EntityGraph`로 컬렉션을 가져와도 똑같다. 실측에서 같은 경고와 함께 `left join`에 LIMIT이 없는 SQL이 나갔다.
- 다대일(ToOne) Fetch Join은 문제가 없다. 글과 작성자를 Fetch Join하고 3건만 달라고 하면 SQL에 `offset ? rows fetch first ? rows only`가 그대로 들어갔다. 행 수가 글 수와 같기 때문이다.

실수를 막는 설정이 있다. `hibernate.query.fail_on_pagination_over_collection_fetch=true`(Hibernate 5.2.13부터, 기본값 false)를 켜면 메모리 페이징 대신 예외가 난다.

```text
org.hibernate.HibernateException: setFirstResult() or setMaxResults() specified with collection fetch join (in-memory pagination was about to be applied, but 'hibernate.query.fail_on_pagination_over_collection_fetch' is enabled)
```

해결 방법은 두 가지다.
1. 부모만 페이징하고 컬렉션은 Batch Size로 가져온다. 4절의 "페이징과 함께 사용하는 패턴"이 이 방법이다. 가장 간단하다.
2. 두 단계로 나눈다. 먼저 부모 id만 페이징으로 뽑고(행 수 = 부모 수라서 LIMIT이 정확하다), 그 id들에 대해서만 Fetch Join한다.

```java
// 1단계: 주문 id만 페이징으로 뽑는다
@Query("SELECT o.id FROM Order o WHERE o.status = :status ORDER BY o.createdAt DESC")
List<Long> findIdsByStatus(@Param("status") OrderStatus status, Pageable pageable);

// 2단계: 그 id들의 주문만 항목과 함께 가져온다
@Query("SELECT o FROM Order o JOIN FETCH o.orderItems WHERE o.id IN :ids ORDER BY o.createdAt DESC")
List<Order> findAllWithItemsByIdIn(@Param("ids") List<Long> ids);
```

### MultipleBagFetchException

컬렉션(List) 타입 연관 엔티티를 2개 이상 동시에 fetch join하면 예외가 발생한다.

```java
// 잘못된 예시: List 타입 컬렉션 2개를 동시에 fetch join
@Query("SELECT o FROM Order o JOIN FETCH o.orderItems JOIN FETCH o.payments")
List<Order> findAllWithItemsAndPayments();
// → org.hibernate.loader.MultipleBagFetchException 발생
```

실제로 실행하면 다음 예외가 난다(Hibernate 6.6.11). JPA API를 거치므로 `IllegalArgumentException`으로 한 번 감싸져 나온다.

```text
java.lang.IllegalArgumentException: org.hibernate.loader.MultipleBagFetchException: cannot simultaneously fetch multiple bags: [demo.Order.orderItems, demo.Order.payments]
```

bag은 Hibernate가 쓰는 말로, 순서 정보 없이 중복을 허용하는 컬렉션이다. 순서 컬럼(`@OrderColumn`)이 없는 `List`가 bag으로 취급된다. 실측에서는 `createQuery`는 통과하고 결과를 가져오는 `getResultList`에서 예외가 났다. 쿼리를 실제로 실행할 때 검사하므로, 그 메서드를 처음 부르기 전까지는 드러나지 않는다.

예외가 나는 이유는 두 컬렉션을 한 번에 조인하면 행이 곱하기로 불어나기 때문이다. 주문 1에 항목 3개와 결제 2건이 있으면 조인 결과는 3 × 2 = 6행이다(sqlite3로 실행한 결과).

| order_id | product | payment_id | amount |
|---|---|---|---|
| 1 | 키보드 | 1 | 30000 |
| 1 | 키보드 | 2 | 20000 |
| 1 | 마우스 | 1 | 30000 |
| 1 | 마우스 | 2 | 20000 |
| 1 | 모니터 | 1 | 30000 |
| 1 | 모니터 | 2 | 20000 |

이 6행으로 항목 목록을 만들면 키보드, 키보드, 마우스, 마우스, 모니터, 모니터가 된다. bag은 중복을 허용하므로 "키보드가 원래 두 번 들어 있던 것"인지 "결제 2건과 곱해져서 두 번 나온 것"인지 구분할 수 없다. 그래서 Hibernate는 틀린 결과를 만드는 대신 예외를 던진다.

![컬렉션 두 개를 함께 조인하면 항목 3개와 결제 2건이 곱해져 6행이 된다](/images/study-db-optimization/03-cartesian-product-light.png)
![컬렉션 두 개를 함께 조인하면 항목 3개와 결제 2건이 곱해져 6행이 된다](/images/study-db-optimization/03-cartesian-product-dark.png)

<strong>해결책 1 - Set 타입 사용</strong>

```java
@OneToMany(mappedBy = "order")
private Set<OrderItem> orderItems = new HashSet<>();  // List → Set

@OneToMany(mappedBy = "order")
private Set<Payment> payments = new HashSet<>();
```

Set은 중복을 허용하지 않으므로 카테시안 곱의 중복 행이 자연스럽게 제거된다. 단, 순서가 보장되지 않는다.

::: warning Set은 예외만 없앤다
Set으로 바꾸면 예외는 사라지지만, DB가 돌려주는 행은 여전히 6행(항목 수 × 결제 수)이다. 항목 100개, 결제 10건인 주문 하나가 1,000행이 되고, 주문이 여러 건이면 그 합만큼 네트워크로 받는다. 엔티티로 묶을 때 중복이 걸러질 뿐 전송량과 처리량은 그대로다. 컬렉션이 작다고 확신할 때만 쓴다.
:::

<strong>해결책 2 - 쿼리 분리 + Batch Size</strong>

```java
// fetch join은 하나의 컬렉션에만 적용
@Query("SELECT DISTINCT o FROM Order o JOIN FETCH o.orderItems WHERE o.id IN :ids")
List<Order> findWithItemsByIds(@Param("ids") List<Long> ids);

// payments는 Batch Size로 처리
```

항목은 Fetch Join으로, 결제는 Batch Size로 가져온다. 쿼리는 2번이고 행은 곱해지지 않는다. 실무에서 가장 무난한 방법이다.

### 카테시안 곱 주의

OneToMany fetch join 시 조인 결과로 카테시안 곱이 발생한다.

```sql
-- Order 1건에 OrderItem 3건이면 조인 결과는 3행
SELECT o.*, oi.*
FROM orders o
INNER JOIN order_items oi ON o.id = oi.order_id
WHERE o.id = 1;
-- → 3행 반환 (같은 order가 3번 반복)
```

sqlite3로 실행한 결과는 다음과 같다. 주문 1의 컬럼 값(`order_id`, `status`)이 항목 수만큼 반복된다.

| order_id | status | item_id | product |
|---|---|---|---|
| 1 | PAID | 1 | 키보드 |
| 1 | PAID | 2 | 마우스 |
| 1 | PAID | 3 | 모니터 |

말을 정확히 하면, 컬렉션 하나를 조인할 때 생기는 것은 "부모 행이 자식 수만큼 반복되는 현상"이고, 위 MultipleBagFetchException 절처럼 컬렉션 두 개를 함께 조인할 때 진짜 곱하기(카테시안 곱)가 된다. 어느 쪽이든 부모 컬럼이 반복해서 전송되고, 행 수가 부모 수보다 많아진다는 점이 핵심이다.

JPQL에서 `DISTINCT`를 사용하거나, 결과를 `Set`에 담으면 엔티티 수준에서 중복이 제거된다.

```java
@Query("SELECT DISTINCT o FROM Order o JOIN FETCH o.orderItems")
List<Order> findAllWithItems();
```

3절에서 본 것처럼 Hibernate 6은 이 중복을 자동으로 없애므로 `DISTINCT`가 없어도 결과 목록에 같은 주문이 한 번씩만 들어간다. 다만 중복 제거는 결과를 받은 뒤 메모리에서 일어난다. DB가 반복된 행을 보내는 비용은 줄지 않는다.

### IN 절 최대 개수 제한

Batch Size 사용 시 IN 절에 포함되는 ID 수가 DBMS 제한을 초과하면 안 된다.

| DBMS | IN 절 제한 |
|------|----------|
| MySQL | 제한 없음 (단, 쿼리 길이 max_allowed_packet 이하) |
| PostgreSQL | 제한 없음 (단, 성능상 수백~수천이 적절) |
| Oracle | 1,000개 |

Oracle을 사용하는 경우 `default_batch_fetch_size`를 1,000 이하로 설정해야 한다. 실제로는 100~500 사이가 성능과 안전성 면에서 균형이 맞다.

표의 `max_allowed_packet`은 MySQL이 한 번에 주고받는 패킷(쿼리 문장 포함)의 최대 크기다. Oracle은 IN 목록에 값을 1,000개 넘게 넣으면 오류(ORA-01795)가 난다.

Hibernate 6.6.11에서 실제로 나간 SQL을 보면 이 표를 읽는 감각이 조금 달라진다.
- MySQL: 3절에서 본 것처럼 IN 목록의 `?`가 항상 배치 크기만큼 만들어졌다. 배치 크기가 1,000이면 매번 `?`가 1,000개인 SQL이 나간다는 뜻이다.
- PostgreSQL: IN 목록 대신 배열 파라미터 하나(`= any (?)`)로 보냈다. 자리표시자가 하나라서 IN 목록 길이 걱정이 덜하다. 그래도 한 번에 읽어 메모리에 올리는 행 수는 배치 크기만큼 늘어나므로 무작정 키우지 않는다.

배치 크기가 너무 작으면 쿼리 수가 늘고, 너무 크면 한 번에 읽는 양과 SQL 길이가 커진다. 위 권장대로 100~500에서 시작해 로그와 응답 시간을 보며 조정한다.

## 6. 어떤 전략을 고를까

지금까지의 내용을 상황별 선택 순서로 정리하면 다음 그림과 같다.

![N+1 해결 전략 고르기: 페이징이 필요하면 Batch Size, 아니면 컬렉션이 여러 개인지와 순서가 중요한지에 따라 Fetch Join, Set, 쿼리 분리를 고른다](/images/study-db-optimization/03-strategy-decision-light.png)
![N+1 해결 전략 고르기: 페이징이 필요하면 Batch Size, 아니면 컬렉션이 여러 개인지와 순서가 중요한지에 따라 Fetch Join, Set, 쿼리 분리를 고른다](/images/study-db-optimization/03-strategy-decision-dark.png)

그림을 글로 따라가면 다음과 같다.
1. 먼저 SQL 로그로 N+1이 실제로 생겼는지 확인한다.
2. 페이징이 필요하면 Batch Size를 쓴다. 부모만 페이징하고 연관은 IN으로 묶어 가져온다.
3. 페이징이 필요 없고 함께 가져올 컬렉션이 하나 이하라면 Fetch Join이나 @EntityGraph를 쓴다.
4. 컬렉션이 여러 개라면, 순서가 중요하지 않고 컬렉션이 작을 때만 Set으로 바꾼 뒤 Fetch Join한다. 순서가 중요하거나 컬렉션이 크면 Batch Size를 쓰거나 쿼리를 나눈다.

그림에는 없지만 두 가지를 덧붙인다. 다대일 연관만 함께 가져오면 되는 경우는 페이징이 있어도 Fetch Join을 써도 된다. 화면에 보여 줄 값만 필요하고 엔티티를 고칠 일이 없다면 처음부터 DTO 조회를 쓰는 편이 가장 가볍다.

::: tip 핵심 정리
- N+1은 목록 조회 1번 뒤에 연관 엔티티 조회가 N번 더 나가는 문제다. 쿼리 하나는 빨라도 왕복이 N번이라 데이터가 늘수록 선형으로 느려지고 커넥션을 오래 붙잡는다.
- 원인은 지연 로딩이다. 즉시 로딩(EAGER)으로 바꿔도 JPQL 목록 조회에서는 N+1이 조회 시점으로 옮겨 갈 뿐이다.
- 해결은 "처음에 조인으로 함께"(Fetch Join, @EntityGraph, DTO 조회) 또는 "모아서 한 번에"(Batch Size)다. 일반 JOIN은 연관 엔티티를 채우지 않는다.
- 컬렉션 Fetch Join에 페이징을 걸면 Hibernate가 전부 읽고 메모리에서 자른다. 부모만 페이징하고 컬렉션은 Batch Size로 가져온다.
- `List` 컬렉션 두 개를 함께 Fetch Join하면 MultipleBagFetchException이 난다. 하나만 Fetch Join하고 나머지는 Batch Size로 가져온다. `@BatchSize`는 엔티티 클래스나 컬렉션에 붙인다.
:::

## 다음 챕터

- 다음: [4장 쿼리 리팩토링: 서브쿼리, 페이징, 커버링 인덱스, LATERAL](/study/db-optimization/04-query-refactoring)
