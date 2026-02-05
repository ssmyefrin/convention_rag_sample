# 2. API Layer Rules (Controller & Response)

## API URL 명명 규칙

### 기본 원칙
- 리소스 표현: 복수형 명사 사용 (/users, /orders)
- 하위 리소스: /users/{userId}/orders
- 동사 사용 금지: URI에 get, create 포함 금지
- 표기법: 소문자 + 하이픈(-) 사용 (CamelCase, SnakeCase 금지)
- 버전 명시: /api/v1/... 형태 사용

### 전역 API Prefix 설정 (WebMvcConfig)
- 모든 `@RestController`에 `/api/v1` prefix가 자동 적용됩니다.
- Controller에서는 리소스 경로만 작성합니다.
  - Controller 선언: `@RequestMapping("/users")`
  - 실제 API URL: `/api/v1/users`
- 설정 위치: `global/config/WebMvcConfig`

```java
@Configuration
public class WebMvcConfig implements WebMvcConfigurer {

    @Override
    public void configurePathMatch(PathMatchConfigurer configurer) {
        configurer.addPathPrefix("/api/v1", HandlerTypePredicate.forAnnotation(RestController.class));
    }
}
```

### HTTP 메서드 사용 기준
- 조회 (목록): GET /api/v1/users
- 조회 (단건): GET /api/v1/users/{id}
- 생성: POST /api/v1/users
- 수정: PUT /api/v1/users/{id} 또는 PATCH /api/v1/users/{id}
- 삭제: DELETE /api/v1/users/{id}
- 예외: 로그인/로그아웃 등 행위성 처리는 POST /users/login 허용

## 예외 처리 및 공통 응답 가이드

### 공통 응답 포맷 (ApiResult)
모든 API는 ApiResult 형식으로 응답합니다.
- 필드: success(boolean), code(int), message(string), data(object), timestamp(LocalDateTime)

#### 단건 응답 예시 (200 OK)
{
  "success": true,
  "code": 200,
  "message": "success",
  "data": { ... },
  "timestamp": "2026-01-31T10:30:00"
}

#### 리스트 응답 예시
{
  "success": true,
  "code": 200,
  "message": "success",
  "data": { "list": [ ... ] },
  "timestamp": "2026-01-31T10:30:00"
}

#### 페이징 응답 예시
{
  "success": true,
  "code": 200,
  "data": {
      "content": [ ... ],
      "pageInfo": {
          "page": 1,
          "size": 10,
          "totalElements": 5,
          "totalPages": 1
      }
   }
}

### PageResult 사용 규칙 (페이징 API)

목록 조회 API에서 **Spring Data `Page<T>`** 를 그대로 노출하지 않고, **`PageResult<T>`** 로 감싸서 응답합니다.

#### 규칙
- **클래스:** `global/common/PageResult`
- **용도:** 페이징된 목록 API의 `data` 타입으로 사용 (`ApiResult<PageResult<ItemResponse>>`)
- **구조:** `content`(List\<T\>), `pageInfo`(page, size, totalElements, totalPages)
- **생성:** `PageResult` 생성자는 `Page<T>`를 받아 content와 pageInfo를 자동 구성

#### Controller 사용 예시
```java
@GetMapping
public ApiResult<PageResult<NoticeListResponse>> getList(
        @ParameterObject @PageableDefault(size = 10, sort = "id", direction = Sort.Direction.DESC) Pageable pageable) {
    Page<NoticeListResult> result = noticeQueryService.getList(pageable);
    PageResult<NoticeListResponse> pageResult = new PageResult<>(
            result.map(NoticeListResponse::from)
    );
    return ApiResult.ok(pageResult);
}
```

#### 주의사항
- `Pageable` 파라미터에는 Swagger 기본값 표시를 위해 **`@ParameterObject`** 를 붙입니다.
- 정렬 파라미터는 **`sort=id,desc`** 형태로 전달합니다. (배열 형태 `["id"]` 는 사용하지 않음)
- QueryService는 `Page<Result>` 를 반환하고, Controller에서 `PageResult<Response>` 로 변환할 때 `result.map(Response::from)` 으로 매핑합니다.


### 예외 처리 방식

모든 예외는 `@RestControllerAdvice`를 통한 **글로벌 예외 처리**를 기본으로 합니다.  
단, 복구 가능한 상황이나 외부 시스템 호출 등에서는 로컬 `try-catch`를 적절히 병행하여 사용합니다.

#### 글로벌 예외 처리 규칙
1. 핸들러 클래스명은 `GlobalExceptionHandler`로 지정합니다.
2. 모든 예외 응답은 `ApiResult.nok()` 메서드를 사용하여 통일된 포맷(`code`, `message`, `success=false`)으로 반환합니다.
3. **중요:** `GlobalExceptionHandler`에서 처리하는 **모든 예외는 반드시 로그를 남겨야 합니다.** (디버깅 및 모니터링 목적)
   - 비즈니스 예외: `log.warn()` 사용
   - 시스템 예외: `log.error()` 사용 (스택트레이스 포함)
