# 3. Business Layer Rules (Service & Logic)

## 1. 기본 규칙
- 비즈니스 로직은 Service 계층(또는 Domain 모델)에서 처리합니다.
- Controller는 다음만 담당합니다.
  - 요청 DTO 바인딩 및 `@Valid` 검증
  - 인증 사용자 정보 추출(예: @CurrentUserId)
  - Request → Command 변환 (WebMapper 사용)
  - Service 호출
  - `ApiResult`로 응답 래핑
- Controller에 비즈니스 규칙(상태 변경, 정책 판단, 저장/조회 흐름)을 넣지 않습니다.

---

## 2. 트랜잭션 관리 (@Transactional)
- 데이터 변경(CUD)이 발생하는 메서드에만 `@Transactional`을 메서드 레벨로 명시합니다.
- 조회 전용 서비스는 별도 QueryService로 분리하고 `@Transactional(readOnly = true)`를 클래스 레벨에 적용합니다.
- 전파/격리/timeout 등 특수 옵션이 필요하면 반드시 메서드 레벨에서 명시합니다.

### 권장 패턴 (CQRS 지향)

| 구분 | 클래스 네이밍 | 트랜잭션 적용 | 예시 |
|---|---|---|---|
| 명령(CUD) 서비스 | `{Domain}Service` | 메서드별 `@Transactional` | `UserService`, `OrderService` |
| 조회(Read) 서비스 | `{Domain}QueryService` | 클래스 레벨 `@Transactional(readOnly = true)` | `UserQueryService`, `OrderQueryService` |

```java
// 명령 서비스: {Domain}Service - 메서드별 @Transactional
@Service
@RequiredArgsConstructor
public class UserService {  // 예: OrderService, ProductService 등
    @Transactional
    public void signUp(SignUpCommand command) { /* ... */ }
    
    @Transactional
    public void withdraw(String username) { /* ... */ }
}

// 조회 서비스: {Domain}QueryService - 클래스 레벨 readOnly
@Service
@Transactional(readOnly = true)  // 클래스 레벨에 적용
@RequiredArgsConstructor
public class UserQueryService {  // 예: OrderQueryService, ProductQueryService 등
    public UserInfoResult getUserInfo(String username) { /* ... */ }
    public List<UserInfoResult> getUsers() { /* ... */ }
}
```

### Self-invocation 주의 (트랜잭션 자가 호출)
- **문제**: 같은 클래스 내부 메서드를 호출하면 트랜잭션 AOP가 적용되지 않습니다.
- **원인**: Spring AOP는 프록시 기반이므로, 내부 호출 시 프록시를 거치지 않고 `this`로 직접 호출됩니다.
- **해결책**: 트랜잭션이 필요한 로직은 별도 Bean(Service)으로 분리합니다.

```java
// ❌ 잘못된 예시 - 내부 호출 시 @Transactional 무시됨
@Service
public class OrderService {
    public void process() {
        this.saveOrder();  // 트랜잭션 적용 안 됨!
    }
    
    @Transactional
    public void saveOrder() { /* ... */ }
}

// ✅ 올바른 예시 - 별도 Bean으로 분리
@Service
@RequiredArgsConstructor
public class OrderService {
    private final OrderStoreService orderStoreService;
    
    public void process() {
        orderStoreService.saveOrder();  // 프록시 통해 호출, 트랜잭션 적용됨
    }
}
```

---

## 3. 비즈니스 로직 위치 (DDD - Rich Domain Model)

### 3.1 원칙
- Domain Model (순수 Java 객체)
  - 핵심 비즈니스 로직, 상태 변경, 유효성 검증을 담당합니다.
  - 외부 시스템 호출, Repository 접근을 직접 하지 않습니다.
  - 불변 객체로 설계하고 `toBuilder()` 패턴으로 상태 변경합니다.
- Service
  - 트랜잭션 관리
  - 도메인 객체 조회/저장 (Reader/Store 인터페이스 사용)
  - 여러 도메인 간 흐름 제어(Orchestration)
  - 외부 시스템 호출/후속 처리(결제/알림 등) 조합

