# 🧠 Convention RAG

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-v0.2-green)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorStore-purple)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> 코딩 컨벤션 문서를 VectorDB에 저장하고 검색하는 RAG 시스템

코딩 컨벤션 마크다운 문서를 청킹/임베딩하여 VectorDB에 저장하고, 자연어 질의로 관련 컨벤션을 검색할 수 있는 도구입니다.

---

## 📁 프로젝트 구조

```
convention_rag/
├── docs/
│   └── convention/
│       ├── 1_Global_Basic.md      # 전역 기본 규칙
│       ├── 2_API_Layer.md         # API 계층 규칙
│       ├── 3_Business_Layer.md    # 비즈니스 계층 규칙
│       └── 4_Data_Layer.md        # 데이터 계층 규칙
├── chroma_db/                     # 벡터DB 저장소 (로컬 생성됨, .gitignore)
├── setup_builder.py               # 벡터DB 구축 스크립트
├── search_convention.py           # 벡터DB 검색 테스트
└── make_crud_prompt.py            # RAG 기반 프롬프트 생성기
```

---

## 🚀 Quick Start

### 1. 환경 설정

> **Python 3.10** 버전에서 가장 안정적으로 동작합니다.

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. 벡터DB 구축

컨벤션 문서를 청킹하고 임베딩하여 ChromaDB에 저장합니다.

```bash
python setup_builder.py
```

**수행 작업:**
- `docs/convention/*.md` 문서 로드
- 마크다운 헤더 기반 1차 청킹 + 1000자 초과 시 2차 분할
- BAAI/bge-m3 모델로 임베딩
- ChromaDB에 레이어 메타데이터와 함께 저장

### 3. 벡터DB 검색 테스트

대화형으로 벡터DB가 잘 구축되었는지 확인합니다.

```bash
python search_convention.py
```

```
🔎 질문 입력: ApiResult 공통 응답
[검색 결과: 3건]
[1] docs/convention/2_API_Layer.md (api)
    👉 모든 API 응답은 ApiResult 클래스로 래핑한다...
```

### 4. 프롬프트 생성

RAG로 관련 컨벤션을 검색하여 LLM용 프롬프트를 자동 생성합니다.

```bash
python make_crud_prompt.py
```

**출력 예시:**
- 공지사항 CRUD 구현에 필요한 컨벤션 규칙이 포함된 프롬프트
- `notice_prompt.txt` 파일로 저장

---

## 🔧 기술 스택

### 임베딩 모델: BAAI/bge-m3

[BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3)를 선택한 이유:

- **다국어 지원**: 100개 이상 언어 지원, 한국어 임베딩 품질이 특히 우수
- **고성능**: MTEB 벤치마크에서 상위권 성능 (다국어 모델 중 최고 수준)
- **8K 토큰 지원**: 긴 문서도 잘림 없이 처리 가능
- **Dense + Sparse + Multi-Vector**: 하이브리드 검색 지원으로 정확도 향상

### 벡터DB: ChromaDB

[ChromaDB](https://www.trychroma.com/)를 선택한 이유:

- **간단한 설치**: `pip install chromadb`로 즉시 사용 (외부 서버 불필요)
- **로컬 저장**: 파일 시스템에 저장되어 영속성 보장, Git 관리 가능
- **LangChain 통합**: 원활한 연동으로 빠른 개발
- **메타데이터 필터링**: 레이어별 검색 등 조건부 쿼리 지원

### 청킹 전략: 2단계 하이브리드

```
[마크다운 문서]
       ↓
[1단계] MarkdownHeaderTextSplitter
       → #, ##, ### 헤더 기준으로 의미 단위(섹션) 분할
       → 문맥이 유지되는 자연스러운 청크 생성
       ↓
[2단계] RecursiveCharacterTextSplitter (조건부)
       → 1000자 초과 청크만 재분할
       → 100자 오버랩으로 문맥 손실 방지
       ↓
[메타데이터 추가]
       → source, filename, layer(global/api/business/data) 태깅
```

**왜 헤더 기반 청킹인가?**
- 컨벤션 문서는 마크다운 헤더로 구조화되어 있음
- 단순 글자 수 분할 시 규칙이 중간에 잘릴 수 있음
- 헤더 기준 분할로 하나의 규칙이 하나의 청크에 온전히 포함됨

---

## 📝 컨벤션 문서 구조

| 파일명 | 레이어 | 내용 |
|--------|--------|------|
| `1_Global_Basic.md` | global | 패키지 구조, 네이밍, 공통 규칙 |
| `2_API_Layer.md` | api | Controller, DTO, API 응답 규칙 |
| `3_Business_Layer.md` | business | Service, 트랜잭션, 비즈니스 로직 규칙 |
| `4_Data_Layer.md` | data | Entity, Repository, JPA 규칙 |

---

## 💡 활용 시나리오

| 시나리오 | 설명 | 특징 |
|----------|------|------|
| **새 기능 개발** | 프롬프트 생성기로 컨벤션이 주입된 프롬프트 생성 → LLM에게 전달 | Zero-shot 가이드 |
| **코드 리뷰** | 검색 기능으로 관련 컨벤션 빠르게 확인 | Human Check |
| **온보딩** | 신규 개발자가 컨벤션을 자연어로 질의하며 학습 | Knowledge Transfer |

### ✨ 궁극적 목표 (The Ultimate Goal)

> **MCP(Model Context Protocol) 기반의 실시간 코딩 가드레일 구축**

- IDE(Cursor, VS Code 등)와 AI 에이전트를 MCP로 직접 연결
- 개발자가 코드를 작성하는 순간, AI가 백그라운드에서 컨벤션 RAG를 조회하여 **실시간으로 위반 사항을 감지하고 교정 제안**
- *"규약을 찾아보는 것"*이 아니라 **"규약이 나를 따라다니는"** 환경 구축

---

## 🛠️ Future Roadmap: MCP Integration

```
[현재] Python RAG Pipeline
         ↓
[Phase 1] MCP Server로 래핑 (Wrapping)
         ↓
[Phase 2] MCP Client 연동 (Claude Desktop, Cursor 등)
         ↓
[Phase 3] 코딩 문맥(Context)에 맞춰 자동으로 컨벤션 청크 제공
         ↓
[Goal] 인간의 기억력에 의존하지 않는 완벽한 컨벤션 준수 자동화
```

### 왜 MCP인가?

| 구분 | 기존 RAG (Passive) | MCP 통합 (Active) |
|------|-------------------|------------------|
| 동작 방식 | 내가 검색해야 답을 줌 | 코드를 짤 때 AI가 알아서 문맥을 가져옴 |
| 팀 확장성 | 개인 도구 | 서버 하나로 팀 전체가 동일한 컨벤션 강제 가능 |
| IDE 지원 | 별도 스크립트 실행 | 다양한 IDE에서 네이티브하게 동작 |

---

## ❓ Troubleshooting

### Q. SSL 관련 경고(NotOpenSSLWarning)가 뜨거나 다운로드가 안될경우.

Mac 환경의 기본 SSL 라이브러리 호환성 문제일 수 있습니다.

```bash
pip install "urllib3<2"
```

### Q. 모델 다운로드 중 타임아웃이 발생할 경우.

BAAI/bge-m3 모델은 용량이 큽니다(~2GB). 네트워크 환경이 좋지 않다면 타임아웃 시간을 늘려주세요.

```bash
export HUGGINGFACE_HUB_READ_TIMEOUT=300
```

---

## 📄 License

MIT License