4. **Validation 에러 메시지 병합:** `MethodArgumentNotValidException` 처리 시 첫 번째 에러만 반환하지 않고, **모든 필드 에러를 Stream으로 합쳐서** 반환합니다. (클라이언트가 한 번에 모든 오류를 확인할 수 있도록)

#### 코드 예시 (GlobalExceptionHandler)
```java
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    // 1. 커스텀 비즈니스 예외 처리
    @ExceptionHandler(CommonException.class)
    public ResponseEntity<ApiResult<Void>> handleCustomException(CommonException e) {
        log.warn("CustomException: {}", e.getErrorCode().getMessage());
        return ResponseEntity
                .status(e.getErrorCode().getHttpStatus())
                .body(ApiResult.nok(e.getErrorCode()));
    }

    // 2. 나머지 모든 시스템 예외 처리
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ApiResult<Void>> handleException(Exception e) {
        log.error("UnhandledException: ", e);
        return ResponseEntity
                .status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(ApiResult.nok(SampleErrorCode.COMMON_SYSTEM_ERROR));
    }

    // 3. Validation 예외 처리
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ApiResult<?>> handleValidationException(MethodArgumentNotValidException e) {
        String errorMessage = e.getBindingResult().getFieldErrors().stream()
                .map(error -> error.getField() + ": " + error.getDefaultMessage())
                .collect(Collectors.joining(", "));
        log.warn("Validation Error: {}", errorMessage);
        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(ApiResult.nok(SampleErrorCode.INVALID_INPUT_VALUE, errorMessage));
    }
}
```

### 공통 에러 코드
비즈니스 및 시스템 예외는 `CommonErrorCode` 인터페이스와 이를 구현한 `enum`으로 정의합니다.

**작성 규칙:**
1. `CommonErrorCode` 인터페이스를 생성하여 에러 코드의 규격을 잡습니다.
2. 각 도메인별(또는 전역)로 `enum`을 만들어 이 인터페이스를 구현(implements)합니다.

**코드 예시:**
```java
public interface CommonErrorCode {
    HttpStatus getHttpStatus(); // HTTP 응답용
    int getCode();              // 내부 관리용 (9999 등)
    String getMessage();        // 사용자 출력 메시지
}

@Getter
@AllArgsConstructor
public enum SampleErrorCode implements CommonErrorCode {
    /** 사용자 관련 에러 **/
    USER_NOT_FOUND(HttpStatus.NOT_FOUND, 6000, "존재하지 않는 사용자입니다."),
    DUPLICATE_USERNAME(HttpStatus.CONFLICT, 6002, "이미 존재하는 아이디입니다."),
    
    /** 공통 에러 **/
    INVALID_INPUT_VALUE(HttpStatus.BAD_REQUEST, 7000, "입력값 오류 입니다."),
    
    /** 시스템 에러 **/
    COMMON_SYSTEM_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, 9999, "일시적인 시스템 오류입니다.");
    
    private final HttpStatus httpStatus;
    private final int code;
    private final String message;
}
```

### 비즈니스 예외 클래스 (CommonException)
```java
@Getter
public class CommonException extends RuntimeException {
    private final CommonErrorCode errorCode;

    public CommonException(CommonErrorCode errorCode) {
        super(errorCode.getMessage());
        this.errorCode = errorCode;
    }
}
```

### 사용 예시
```java
throw new CommonException(SampleErrorCode.USER_NOT_FOUND);
```

## API 명세 및 문서화 (Swagger)

### 작성 원칙
- 모든 Public API에는 @Operation 및 @Schema 명시
- 요청/응답 DTO 필드에 @Schema(description, example) 작성
- 내부 전용 API는 @Hidden으로 숨김 처리

### 시스템 주입 파라미터 숨김 처리
- `@CurrentUserId` 같은 시스템이 자동 주입하는 파라미터는 Swagger 문서에 노출하지 않습니다.
- 커스텀 어노테이션에 `@Parameter(hidden = true)`를 메타 어노테이션으로 포함시켜 자동 숨김 처리합니다.

```java
@Target(ElementType.PARAMETER)
@Retention(RetentionPolicy.RUNTIME)
@Parameter(hidden = true)  // Swagger 문서에서 숨김
@AuthenticationPrincipal(expression = "username")
public @interface CurrentUserId {
}
```

### 어노테이션 가이드
- Controller: @Tag(name = "그룹명", description = "설명")
- Method: @Operation(summary = "설명"), @ApiResponse(responseCode = "200")

### 코드 예시
```java
@RestController
@RequestMapping("/users")
@RequiredArgsConstructor
@Tag(name = "User API", description = "회원 가입, 로그인 및 유저 관리")
public class UserController {

    @Operation(summary = "회원가입", description = "아이디, 비밀번호, 이름을 받아 새로운 사용자를 등록합니다.")
    @ApiResponses(value = {
            @ApiResponse(responseCode = "200", description = "회원가입 성공"),
            @ApiResponse(responseCode = "400", description = "입력값 검증 실패"),
            @ApiResponse(responseCode = "409", description = "이미 존재하는 아이디")
    })
    @PostMapping("/signup")
    public ApiResult<Void> signUp(@RequestBody @Valid SignUpRequest request) {
        userService.signUp(userWebMapper.toCommand(request));
        return ApiResult.ok();
    }
}
```
