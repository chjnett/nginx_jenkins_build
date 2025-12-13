# env 파일을 위한 세팅
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
import chromadb # ⬅️ 수정: PersistentClient 접근을 위해 모듈 전체 import 
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from typing import List, Dict
from pydantic import BaseModel
from openai import OpenAI
from sentence_transformers import SentenceTransformer #  모델 직접 로드를 위한 import
from fastapi.middleware.cors import CORSMiddleware #  프론트엔드 통신을 위한 import

# .env 파일에서 환경 변수를 로드
load_dotenv() 

# =============================================================
# 1. 환경 설정 및 클라이언트 변수 초기화
# =============================================================
CHROMA_HOST = os.environ.get("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.environ.get("CHROMA_PORT", 8000))
COLLECTION_NAME = "rag_documents_fastapi"

# 계속해서 원격 접속이 아닌 로컬에서의 접속을 해서 강제로 원격 접속을 시킴
os.environ['CHROMA_SERVER_HOST'] = CHROMA_HOST
os.environ['CHROMA_SERVER_HTTP_PORT'] = str(CHROMA_PORT)
# 클라이언트 인스턴스들은 lifespan 내에서 초기화됩니다. 
chroma_client = None 
openai_client = None
rag_collection = None
embedding_model = None 

# 사용자 메시지를 담는 요청 모델 정의
class ChatRequest(BaseModel):
    message: str 

# =============================================================
# 2. 애플리케이션 수명 주기 관리 (Lifespan)
# =============================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI 서버 시작/종료 시 실행되는 로직"""
    global chroma_client, openai_client, rag_collection, embedding_model

    print("🚀 Application Startup: RAG Resources Initializing...")

    # --- 2.1. 모델 로드 및 ChromaDB 클라이언트 초기화 ---
    try:
        #임베딩 모델을 직접 로드
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2') 
        print("✅ SentenceTransformer 모델 로드 성공.")
        
        # ➡️ 수정: 데이터 영구 저장을 위해 PersistentClient 사용
        chroma_client = chromadb.PersistentClient(path="./chroma_db")
        
        #  컬렉션 생성 시 embedding_function 인자 제거
        rag_collection = chroma_client.get_or_create_collection(
            name=COLLECTION_NAME
        )
        print(f"✅ ChromaDB 연결 및 컬렉션 '{COLLECTION_NAME}' 준비 완료.")

    except Exception as e:
        print(f"❌ ChromaDB 연결 실패: {e}")
        raise RuntimeError(f"ChromaDB 연결 실패: {e}")

    # --- 2.2. OpenAI 클라이언트 초기화 --- 
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("⚠️ OPENAI_API_KEY 환경 변수가 설정되지 않았습니다.")
    
    openai_client = OpenAI(api_key=api_key)
    print("✅ OpenAI 클라이언트 준비 완료.")


    yield # 초기화 완료 후 요청 처리를 시작

    # --- 2.3. 서버 종료 로직 (Shutdown) ---
    print("👋 Application Shutdown: RAG Resources Cleaned Up.")


#  FastAPI 인스턴스 생성 시 lifespan 컨텍스트 관리자를 등록
app = FastAPI(lifespan=lifespan) 

# =============================================================
# 3. 미들웨어 (CORS 설정)>>보안 허용
# =============================================================
# 프론트엔드(Next.js:3000)와 통신을 위한 CORS 설정>next.config.mjs확인
origins = ["http://localhost:3000"] 

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================
# 4. API 엔드포인트
# =============================================================


@app.get("/count")
def count_documents():
    """ChromaDB에 저장된 청크 수를 반환합니다."""
    if rag_collection is None:
        raise HTTPException(status_code=503, detail="RAG 구성 요소가 초기화되지 않았습니다.")
    try:
        count = rag_collection.count()
        return {"collection": COLLECTION_NAME, "count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"카운트 중 오류 발생: {e}")

@app.get("/")
def read_root():
    """기본 API 경로 테스트"""
    return {"message": "FastAPI RAG Backend is running!", "chroma_collection": COLLECTION_NAME}

@app.post("/ingest/")
async def ingest_document(texts: List[str], metadatas: List[Dict]):
    """텍스트 리스트를 받아 임베딩하고 ChromaDB에 저장합니다."""
    if rag_collection is None or embedding_model is None: 
        raise HTTPException(status_code=503, detail="RAG 구성 요소가 초기화되지 않았습니다.")

    try:
        #모델을 직접 사용하여 임베딩 벡터 생성 및 전달
        embeddings = embedding_model.encode(texts).tolist() 

        ids = [f"doc_{rag_collection.count() + i}" for i in range(len(texts))]

        rag_collection.add(
            embeddings=embeddings, # ⬅️ embeddings 인자 전달
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        return {"status": "success", "count": len(texts), "collection": COLLECTION_NAME}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"데이터 저장 중 오류 발생: {e}")

# 사용자 메시지를 담는 요청 모델 정의 (app.py 상단에 이미 정의됨)
# class ChatRequest(BaseModel):
#     message: str 

@app.post("/api/rag/chat")
async def rag_chat(request: ChatRequest):
    """
    RAG 파이프라인을 실행하여 사용자 메시지에 대한 응답을 생성합니다.
    """
    user_query = request.message
    
    # 필수 컴포넌트(컬렉션, OpenAI 클라이언트, 임베딩 모델) 초기화 확인
    if rag_collection is None or openai_client is None or embedding_model is None: 
        raise HTTPException(status_code=503, detail="RAG 서비스가 완전히 초기화되지 않았습니다.")

    try:
        # 0. 쿼리 임베딩 생성: 사용자 질문을 벡터로 변환
        query_embedding = embedding_model.encode([user_query]).tolist()
        
        # --- 1단계: 검색 (Retrieval) ---
        # 쿼리 벡터를 사용하여 ChromaDB에서 가장 유사한 상위 3개 문서 검색
        results = rag_collection.query(
            query_embeddings=query_embedding, # 임베딩 벡터를 사용
            n_results=3, 
            include=['documents'] # 텍스트 내용만 포함하도록 요청
        )
        
        # 검색된 문서들을 하나의 문자열로 결합 (맥락으로 사용)
        retrieved_docs = "\n\n".join(results.get('documents', [[]])[0])
        
        # 💡 디버그를 위해 검색 결과를 출력 (필요 시 주석 해제)
        # print(f"[DEBUG] 검색된 문서 내용 (일부): {retrieved_docs[:150]}...")
        # if not retrieved_docs:
        #    print("[DEBUG] 경고: ChromaDB에서 관련 문서를 찾지 못했습니다.")

        # --- 2단계: 맥락 주입 및 생성 (Generation) ---
        prompt = f"""
        당신은 친절한 AI 챗봇입니다. 제공된 다음 맥락(Context)을 기반으로 사용자 질문(Question)에 답하세요.
        **답변에 맥락에 없는 정보는 포함하지 마세요.**
        

        <맥락>:
        {retrieved_docs}

        <사용자 질문>:
        {user_query}
        """

        # OpenAI API 호출 (GPT-3.5-turbo 사용)
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo", 
            messages=[
                {"role": "system", "content": "당신은 RAG 기반의 친절하고 정확한 챗봇입니다."},
                {"role": "user", "content": prompt}
            ]
        )
        
        final_answer = response.choices[0].message.content
        
        # --- 3단계: 프론트엔드로 응답 반환 ---
        return {"response": final_answer}

    except Exception as e:
        # 챗봇 응답 생성 중 오류 발생 시 500 에러 반환
        raise HTTPException(status_code=500, detail=f"챗봇 응답 생성 중 오류 발생: {e}")

# =============================================================
# 서버 실행 명령어 (터미널에서):
# uvicorn main:app --reload --host 0.0.0.0 --port 8080
# =============================================================