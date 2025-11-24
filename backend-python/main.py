# env 파일을 위한 세팅
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from chromadb import HttpClient  # HttpClient 사용
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from typing import List, Dict
from pydantic import BaseModel
from openai import OpenAI


# .env 파일에서 환경 변수 로드
load_dotenv()

CHROMA_HOST = os.environ.get("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.environ.get("CHROMA_PORT", 8000))
COLLECTION_NAME = "rag_documents_fastapi"

chroma_client = None
openai_client = None
rag_collection = None
embedding_func = None


class ChatRequest(BaseModel):
    message: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    global chroma_client, openai_client, rag_collection, embedding_func

    print("🚀 Application Startup: RAG Resources Initializing...")

    try:
        embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )

        chroma_client = HttpClient(
            host=CHROMA_HOST,
            port=CHROMA_PORT,
            settings=Settings(allow_reset=True)
        )

        # HttpClient에서는 embedding_function 파라미터 없이 컬렉션 생성
        rag_collection = chroma_client.get_or_create_collection(name=COLLECTION_NAME)
        print(f"✅ ChromaDB 연결 및 컬렉션 '{COLLECTION_NAME}' 준비 완료.")

    except Exception as e:
        print(f"❌ ChromaDB 연결 실패: {e}")
        raise RuntimeError(f"ChromaDB 연결 실패: {e}")

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("⚠️ OPENAI_API_KEY 환경 변수가 설정되지 않았습니다.")

    openai_client = OpenAI(api_key=api_key)
    print("✅ OpenAI 클라이언트 준비 완료.")

    yield

    print("👋 Application Shutdown: RAG Resources Cleaned Up.")


app = FastAPI(lifespan=lifespan)


@app.get("/")
def read_root():
    return {"message": "FastAPI RAG Backend is running!", "chroma_collection": COLLECTION_NAME}


@app.post("/ingest/")
async def ingest_document(texts: List[str], metadatas: List[Dict]):
    if rag_collection is None:
        raise HTTPException(status_code=503, detail="ChromaDB Collection이 초기화되지 않았습니다.")

    try:
        ids = [f"doc_{rag_collection.count() + i}" for i in range(len(texts))]

        # 문서 임베딩은 embedding_func를 직접 호출하여 임베딩 벡터 생성 후 추가 가능
        embeddings = [embedding_func.embed(text) for text in texts]

        rag_collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings  # 임베딩 직접 전달
        )
        return {"status": "success", "count": len(texts), "collection": COLLECTION_NAME}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"데이터 저장 중 오류 발생: {e}")


@app.post("/api/rag/chat")
async def rag_chat(request: ChatRequest):
    user_query = request.message

    if rag_collection is None or openai_client is None:
        raise HTTPException(status_code=503, detail="RAG 서비스가 완전히 초기화되지 않았습니다.")

    try:
        results = rag_collection.query(
            query_texts=[user_query],
            n_results=3,
            include=['documents']
        )

        retrieved_docs = "\n\n".join(results['documents'][0])

        prompt = f"""
        당신은 친절한 AI 챗봇입니다. 제공된 다음 맥락(Context)을 기반으로 사용자 질문(Question)에 답하세요.
        답변에 맥락에 없는 정보는 포함하지 마세요.

        <맥락>:
        {retrieved_docs}

        <사용자 질문>:
        {user_query}
        """

        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "당신은 RAG 기반의 친절하고 정확한 챗봇입니다."},
                {"role": "user", "content": prompt}
            ]
        )

        final_answer = response.choices[0].message.content

        return {"response": final_answer}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"챗봇 응답 생성 중 오류 발생: {e}")


# =============================================================
# 서버 실행 명령어 (터미널에서):
# uvicorn main:app --reload --host 0.0.0.0 --port 8080
# =============================================================