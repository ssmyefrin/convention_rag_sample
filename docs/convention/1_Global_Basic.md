# 1. Global Basic Rules (기본 코딩 규칙)

## 개발 환경
- 언어: Java 21
- 프레임워크: Spring Boot 3.x
- 빌드: Gradle

## 네이밍 규칙

### 클래스/인터페이스
- 클래스명: PascalCase
- 파일명은 클래스명과 동일

### 메서드/변수
- 메서드명: camelCase (동사 + 목적어)
- 변수명: camelCase
- 상수명: UPPER_SNAKE_CASE
- boolean: `is`, `has`, `can` prefix 사용

## 패키지 구조
- 전역 공통 기능은 `global` 하위로 관리
- 도메인 패키지는 `controller`, `application`, `domain`, `infrastructure` 구조

### 예시
```
com.company.project
├─ global/
│  ├─ config/
│  ├─ error/
│  └─ security/
└─ user/
   ├─ controller/
   ├─ application/
   ├─ domain/
   └─ infrastructure/
```

## 아키텍처 원칙
- Layered 구조로 레이어 간 책임 분리
- `domain`: 비즈니스 로직 + Reader/Store 인터페이스
- `infrastructure`: DB 접근 구현체

## 로그 정책
- `@Slf4j` 사용
- `warn`: 비즈니스 예외
- `error`: 시스템 예외 (스택트레이스 포함)
- 민감 정보(비밀번호, 토큰 등) 로깅 금지

## Security 설정
- 인증 제외 URL은 `SecurityConfig`의 화이트리스트 상수에서 중앙 관리
- 새로운 Public API 추가 시 반드시 화이트리스트에 등록