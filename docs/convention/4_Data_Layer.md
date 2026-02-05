# 4. Data Layer Rules (Repository & Entity)

## 1. 아키텍처 개요

본 프로젝트는 **Domain과 Infrastructure를 분리**하는 구조를 채택합니다.

| 계층 | 패키지 | 역할 |
|---|---|---|
| Domain | `{domain}/domain/` | 비즈니스 로직을 가진 순수 Java 객체 (Domain Model) |
| Domain | `{domain}/domain/` | Reader/Store 인터페이스 (Port) |
| Infrastructure | `{domain}/infrastructure/` | JPA Entity, Repository, Reader/Store 구현체 |
| Infrastructure | `{domain}/infrastructure/entity/` | JPA Entity |
| Infrastructure | `{domain}/infrastructure/mapper/` | Domain ↔ Entity 변환 |

---

## 2. Domain Model 작성 규칙

### 2.1 기본 규칙
- Domain Model은 순수 Java 객체로 작성합니다 (JPA 어노테이션 없음).
- `@Getter`, `@Builder(toBuilder = true)`를 사용하여 불변 객체로 관리합니다.
- 비즈니스 로직(상태 변경, 검증)은 Domain Model에 위치합니다.
- 상태 변경 시 `toBuilder()`로 새 객체를 생성하여 반환합니다.

### 2.2 코드 예시
```java
@Getter
@Builder(toBuilder = true)
public class User {
    private final Long id;
    private final String username;
    private final String password;
    private final String displayName;
    private final String email;
    private final UserRole role;
    private final UserStatus status;
    private final LocalDateTime lastLoginAt;

    // 팩토리 메서드
    public static User create(String username, String password, String displayName, String email) {
        return User.builder()
                .username(username)
                .password(password)
                .displayName(displayName)
                .email(email)
                .role(UserRole.USER)
                .status(UserStatus.ACTIVE)
                .build();
    }

    // 비즈니스 로직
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
```

---

## 3. Reader/Store 인터페이스 (Port)

### 3.1 원칙
- Service는 Repository를 직접 사용하지 않고 Reader/Store 인터페이스를 통해 접근합니다.
- Reader: 조회 전용 인터페이스
- Store: 저장/수정/삭제 인터페이스
- 인터페이스는 Domain 계층에, 구현체는 Infrastructure 계층에 위치합니다.

### 3.2 코드 예시
```java
// domain/UserReader.java
public interface UserReader {
    Optional<User> findByUsername(String username);
    User getByUsername(String username);
    Optional<User> findByEmail(String email);
    boolean isDuplicateUsername(String username);
    boolean isDuplicateEmail(String email);
}

// domain/UserStore.java
public interface UserStore {
    void create(User user);
    void update(User user);
    void softDelete(User user);
}
```

---

## 4. JPA Entity 작성 규칙

### 4.1 기본 규칙
- 모든 Entity는 `BaseEntity`를 상속받아야 합니다. (생성/수정일, 생성/수정자 자동 관리)
- `@Getter`는 사용하되, `@Setter` 사용은 금지합니다. (의도치 않은 변경 방지)
- 기본 생성자는 `@NoArgsConstructor(access = AccessLevel.PROTECTED)`로 제한합니다.
- `@Builder`, `@AllArgsConstructor`는 Entity ↔ Domain 변환을 위해 사용합니다.
- Entity에 Lombok `@Data` 사용을 금지합니다. (`toString/equals/hashCode` 자동 생성으로 인한 성능/순환참조 위험)

### 4.2 BaseEntity(Auditing) 전제 조건
`createdAt/updatedAt/createdBy/updatedBy`를 자동으로 관리하려면 아래 설정이 필요합니다.
- `BaseEntity`는 `@MappedSuperclass`여야 합니다.
- `BaseEntity`에는 `@EntityListeners(AuditingEntityListener.class)`를 적용합니다.
- 애플리케이션 설정에 `@EnableJpaAuditing`을 활성화합니다.
- `createdBy/updatedBy`를 사용하려면 `AuditorAware<?>` 빈을 구현/등록해야 합니다.

