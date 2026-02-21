import os
import shutil
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

CONVENTIONS_DIR = "docs/convention"
CHROMA_DB_DIR = "chroma_db/conventions"


def setup_convention_db():
    print("=== 컨벤션 RAG 생성 시작 ===\n")

    # 기존 DB 삭제
    if os.path.exists(CHROMA_DB_DIR):
        shutil.rmtree(CHROMA_DB_DIR)
        print("기존 벡터 DB 삭제 완료")

    # 문서 로드
    loader = DirectoryLoader(
        CONVENTIONS_DIR,
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents = loader.load()
    print(f"로드된 문서: {len(documents)}개")

    # 청킹
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    # 메타데이터 주입
    for chunk in chunks:
        source_path = Path(chunk.metadata.get("source", ""))
        chunk.metadata.update({
            "source": str(source_path),
            "filename": source_path.name,
            "type": "convention",
        })

    print(f"생성된 청크: {len(chunks)}개")

    # 임베딩 & 벡터 DB 저장
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_DIR
    )

    try:
        db.persist()
    except Exception:
        pass

    print(f"완료! 저장 위치: {CHROMA_DB_DIR}")


if __name__ == "__main__":
    setup_convention_db()