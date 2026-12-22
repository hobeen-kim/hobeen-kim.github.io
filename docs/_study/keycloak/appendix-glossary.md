---
title: "용어 사전"
description: "Keycloak 스터디에 나오는 용어를 분야별로 모아 처음 배우는 사람도 읽을 수 있게 풀어 둔 사전이다."
date: 2026-12-22
tags: [Keycloak, 용어 사전]
glossary: false
prev: /study/keycloak/appendix-troubleshooting
next: /study/keycloak/appendix-references
---

# 용어 사전

본문에서 점선 밑줄이 그어진 낱말을 누르면 그 자리에 짧은 풀이가 뜬다. 이 페이지는 그 풀이를 여덟 분야로 나눠 모두 모은 전체 목록이다. 항목마다 영문 이름과 쉬운 풀이, 더 알아 둘 내용을 적고, 그 용어를 가장 자세히 다루는 장으로 가는 링크를 붙였다. 분야 안에서는 이름 순서로 늘어놓았다.

콘솔의 메뉴와 토큰의 값은 본문에서 코드 글꼴로 적었고, 그런 이름에는 밑줄이 생기지 않는다. `realm-management`나 `Full scope allowed`가 무엇이었는지 흐릿해지면 브라우저의 찾기로 이 페이지에서 이름을 찾는다. 역할이나 권한처럼 평소에도 쓰는 말은 Keycloak에서 쓰는 뜻으로 풀었다.

이름이 같아도 뜻이 다른 말은 따로 적었다. 비밀번호 정책과 클라이언트 정책은 [11장](/study/keycloak/11-authorization-services)에서 말하는 정책과 다른 것이고, [20장](/study/keycloak/20-spi)의 Provider와 [27장](/study/keycloak/27-admin-api)의 Terraform Provider도 이름만 같다.

## 기초

<GlossaryList g="keycloak" cat="basic" />

## Realm과 사용자, 권한

<GlossaryList g="keycloak" cat="realm" />

## 앱과 토큰, 세션

<GlossaryList g="keycloak" cat="client" />

## 로그인 흐름과 바깥 계정

<GlossaryList g="keycloak" cat="login" />

## 테마와 확장

<GlossaryList g="keycloak" cat="extend" />

## 서버 띄우기와 쿠버네티스

<GlossaryList g="keycloak" cat="server" />

## 데이터베이스, 자동화, 감시, 업그레이드

<GlossaryList g="keycloak" cat="ops" />

## OAuth 스터디에서 온 말

[OAuth 스터디](/study/oauth/)에서 이미 풀어 둔 말이다. 이 스터디가 더 자세히 다루는 것은 이쪽 장으로, 나머지는 그쪽 장으로 링크를 걸었다.

<GlossaryList g="keycloak" cat="oauth" />
