# 2. API Layer Rules (Controller & Response)

## API URL 명명 규칙
- 리소스 표현: 복수형 명사 (`/users`, `/orders`)
- 하위 리소스: `/users/{userId}/orders`
- URI에 동사 사용 금지 (get, create 등)
- 소문자 + 하이픈(-) 표기
- 버전 명시: `/api/v1/...`
- 전역 prefix(`/api/v1`)는 설정 파일에서 자동 적용

### HTTP 메서드
- 목록 조회: `GET /api/v1/users`
- 단건 조회: `GET /api/v1/users/{id}`
- 생성: `POST /api/v1/users`
- 수정: `PUT` 또는 `PATCH /api/v1/users/{id}`
- 삭제: `DELETE /api/v1/users/{id}`

## 공통 응답 포맷 (ApiResult)
모든 API는 `ApiResult` 형식으로 응답합니다.
- 필드: `success`, `code`, `message`, `data`, `timestamp`

### 응답 예시
```json
{
  "success": true,
  "code": 200,
  "message": "success",
  "data": { ... },
  "timestamp": "2026-01-01T10:00:00"
}
```

### 페이징 응답
- `Page<T>` 를 직접 노출하지 않고 `PageResult<T>` 로 감싸서 응답
- 구조: `content`(목록), `pageInfo`(page, size, totalElements, totalPages)

## 예외 처리
- 모든 예외는 `@RestControllerAdvice` 기반 글로벌 핸들러에서 처리
- 비즈니스 예외: `log.warn()` + `ApiResult.nok()` 반환
- 시스템 예외: `log.error()` + 500 반환
- Validation 에러: 모든 필드 에러를 합쳐서 반환

### 에러 코드
- `CommonErrorCode` 인터페이스를 구현한 `enum`으로 관리
- 필드: `httpStatus`, `code`(내부 코드), `message`

## Swagger 문서화
- 모든 Public API에 `@Operation`, `@Schema` 명시
- 요청/응답 DTO 필드에 `@Schema(description, example)` 작성
- 내부 전용 API는 `@Hidden` 처리
- 시스템 주입 파라미터(예: `@CurrentUserId`)는 `@Parameter(hidden = true)` 처리
