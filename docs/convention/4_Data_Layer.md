# 4. Data Layer Rules (Repository & Entity)

## 1. 아키텍처 개요
Domain과 Infrastructure를 분리하는 구조를 채택합니다.

| 계층 | 패키지 | 역할 |
|---|---|---|
| Domain | `{domain}/domain/` | 순수 Java 객체 (Domain Model) |
| Domain | `{domain}/domain/` | Reader/Store 인터페이스 |
| Infrastructure | `{domain}/infrastructure/` | JPA Entity, Repository, 구현체 |

## 2. Domain Model 작성 규칙
- JPA 어노테이션 없는 순수 Java 객체
- `@Getter`, `@Builder(toBuilder = true)` 사용
- 상태 변경 시 `toBuilder()`로 새 객체 반환 (불변)
- 비즈니스 로직은 Domain Model에 위치

## 3. Reader/Store 인터페이스
- Service는 Repository를 직접 사용하지 않고 Reader/Store 인터페이스로 접근
- **Reader**: 조회 전용 인터페이스 (domain 계층)
- **Store**: 저장/수정/삭제 인터페이스 (domain 계층)
- 구현체는 Infrastructure 계층에 위치

## 4. JPA Entity 작성 규칙
- 모든 Entity는 `BaseEntity` 상속 (생성/수정일 자동 관리)
- `@Getter` 사용, `@Setter` 사용 금지
- 기본 생성자: `@NoArgsConstructor(access = AccessLevel.PROTECTED)`
- Lombok `@Data` 사용 금지 (순환참조 위험)

### BaseEntity
- `@MappedSuperclass` + `@EntityListeners(AuditingEntityListener.class)`
- 필드: `createdAt`, `updatedAt`, `createdBy`, `updatedBy`

## 5. equals / hashCode / toString
- 연관관계 필드를 `equals/hashCode`에 포함하지 않음
- 연관관계가 많은 Entity에 `toString` 자동 생성 지양 (순환 참조 위험)

## 6. 연관관계 규칙
- `@ManyToOne`, `@OneToOne`은 `fetch = FetchType.LAZY` 사용
- 양방향 연관관계는 꼭 필요한 경우에만 사용
- `cascade = ALL` 무분별 사용 금지

## 7. Repository 규칙
- `JpaRepository`를 상속받는 인터페이스로 구현
- Service에서 직접 호출 금지 → Reader/Store 구현체에서만 사용
- 단건 조회 반환 타입: `Optional<T>` 사용으로 NPE 방지

### 쿼리 작성 우선순위
1. Spring Data 메서드 네이밍 (단순 조회)
2. QueryDSL (조인/동적 조건/복잡한 검색)
3. `@Query` JPQL (간단하고 고정된 경우)
4. Native Query (불가피한 경우에만)

## 8. Entity Mapper 규칙
- Domain Model ↔ JPA Entity 변환은 Mapper를 통해 수행
- Mapper는 Infrastructure 계층에 위치
- 공통 `EntityMapper<D, E>` 인터페이스를 구현하여 메서드 규격 통일
  - 메서드: `toEntity()`, `toDomain()`, `toDomainList()`, `toEntityList()`

## 9. Reader/Store 구현체 규칙
- `@Component`로 등록
- Repository + EntityMapper 주입받아 사용
- DB 제약 조건 예외(`DataIntegrityViolationException`)는 비즈니스 예외로 변환
- `save()` 후 즉시 `flush()`를 호출하여 제약 조건을 즉시 검증

## 10. 패키지 구조
```
user/
├─ application/
│  ├─ command/
│  ├─ dto/
│  ├─ UserService.java
│  └─ UserQueryService.java
├─ controller/
│  ├─ dto/
│  ├─ mapper/
│  └─ UserController.java
├─ domain/
│  ├─ User.java
│  ├─ UserReader.java
│  └─ UserStore.java
└─ infrastructure/
   ├─ entity/
   ├─ mapper/
   ├─ UserJpaRepository.java
   ├─ UserReaderImpl.java
   └─ UserStoreImpl.java
```
