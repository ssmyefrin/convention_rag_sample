import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

CHROMA_DB_DIR = "chroma_db/conventions"


def main():
    if not os.path.exists(CHROMA_DB_DIR):
        print(f"DB가 없습니다. setup_builder.py를 먼저 실행하세요.")
        return

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)

    print("컨벤션 검색 준비 완료. 'q' 입력 시 종료.")

    while True:
        query = input("\n검색어 입력: ")
        if query.lower() in ['q', 'quit', 'exit']:
            break
        if not query.strip():
            continue

        results = db.similarity_search(query, k=3)
        print(f"\n[검색 결과: {len(results)}건]")
        for i, res in enumerate(results):
            print(f"[{i+1}] {res.metadata.get('filename', 'Unknown')}")
            print(f"    {res.page_content[:150]}...")
            print("-" * 30)


if __name__ == "__main__":
    main()