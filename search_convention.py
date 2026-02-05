import os
import sys
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# 어제 저장한 경로 (이게 핵심)
CHROMA_DB_DIR = "chroma_db/conventions"

def main():
    print(f"☕ [Morning Test] 컨벤션 DB 로딩 중... ({CHROMA_DB_DIR})")
    
    # 1. DB 폴더 있는지 확인
    if not os.path.exists(CHROMA_DB_DIR):
        print(f"❌ 야! DB 폴더가 없는데? 어제 저장 안 됐나 봐. 경로 확인해: {CHROMA_DB_DIR}")
        return

    # 2. 임베딩 모델 로딩
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        encode_kwargs={"normalize_embeddings": True}
    )

    # 3. 죽어있던 DB 소환 (Loading)
    db = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)
    
    print("✅ DB 로딩 완료! (이제 궁금한 거 물어봐, 'q' 누르면 종료)")
    print("-" * 50)

    # 4. 무한 질문 루프
    while True:
        query = input("\n🔎 질문 입력: ")
        if query.lower() in ['q', 'quit', 'exit', '꺼져']:
            print("👋 ㅂㅂ")
            break
        
        if not query.strip():
            continue

        # 검색 실행 (상위 3개)
        results = db.similarity_search(query, k=3)

        print(f"\n[검색 결과: {len(results)}건]")
        for i, res in enumerate(results):
            filename = res.metadata.get('source', 'Unknown')
            layer = res.metadata.get('layer', 'Unknown')
            content = res.page_content.replace('\n', ' ')[:150] # 150자만 미리보기
            
            print(f"[{i+1}] {filename} ({layer})")
            print(f"    👉 {content}...")
            print("-" * 30)

if __name__ == "__main__":
    main()