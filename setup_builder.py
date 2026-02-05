import os
import shutil
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma 

CONVENTIONS_DIR = "docs/convention"
CHROMA_DB_DIR = "chroma_db/conventions"

def extract_layer_from_filename(filename: str) -> str:
    n = filename.lower()
    if n.startswith("1_"): return "global"
    if n.startswith("2_"): return "api"
    if n.startswith("3_"): return "business"
    if n.startswith("4_"): return "data"
    return "unknown"

def setup_convention_db():
    print("=== 컨벤션 RAG 생성 시작 (Model: BAAI/bge-m3) ===\n")

    if os.path.exists(CHROMA_DB_DIR):
        shutil.rmtree(CHROMA_DB_DIR)
        print("기존 벡터 DB 삭제 완료")

    loader = DirectoryLoader(
        CONVENTIONS_DIR,
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents = loader.load()
    print(f"로드된 문서: {len(documents)}개")

    headers_to_split = [("#", "h1"), ("##", "h2"), ("###", "h3")]
    md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split)

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    final_chunks = []

    for doc in documents:
        source_path = Path(doc.metadata.get("source", ""))
        layer = extract_layer_from_filename(source_path.name)

        md_chunks = md_splitter.split_text(doc.page_content)

        for chunk in md_chunks:
            chunk.metadata.update({
                "source": str(source_path),
                "filename": source_path.name,
                "type": "convention",
                "layer": layer,
            })

            # (선택) 헤더 주입은 토큰 증가 요인이므로 필요할 때만 유지
            # header_context = []
            # if chunk.metadata.get("h1"): header_context.append(f"# {chunk.metadata['h1']}")
            # if chunk.metadata.get("h2"): header_context.append(f"## {chunk.metadata['h2']}")
            # if chunk.metadata.get("h3"): header_context.append(f"### {chunk.metadata['h3']}")
            # if header_context:
            #     chunk.page_content = "\n".join(header_context) + "\n\n" + chunk.page_content

            if len(chunk.page_content) > 1000:
                final_chunks.extend(text_splitter.split_documents([chunk]))
            else:
                final_chunks.append(chunk)

    print(f"생성된 청크: {len(final_chunks)}개")

    embeddings = HuggingFaceEmbeddings(
        #model_name="intfloat/multilingual-e5-small",
        model_name="BAAI/bge-m3",
        encode_kwargs={"normalize_embeddings": True}
    )

    db = Chroma.from_documents(
        documents=final_chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_DIR
    )

    # 버전에 따라 필요할 수 있어 안전하게 호출
    try:
        db.persist()
    except Exception:
        pass

    print(f"완료! 저장 위치: {CHROMA_DB_DIR}")

    db = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)
    results = db.similarity_search("ApiResult 공통 응답 포맷", k=2)

    for i, res in enumerate(results, 1):
        print(f"\n[{i}] source: {res.metadata.get('source')}")
        print(f"layer: {res.metadata.get('layer')}")
        print(res.page_content[:200], "...")
        
if __name__ == "__main__":
    setup_convention_db()