### 3.2 금지 사항
- Service에서 엔티티 Setter로 상태를 직접 변경하지 않습니다.
  - 예: `user.setStatus(DELETED)` (금지)
- 엔티티에 의미 있는 행위 메서드를 만들고 호출합니다.
  - 예: `user.withdraw()` (권장)

### 3.3 코드 예시

```java
// Domain Model - 비즈니스 로직을 가짐 (스스로 검증하고 변경함)
@Getter
@Builder(toBuilder = true)
public class User {
    private final Long id;
    private final String username;
    private final String password;
    private final UserStatus status;

    public User withdraw() {
        if (this.status == UserStatus.DELETED) {
            throw new CommonException(SampleErrorCode.ALREADY_WITHDRAWN);
        }
        return this.toBuilder()
                .status(UserStatus.DELETED)
                .build();
    }
    
    public boolean isActive() {
        return status == UserStatus.ACTIVE;
    }
}

// Service - 도메인을 가져와서 시키기만 함 (오케스트레이션)
@Service
@RequiredArgsConstructor
public class UserService {
    private final UserReader userReader;
    private final UserStore userStore;

    @Transactional
    public void withdraw(String username) {
        User user = userReader.getByUsername(username);
        User withdrawnUser = user.withdraw(); // 도메인 로직 호출
        userStore.softDelete(withdrawnUser);
    }
}
```

---

## 4. DTO 규칙

### 4.1 원칙
- Entity를 Controller(Presentation Layer)까지 노출하지 않습니다.
- 데이터 교환은 반드시 DTO를 통해 수행합니다.
- DTO는 Java record를 사용하여 불변으로 관리합니다.

### 4.2 변환 방식 규칙

| 변환 방향 | 방식 | 이유 |
|---|---|---|
| Request → Command | `WebMapper.toCommand()` | Controller에서 추가 정보 주입 필요 (예: `@CurrentUserId`) |
| Result → Response | `Response.from(result)` | 단순 1:1 매핑, 외부 의존성 불필요 |
| Domain → Result | `Result.from(domain)` | 단순 1:1 매핑, 외부 의존성 불필요 |

**왜 비대칭인가?**
- **Request → Command**: Request만으로 Command가 완성 안 되는 경우가 많음 (인증 정보, 경로 변수 등 추가 주입)
- **Result → Response**: Result 혼자서 Response 완성 가능, 굳이 Bean 만들 필요 없음

```java
// Request → Command: WebMapper 사용 (외부 컨텍스트 주입)
userService.signUp(userWebMapper.toCommand(request));
userService.updateInfo(userWebMapper.toCommand(username, request));  // username 주입

// Result → Response: static from() 사용 (자기 완결)
return ApiResult.ok(UserInfoResponse.from(result));
return ApiResult.ok(LoginResponse.from(result));
```

### 4.3 패키지 및 클래스 구조

| 계층 | 패키지 위치 | 용도 |
|---|---|---|
| Controller | `{domain}/controller/dto/` | Request/Response DTO |
| Controller | `{domain}/controller/mapper/` | Request → Command 변환 |
| Service | `{domain}/application/command/` | Service 입력 Command |
| Service | `{domain}/application/dto/` | Service 출력 Result |

### 4.4 작성 원칙

| 구분 | 역할 | 형식 | 비고 |
|---|---|---|---|
| Request | 입력값 검증 | `record` + Validation(`@NotBlank` 등) + `@Schema` | Controller DTO |
| Response | 응답 데이터 전달 | `record` + `@Schema` + `static from()` 메서드 | Controller DTO |
| Command | Service 입력 | `record` | Application 계층 |
| Result | Service 출력 | `record` + `static from()` 메서드 | Application 계층 |

### 4.5 코드 예시