### 4.3 AuditorAware 구현체 (createdBy/updatedBy 자동 주입)
현재 로그인한 사용자 ID를 `createdBy`, `updatedBy`에 자동으로 넣으려면 `AuditorAware` 구현체가 필요합니다.

```java
// global/security/AuditorAwareImpl.java
@Slf4j
public class AuditorAwareImpl implements AuditorAware<String> {

    @Override
    public Optional<String> getCurrentAuditor() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();

        // 인증 정보가 없거나 익명 사용자인 경우 empty 반환
        if (authentication == null || !authentication.isAuthenticated()
                || authentication.getPrincipal().equals("anonymousUser")) {
            return Optional.empty();
        }

        return Optional.ofNullable(authentication.getName());
    }
}

// global/config/AuditingConfig.java
@Configuration
@EnableJpaAuditing(auditorAwareRef = "auditorProvider")
public class AuditingConfig {
    @Bean(name = "auditorProvider")
    public AuditorAware<String> auditorProvider() {
        return new AuditorAwareImpl();
    }
}
```

### 4.4 Entity 예시
```java
@Entity
@Table(
    name = "USERS",
    uniqueConstraints = {
        @UniqueConstraint(name = "UK_USERS_USERNAME", columnNames = "USERNAME"),
        @UniqueConstraint(name = "UK_USERS_EMAIL", columnNames = "EMAIL")
    }
)
@Getter
@Builder
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
public class UserEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 50)
    private String username;

    @Column(nullable = false)
    private String password;

    @Column(nullable = false, length = 50)
    private String displayName;

    @Column
    private String email;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 10)
    private UserRole role;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private UserStatus status;

    private LocalDateTime lastLoginAt;
}
```

### 4.5 BaseEntity 예시
```java
@Getter
@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
public abstract class BaseEntity {

    @CreatedDate
    @Column(name = "CREATED_AT", updatable = false, nullable = false)
    private LocalDateTime createdAt;

    @CreatedBy
    @Column(name = "CREATED_BY", updatable = false)
    private String createdBy;

    @LastModifiedDate
    @Column(name = "UPDATED_AT", nullable = false)
    private LocalDateTime updatedAt;

    @LastModifiedBy
    @Column(name = "UPDATED_BY")
    private String updatedBy;
}
```

---

## 5. equals / hashCode / toString 규칙

### 5.1 기본 원칙
- Entity는 `equals/hashCode`를 신중히 구현합니다.
- 연관관계(컬렉션/다른 엔티티)를 `equals/hashCode`에 포함하지 않습니다.
- 연관관계가 많은 Entity에 `toString` 자동 생성을 지양합니다. (순환 참조 위험)

권장
- 기본적으로는 별도 구현을 하지 않거나,
- 필요 시 `id` 기반으로만 구현합니다. (팀 정책으로 통일)

금지
- Lombok `@Data`로 `equals/hashCode/toString` 자동 생성

---

## 6. 연관관계(JPA Mapping) 규칙

### 6.1 Fetch 전략
- `@ManyToOne`, `@OneToOne`은 기본적으로 `fetch = FetchType.LAZY`를 사용합니다.
- EAGER 기본값을 그대로 사용하지 않도록 주의합니다.

### 6.2 양방향 관계
- 양방향 연관관계는 꼭 필요한 경우에만 사용합니다.
- 양방향을 사용한다면 연관관계 편의 메서드로 일관되게 관리합니다.
- JSON 직렬화가 필요한 경우, Entity를 그대로 노출하지 않습니다(DTO 사용).

### 6.3 Cascade / orphanRemoval
- `cascade = ALL`을 무분별하게 사용하지 않습니다.
- `orphanRemoval = true`는 생명주기가 완전히 종속되는 경우에만 사용합니다.
- 적용 시 도메인 요구사항 근거를 문서/코드로 남깁니다.

---

## 7. Repository 규칙

