# Convention RAG Sample

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-v0.2-green)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorStore-purple)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> 코딩 컨벤션 문서를 VectorDB에 저장하고 자연어로 검색하는 RAG 샘플 프로젝트

---

## 📁 프로젝트 구조

```
convention_rag_sample/
├── docs/
│   └── convention/
│       ├── 1_Global_Basic.md      # 전역 기본 규칙
│       ├── 2_API_Layer.md         # API 계층 규칙
│       ├── 3_Business_Layer.md    # 비즈니스 계층 규칙
│       └── 4_Data_Layer.md        # 데이터 계층 규칙
├── chroma_db/                     # 벡터DB 저장소 (로컬 생성, .gitignore)
├── setup_builder.py               # 벡터DB 구축 스크립트
├── search_convention.py           # 벡터DB 검색 테스트
└── make_crud_prompt.py            # RAG 기반 프롬프트 생성기
```

---

## 🚀 Quick Start

### 1. 환경 설정

> **Python 3.10** 버전에서 동작을 확인했습니다.

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. 벡터DB 구축

컨벤션 문서를 청킹/임베딩하여 ChromaDB에 저장합니다.

```bash
python setup_builder.py
```

### 3. 검색 테스트

대화형으로 컨벤션을 검색합니다.

```bash
python search_convention.py
```

```
검색어 입력: 공통 응답 포맷
[검색 결과: 3건]
[1] 2_API_Layer.md
    모든 API는 ApiResult 형식으로 응답합니다...
```

### 4. 프롬프트 생성

RAG로 관련 컨벤션을 검색하여 LLM용 프롬프트를 자동 생성합니다.

```bash
python make_crud_prompt.py
```

- 결과는 `notice_prompt.txt` 파일로 저장됩니다.

---

## 📝 컨벤션 문서 구조

| 파일명 | 내용 |
|--------|------|
| `1_Global_Basic.md` | 패키지 구조, 네이밍, 공통 규칙 |
| `2_API_Layer.md` | Controller, DTO, API 응답 규칙 |
| `3_Business_Layer.md` | Service, 트랜잭션, 비즈니스 로직 규칙 |
| `4_Data_Layer.md` | Entity, Repository, JPA 규칙 |

---

## 💡 활용 시나리오

| 시나리오 | 설명 |
|----------|------|
| **새 기능 개발** | 프롬프트 생성기로 컨벤션이 주입된 프롬프트 생성 → LLM에게 전달 |
| **코드 리뷰** | 검색 기능으로 관련 컨벤션 빠르게 확인 |
| **온보딩** | 신규 개발자가 자연어로 컨벤션 질의 |

---

## ❓ Troubleshooting

### Q. SSL 관련 경고가 뜨거나 다운로드가 안 될 경우

```bash
pip install "urllib3<2"
```

---

## 📄 License

MIT License