#### Request DTO (Controller 입력)
```java
@Schema(description = "회원가입 요청")
public record SignUpRequest(
        @NotBlank @Schema(description = "사용자 아이디", example = "abc1234") 
        String username,

        @NotBlank @Schema(description = "비밀번호") 
        String password,

        @NotBlank @Schema(description = "사용자 이름", example = "홍길동") 
        String displayName,

        @Email @Schema(description = "이메일", example = "dev@gmail.com") 
        String email) {
}
```

#### Command DTO (Service 입력)
```java
public record SignUpCommand(
        String username,
        String password,
        String displayName,
        String email) {
}
```

#### WebMapper (Request → Command 변환)

**규칙:**
- Controller에서 `new SignUpCommand(...)` 직접 생성 **금지**
- 변환 로직은 반드시 `WebMapper`를 통해 격리합니다.
- 이유:
  - 변환 로직 중앙화 (한 곳에서 관리)
  - 테스트 용이성 (Mapper만 단위 테스트 가능)
  - 변경 시 영향 범위 최소화

```java
// ❌ 금지 - Controller에서 직접 Command 생성
@PostMapping("/signup")
public ApiResult<Void> signUp(@RequestBody @Valid SignUpRequest request) {
    userService.signUp(new SignUpCommand(  // 이렇게 하지 마세요!
            request.username(),
            request.password(),
            request.displayName(),
            request.email()));
    return ApiResult.ok();
}

// ✅ 권장 - WebMapper 사용
@PostMapping("/signup")
public ApiResult<Void> signUp(@RequestBody @Valid SignUpRequest request) {
    userService.signUp(userWebMapper.toCommand(request));
    return ApiResult.ok();
}
```

**WebMapper 구현:**
```java
@Component
public class UserWebMapper {
    public SignUpCommand toCommand(SignUpRequest request) {
        return new SignUpCommand(
                request.username(),
                request.password(),
                request.displayName(),
                request.email());
    }
    
    public UpdateUserCommand toCommand(String username, UpdateUserRequest request) {
        return new UpdateUserCommand(
                username,
                request.displayName(),
                request.email());
    }
}
```

#### Response DTO (Controller 출력)
```java
public record UserInfoResponse(
        @Schema(description = "로그인 아이디", example = "abc1234") String username,
        @Schema(description = "사용자 이름", example = "홍길동") String displayName,
        @Schema(description = "이메일", example = "dev@gmail.com") String email,
        @Schema(description = "권한", example = "USER") UserRole role) {
        
    public static UserInfoResponse from(UserInfoResult result) {
        return new UserInfoResponse(
                result.username(),
                result.displayName(),
                result.email(),
                result.role());
    }
}
```

#### Result DTO (Service 출력)
```java
public record UserInfoResult(
        String username,
        String displayName,
        String email,
        UserRole role) {
        
    public static UserInfoResult from(User user) {
        return new UserInfoResult(
                user.getUsername(),
                user.getDisplayName(),
                user.getEmail(),
                user.getRole());
    }
}
```

---

## 5. 예외 처리 (Exception Handling)

### 5.1 원칙
- 비즈니스 로직 수행 중 발생하는 예외는 `CommonException`으로 명시적으로 처리합니다.
- 에러 메시지는 하드코딩하지 않고 `ErrorCode enum`으로 관리합니다.
- 성공 응답의 `ApiResult.code`는 `200`으로 통일합니다.
- 실패 응답의 `ApiResult.code`는 에러코드의 내부 코드(`int`)로 설정합니다.
- HTTP Status는 에러코드에 명시하고 예외 핸들러에서 매핑합니다.

### 5.2 사용 예시
```java
// Domain에서 예외 발생
public User withdraw() {
    if (this.status == UserStatus.DELETED) {
        throw new CommonException(SampleErrorCode.ALREADY_WITHDRAWN);
    }
    return this.toBuilder().status(UserStatus.DELETED).build();
}

// Service에서 예외 발생
public void login(LoginCommand command) {
    User user = userReader.getByUsername(command.username());
    if (!user.isActive()) {
        throw new CommonException(SampleErrorCode.USER_NOT_ACTIVE);
    }
    // ...
}
```