### 7.1 기본 규칙
- Repository는 `JpaRepository`를 상속받는 인터페이스로 구현합니다.
- Repository는 Reader/Store 구현체에서만 사용합니다. (Service에서 직접 호출 금지)
- 단건 조회 반환 타입으로 `Optional`을 적극 활용하여 NPE를 방지합니다.
- 대량 조회는 `List`, 페이징은 `Page`/`Slice`를 사용합니다.

### 7.2 코드 예시
```java
public interface UserJpaRepository extends JpaRepository<UserEntity, Long> {
    Optional<UserEntity> findByUsername(String username);
    boolean existsByUsername(String username);
    boolean existsByEmail(String email);
    Optional<UserEntity> findByEmail(String email);
}
```

### 7.3 쿼리 작성 기준(권장 우선순위)
- 단순 조회: Spring Data 메서드 네이밍 쿼리 허용
- 조인/동적 조건/복잡한 검색: QueryDSL 사용을 우선합니다.
- 간단하고 고정된 JPQL: `@Query` 사용 가능
- Native Query: 원칙적으로 지양하며, 불가피한 경우 사유/리뷰가 필요합니다.

### 7.4 N+1 및 성능 기본 원칙
- 연관관계 조회 시 N+1 문제가 발생할 수 있으므로 주의합니다.
- 필요한 경우 fetch join/EntityGraph/QueryDSL로 조회 전략을 명시합니다.
- 성능 이슈가 있는 쿼리는 인덱스/실행계획을 함께 검토합니다.

---

## 8. Entity Mapper 규칙

### 8.1 원칙
- Domain Model ↔ JPA Entity 변환은 Mapper를 통해 수행합니다.
- Mapper는 Infrastructure 계층에 위치합니다.
- 모든 Mapper는 `EntityMapper<D, E>` 인터페이스를 구현하여 메서드 규격을 통일합니다.

### 8.2 EntityMapper 인터페이스 (공통 규격)
모든 도메인의 EntityMapper가 동일한 메서드(`toEntity`, `toDomain`)를 갖도록 인터페이스로 강제합니다.

```java
// global/common/mapper/EntityMapper.java
public interface EntityMapper<D, E> {
    E toEntity(D domain);
    D toDomain(E entity);
    List<D> toDomainList(List<E> entityList);
    List<E> toEntityList(List<D> domainList);
}
```

### 8.3 구현체 예시

```java
@Component
public class UserEntityMapper implements EntityMapper<User, UserEntity> {
    
    @Override
    public UserEntity toEntity(User domain) {
        if (domain == null) return null;
        return UserEntity.builder()
                .id(domain.getId())
                .username(domain.getUsername())
                .password(domain.getPassword())
                .displayName(domain.getDisplayName())
                .email(domain.getEmail())
                .role(domain.getRole())
                .status(domain.getStatus())
                .lastLoginAt(domain.getLastLoginAt())
                .build();
    }

    @Override
    public User toDomain(UserEntity entity) {
        if (entity == null) return null;
        return User.builder()
                .id(entity.getId())
                .username(entity.getUsername())
                .password(entity.getPassword())
                .displayName(entity.getDisplayName())
                .email(entity.getEmail())
                .role(entity.getRole())
                .status(entity.getStatus())
                .lastLoginAt(entity.getLastLoginAt())
                .build();
    }
}
```

---

## 9. Reader/Store 구현체 규칙

### 9.1 원칙
- `@Component`로 등록합니다.
- Repository와 EntityMapper를 주입받아 사용합니다.
- 데이터 무결성 예외는 적절한 CommonException으로 변환합니다.

### 9.2 DB 제약 조건 처리 규칙

#### flush()를 통한 즉시 검증
- `save()`만 호출하면 트랜잭션 종료 시점까지 DB 제약 조건 에러가 발생하지 않을 수 있습니다.
- **`flush()`를 강제 호출**하여 그 자리에서 즉시 DB 제약 조건을 검증합니다.
- 이렇게 해야 `DataIntegrityViolationException`을 catch하여 비즈니스 예외로 변환할 수 있습니다.

