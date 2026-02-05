import os
import sys

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# 어제 만든 "규칙 DB"만 사용
CONVENTION_DB = "chroma_db/conventions"

def main():
    print(f"\n🕵️ [Verification] 컨벤션 RAG 성능 검증 시작")
    print(f"🎯 목표: 공지사항(Notice) CRUD 구현을 위한 '규칙' 추출")
    
    # 1. 모델 & DB 로드
    #embeddings = HuggingFaceEmbeddings(model_name="intfloat/multilingual-e5-small")
    # 수정
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-m3", encode_kwargs={"normalize_embeddings": True})
    
    if not os.path.exists(CONVENTION_DB):
        print("❌ 야, 컨벤션 DB가 없는데? 어제 만든 거 날아갔냐?")
        return

    db = Chroma(persist_directory=CONVENTION_DB, embedding_function=embeddings)

    # 2. CRUD 구현에 필요한 핵심 규칙 4가지를 검색 (Retrieval)
    print("\n🔍 RAG가 규정을 찾는 중...")
    
    # (1) 패키지 구조 규칙
    res_package = db.similarity_search("패키지 구조 package structure domain layer", k=2)
    
    # (2) 컨트롤러 작성 규칙 (URL, 파라미터 등)
    res_controller = db.similarity_search("Controller 작성 규칙 매핑 API 응답", k=2)
    
    # (3) 서비스/비즈니스 로직 규칙
    res_service = db.similarity_search("Service 비즈니스 로직 트랜잭션", k=2)
    
    # (4) 엔티티/DB 규칙
    res_entity = db.similarity_search("JPA Entity 작성 BaseEntity @Table @Column", k=2)

    # 3. 프롬프트 조립 (이게 바로 '수동 MCP')
    prompt = f"""
===========================================================
[지시사항]
너는 우리 회사의 15년 차 수석 개발자야.
아래 첨부된 [사내 코딩 컨벤션]을 **엄격하게 준수**하여,
'공지사항(Notice) 게시판 CRUD' 기능을 Java Spring Boot로 구현해줘.

[구현 요구사항]
1. 기능: 공지사항 목록 조회, 상세 조회, 등록, 수정, 삭제
2. 필드: 제목(title), 내용(content), 작성자(writer), 조회수(viewCount), 등록일(regDate)
3. 계층: Controller, Service, Repository, Entity, DTO (Request/Response 분리 필수)

-----------------------------------------------------------
[참고: RAG가 찾아낸 사내 코딩 컨벤션]

1. [패키지 및 폴더 구조]
{chr(10).join([f"- {doc.page_content[:200].replace(chr(10), ' ')}..." for doc in res_package])}

2. [Controller & API 규칙]
{chr(10).join([f"- {doc.page_content[:200].replace(chr(10), ' ')}..." for doc in res_controller])}

3. [Service & Business 규칙]
{chr(10).join([f"- {doc.page_content[:200].replace(chr(10), ' ')}..." for doc in res_service])}

4. [Entity & Naming 규칙]
{chr(10).join([f"- {doc.page_content[:200].replace(chr(10), ' ')}..." for doc in res_entity])}

-----------------------------------------------------------
[주의사항]
- 위 규칙에 없는 내용은 일반적인 Spring Boot 관례를 따르되,
- 패키지명과 클래스명, 변수명(camelCase/snake_case)은 위 규칙을 절대적으로 따를 것.
- Lombok 사용 가능.
===========================================================
"""

    # 4. 결과 출력 및 저장
    print("\n✨ [생성 완료] 아래 프롬프트를 복사해서 LLM에게 던지세요! ✨")
    print("=" * 60)
    print(prompt)
    print("=" * 60)
    
    with open("notice_prompt.txt", "w", encoding="utf-8") as f:
        f.write(prompt)
    print("✅ 'notice_prompt.txt' 파일로 저장됨. (복붙ㄱㄱ)")

if __name__ == "__main__":
    main()