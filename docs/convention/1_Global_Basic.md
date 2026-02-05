# 1. Global Basic Rules (기본 코딩 규칙)

## 개발 환경
- 언어: Java 21
- 프레임워크: Spring Boot 3.4.2
- 스타일 기준: Google Java Style
- IDE 권장: IntelliJ IDEA
- 빌드: Gradle

### 클래스/인터페이스/파일
- 클래스명: PascalCase
- 하나의 파일에는 하나의 클래스만 선언
- 내부 클래스는 필요한 경우에만 작성
- 파일명은 클래스명과 동일
- 메인 클래스 네이밍: `{프로젝트명}Application` (예: `SampleAppApplication`)

### 메서드/변수
- 메서드명: `calculateSum()` (동사 + 목적어)
- 변수명: `userName`, `orderList` (camelCase)
- 상수명: `MAX_RETRY_COUNT` (UPPER_SNAKE_CASE)
- boolean: `isActive`, `hasPermission`, `canAccess` (상태/권한 Prefix 명확히 사용)

### 네이밍 컨벤션 (Repository / Query Method)
- Repository 인터페이스: `{도메인}JpaRepository` (예: `UserJpaRepository`)
- Spring Data JPA 메서드:
  - 조회: `findBy*`
  - 존재 여부: `existsBy*`
- 회원가입/등록 흐름 메서드: `signUp` (프로젝트 표준 명칭으로 고정)

## 패키지 및 클래스 구조
- 모든 패키지명은 소문자 + 도메인 기반으로 구성합니다.
- 전역 공통 기능은 `global` 하위로 관리합니다. (예: `global/config`, `global/security`)
- 도메인 패키지는 최소 `{domain}/controller`, `{domain}/application`, `{domain}/infrastructure` 구조를 갖춥니다.
- DDD/Layered 기반 확장 구조는 아래 예시를 따릅니다.


### 예시 구조
com.company.project
├─ global/                         (전역 공통 기능)
│  ├─ common/                      (공통 응답객체, BaseEntity, 유틸)
│  ├─ config/                      (스프링 설정 클래스)
│  ├─ error/                       (예외, 에러코드)
│  └─ security/                    (인증/인가)
│     └─ jwt/                      (JWT 관련 상수/필터/유틸 등)
├─ order/                          (주문 도메인)
│  ├─ controller/                  (프레젠테이션 계층)
│  │  ├─ dto/                      (Request/Response DTO)
│  │  └─ mapper/                   (Web 매핑 클래스)
│  ├─ application/                 (애플리케이션 서비스 계층)
│  │  ├─ command/                  (Command DTO)
│  │  └─ dto/                      (Service 응답 DTO)
│  ├─ domain/                      (도메인 모델, Reader/Store 인터페이스)
│  └─ infrastructure/              (데이터 접근 계층)
│     ├─ entity/                   (JPA Entity)
│     └─ mapper/                   (Entity 매퍼)
└─ user/                           (사용자 도메인)
   ├─ controller/
   ├─ application/
   ├─ domain/
   └─ infrastructure/

## 아키텍처 원칙 (Architecture Principles)
- **Layered / Hexagonal 지향:** 레이어 간 책임 분리 및 의존 방향을 엄격히 통제합니다.
- **인터페이스와 구현체 분리**
  - `domain`: 도메인 규칙 + 인터페이스(`Reader`, `Store`) 중심
  - `infrastructure`: DB/외부 연동 구현체(예: `*Impl`) 및 프레임워크 의존 코드
- **불변성 지향**
  - DTO/응답 모델은 기본적으로 불변 구조를 지향합니다.
  - 가능하면 **Record**를 활용하여 사이드 이펙트를 최소화합니다. (단, JPA Entity에는 무리하게 적용하지 않음)

## 설정 규칙 (application.yml)
- 설정 파일은 최상위 키로 `spring` 및 `jwt` 네임스페이스를 사용합니다.
- DB/JPA 설정은 `spring.datasource.*`, `spring.jpa.*` 에서 관리합니다.
- JWT 설정은 `jwt.*` 최상위 네임스페이스로 유지합니다. (`spring.*` 아래로 섞지 않음)

## 주석 및 문서화 규칙

### 클래스 주석
- 클래스에는 작성자, 버전, 생성일 등을 포함한 메타 정보를 작성합니다.
- 템플릿:
/**
 * ${NAME}
 *
 * @author ${USER}
 * @version 1.0
 * @since ${DATE}
 */

### 메서드 주석
- JavaDoc 형식으로 파라미터, 반환값, 예외 정보를 명확히 기술합니다.
/**
 * 사용자 ID로 사용자 정보를 조회한다.
 *
 * @param userId 사용자 ID
 * @return 사용자 정보 DTO
 * @throws UserNotFoundException
 */


## 상수 및 열거형(enum) 관리 규칙

### 상수 클래스 (Constants)
- 공통 상수: `global/common/constants`
- 도메인 상수: `{domain}/constants`
- 선언 규칙:
  - `public static final` 로 선언
  - `private` 생성자를 통해 인스턴스화 방지
- 네이밍 규칙:
  - `Constants` 클래스명은 `{기능}Constants` 형식 사용  
    - 예: `JwtConstants`

### enum 관리 (Enums)
- 도메인에 속한 enum은 `domain` 패키지에 위치
- enum 값 네이밍:
  - `UPPER_SNAKE_CASE` 사용


## 로그 정책 (Logging)
- 로깅 어노테이션: `@Slf4j` 사용

### 레벨 기준
- `debug`: 로컬/개발 환경에서 흐름 추적용
- `info`: 중요 비즈니스 이벤트 (신중히 사용)
- `warn`: 비즈니스 예외, Validation 오류 등 예상 가능한 예외
- `error`: 시스템 예외, 장애 (반드시 스택트레이스 포함)

### 금지/주의 항목
- `trace` 사용 지양
- 민감 정보 로깅 금지:
  - 비밀번호, 주민번호 등 개인정보
  - 토큰 원문(Access/Refresh Token 등)
  - 인증/인가 관련 비밀키, 세션 식별자 등


## Security 설정 규칙

### 인증 제외 URL 중앙 관리 (화이트리스트)
- 인증 없이 접근 가능한 URL은 `SecurityConfig`의 `AUTH_WHITELIST` 상수 배열에서 **한 곳에서만** 관리합니다.
- Controller에서 `@PermitAll`, `@PreAuthorize("permitAll()")` 등으로 산발적으로 관리하지 않습니다.
- 새로운 Public API 추가 시 반드시 `AUTH_WHITELIST`에 등록합니다.

```java
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
public class SecurityConfig {

    // 인증 없이 접근 가능한 URL 리스트 (화이트리스트)
    private static final String[] AUTH_WHITELIST = {
            "/api/v1/users/signup",
            "/api/v1/users/login",
            "/api/v1/users/check/**",
            "/v3/api-docs/**",
            "/swagger-ui/**",
            "/swagger-ui.html",
            "/h2-console/**",
            "/favicon.ico",
            "/error"
    };

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        return http
                // ...
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers(AUTH_WHITELIST).permitAll()
                        .anyRequest().authenticated()
                )
                // ...
                .build();
    }
}
```