#### Unique Constraint 상수 관리
- DB의 Unique Constraint 이름을 **Store 구현체 내부 상수로 관리**합니다.
- Entity의 `@UniqueConstraint(name = "...")` 과 동일한 이름을 사용합니다.
- `DataIntegrityViolationException` 발생 시 `isConstraintViolation()` 헬퍼로 어떤 제약 조건인지 판별합니다.

```java
// 잘못된 예시 - save()만 호출, 예외 처리 없음
public void create(User user) {
    UserEntity entity = userEntityMapper.toEntity(user);
    userJpaRepository.save(entity);  // 트랜잭션 끝날 때까지 에러 모름
}

// 올바른 예시 - flush() + 제약 조건 예외 처리
private static final String UK_USERS_USERNAME = "UK_USERS_USERNAME";  // Entity @UniqueConstraint name과 일치
private static final String UK_USERS_EMAIL = "UK_USERS_EMAIL";

public void create(User user) {
    try {
        UserEntity entity = userEntityMapper.toEntity(user);
        userJpaRepository.save(entity);
        userJpaRepository.flush();  // 즉시 DB 반영 → 제약 조건 검증
    } catch (DataIntegrityViolationException e) {
        if (isConstraintViolation(e, UK_USERS_USERNAME)) {
            throw new CommonException(SampleErrorCode.DUPLICATE_USERNAME);
        }
        if (isConstraintViolation(e, UK_USERS_EMAIL)) {
            throw new CommonException(SampleErrorCode.DUPLICATE_USEREMAIL);
        }
        throw e;  // 알 수 없는 제약 조건은 그대로 던짐
    }
}

// 제약 조건 판별 헬퍼 메서드
private boolean isConstraintViolation(DataIntegrityViolationException e, String constraintName) {
    Throwable cause = e.getMostSpecificCause();
    if (cause == null || cause.getMessage() == null) {
        return false;
    }
    return cause.getMessage().contains(constraintName);
}
```

### 9.3 코드 예시 (전체)
```java
@Component
@RequiredArgsConstructor
public class UserReaderImpl implements UserReader {
    private final UserJpaRepository userJpaRepository;
    private final UserEntityMapper userEntityMapper;

    @Override
    public User getByUsername(String username) {
        return findByUsername(username)
            .orElseThrow(() -> new CommonException(SampleErrorCode.USER_NOT_FOUND));
    }

    @Override
    public Optional<User> findByUsername(String username) {
        return userJpaRepository.findByUsername(username)
            .map(userEntityMapper::toDomain);
    }
}

@Component
@RequiredArgsConstructor
public class UserStoreImpl implements UserStore {
    private final UserJpaRepository userJpaRepository;
    private final UserEntityMapper userEntityMapper;

    @Override
    public void create(User user) {
        try {
            UserEntity entity = userEntityMapper.toEntity(user);
            userJpaRepository.save(entity);
            userJpaRepository.flush();
        } catch (DataIntegrityViolationException e) {
            if (isConstraintViolation(e, "UK_USERS_USERNAME")) {
                throw new CommonException(SampleErrorCode.DUPLICATE_USERNAME);
            }
            if (isConstraintViolation(e, "UK_USERS_EMAIL")) {
                throw new CommonException(SampleErrorCode.DUPLICATE_USEREMAIL);
            }
            throw e;
        }
    }
}
```

---

## 10. 패키지 구조 요약

```
user/
┣ application/
┃ ┣ command/
┃ ┣ dto/
┃ ┣ UserService.java
┃ ┗ UserQueryService.java
┣ controller/
┃ ┣ dto/
┃ ┣ mapper/
┃ ┗ UserController.java
┣ domain/
┃ ┣ User.java (Domain Model)
┃ ┣ UserReader.java (Port)
┃ ┣ UserStore.java (Port)
┃ ┣ UserRole.java (Enum)
┃ ┗ UserStatus.java (Enum)
┗ infrastructure/
  ┣ entity/
  ┃ ┗ UserEntity.java
  ┣ mapper/
  ┃ ┗ UserEntityMapper.java
  ┣ UserJpaRepository.java
  ┣ UserReaderImpl.java
  ┗ UserStoreImpl.java
```
