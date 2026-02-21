# 3. Business Layer Rules (Service & Logic)

## 1. 기본 규칙
- 비즈니스 로직은 Service 계층 또는 Domain 모델에서 처리
- Controller 역할: 요청 바인딩 → Command 변환 → Service 호출 → 응답 래핑
- Controller에 비즈니스 규칙 포함 금지

## 2. 트랜잭션 관리
- 데이터 변경(CUD) 메서드에만 `@Transactional` 명시
- 조회 전용 서비스는 `QueryService`로 분리하고 클래스 레벨에 `@Transactional(readOnly = true)` 적용

### CQRS 패턴
| 구분 | 클래스 네이밍 | 트랜잭션 |
|---|---|---|
| 명령(CUD) | `{Domain}Service` | 메서드별 `@Transactional` |
| 조회(Read) | `{Domain}QueryService` | 클래스 레벨 `readOnly = true` |

## 3. 비즈니스 로직 위치 (DDD)
- **Domain Model**: 핵심 비즈니스 로직, 상태 변경, 유효성 검증 담당
- **Service**: 트랜잭션 관리, 도메인 객체 조회/저장, 외부 시스템 호출 조합
- Entity에 직접 Setter로 상태 변경 금지 → 도메인 행위 메서드 호출 방식 사용

## 4. DTO 규칙

### 변환 방향
| 변환 | 방식 |
|---|---|
| Request → Command | `WebMapper.toCommand()` |
| Result → Response | `Response.from(result)` |
| Domain → Result | `Result.from(domain)` |

### DTO 종류
| 구분 | 역할 | 위치 |
|---|---|---|
| Request | 입력값 검증 | `{domain}/controller/dto/` |
| Response | 응답 데이터 전달 | `{domain}/controller/dto/` |
| Command | Service 입력 | `{domain}/application/command/` |
| Result | Service 출력 | `{domain}/application/dto/` |

- DTO는 Java `record`를 사용하여 불변으로 관리
- Controller에서 직접 Command 생성 금지 → `WebMapper` 사용

## 5. 예외 처리
- 비즈니스 예외는 `CommonException`으로 명시적 처리
- 에러 메시지 하드코딩 금지 → `ErrorCode enum`으로 관리
