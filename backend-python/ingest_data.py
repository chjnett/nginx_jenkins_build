import os
import requests
import glob # ⬅️ 추가: 파일 목록 관리를 위한 glob 모듈 import
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter


# =============================================================
# 1. 환경 설정 및 상수 정의
# =============================================================
# ➡️ 수정: 파일 경로 대신 PDF 파일이 들어있는 디렉터리 경로 지정
PDF_DIRECTORY = "documents" # 이 폴더에 20개의 PDF 파일을 넣어주세요.

FASTAPI_URL = "http://localhost:8080"
INGEST_ENDPOINT = f"{FASTAPI_URL}/ingest/"
EMBEDDING_MODEL_NAME = 'all-MiniLM-L6-v2' 

# =============================================================
# 2. PDF 로드 및 청킹 함수 변경 없음)
# =============================================================

def load_and_extract_pdf(pdf_path: str) -> str:
    """PDF 파일에서 모든 텍스트를 추출합니다."""
    reader = PdfReader(pdf_path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text()
    
    if not full_text.strip():
        # 텍스트가 없는 경우 경고만 하고 빈 문자열 반환
        print(f"⚠️ 경고: '{pdf_path}'에서 텍스트를 추출하지 못했습니다.")
        return ""
        
    return full_text

# ➡️ 파일 경로(pdf_path)를 인자로 추가하여 메타데이터에 사용
def chunk_text(text: str, pdf_path: str) -> List[Dict]:
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,       
        chunk_overlap=50,     
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    raw_chunks = text_splitter.create_documents([text])
    chunks_with_metadata = []
    for i, chunk in enumerate(raw_chunks):
        chunks_with_metadata.append({
            "text": chunk.page_content,
          
            "metadata": {"source_file": os.path.basename(pdf_path), "chunk_index": i} 
        })

    return chunks_with_metadata

# =============================================================
# 3. 인제스트 요청 함수 (변경 없음)
# =============================================================
# embed_and_ingest_chunks 함수는 2단계 청크 리스트를 받아 FastAPI로 전송합니다.
# (로직 변경 없으므로 이전 스크립트 그대로 사용)
def embed_and_ingest_chunks(texts: List[str], metadatas: List[Dict], total_chunks: int):
    """
    청크를 임베딩하고 FastAPI 서버의 /ingest/ 엔드포인트에 전송합니다.
    """
    payload = {
        "texts": texts,
        "metadatas": metadatas 
    }

    try:
        print(f"🚀 {total_chunks}개 청크를 {INGEST_ENDPOINT}로 전송 중...")
        response = requests.post(INGEST_ENDPOINT, json=payload, timeout=120) # 20개 파일이므로 타임아웃 증가
        response.raise_for_status() 
        
        result = response.json()
        print(f"✅ 인제스트 성공. 저장된 청크 수: {result.get('count')}")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 인제스트 실패: 서버 연결 또는 응답 오류")
        print(f"오류: {e}")
        if 'response' in locals() and response.text:
             print(f"응답 내용: {response.text}")


# =============================================================
# 4. 메인 실행 로직 (반복문 추가)
# =============================================================

if __name__ == "__main__":
    
    if not os.path.isdir(PDF_DIRECTORY):
        print(f"⚠️ 디렉터리 '{PDF_DIRECTORY}'을(를) 찾을 수 없습니다. 폴더를 생성해 주세요.")
        exit()
        
    # ➡️ 디렉터리 내 모든 PDF 파일 찾기
    pdf_files = glob.glob(os.path.join(PDF_DIRECTORY, "*.pdf"))
    
    if not pdf_files:
        print(f"⚠️ 디렉터리 '{PDF_DIRECTORY}'에 PDF 파일이 없습니다. 파일을 추가해 주세요.")
        exit()

    print(f"🔍 총 {len(pdf_files)}개의 PDF 파일을 찾았습니다. 인제스트를 시작합니다.")
    
    all_texts = []
    all_metadatas = []
    
    for i, file_path in enumerate(pdf_files):
        print(f"\n--- [{i+1}/{len(pdf_files)}] 파일 처리 시작: {os.path.basename(file_path)} ---")
        
        try:
            # 1. PDF 텍스트 추출
            full_text = load_and_extract_pdf(file_path)
            if not full_text:
                continue # 텍스트 추출 실패 시 다음 파일로 이동
            
            # 2. 텍스트 청킹 (파일명 메타데이터 전달)
            chunks = chunk_text(full_text, file_path)
            print(f"  -> 청킹 완료. 생성된 청크 수: {len(chunks)}개")
            
            # FastAPI로 보낼 최종 리스트에 추가
            all_texts.extend([chunk['text'] for chunk in chunks])
            all_metadatas.extend([chunk['metadata'] for chunk in chunks])

        except Exception as e:
            print(f"❌ 파일 처리 중 오류 발생: {os.path.basename(file_path)} - {e}")

    if not all_texts:
        print("❌ 처리할 유효한 텍스트 청크가 없습니다. 스크립트를 종료합니다.")
        exit()
        
    print(f"\n=============================================================")
    print(f"📚 모든 파일 처리 완료. 총 {len(all_texts)}개의 청크를 DB에 저장합니다.")
    print(f"=============================================================")
    
    # 3. 모아진 모든 청크를 한 번의 API 호출로 인제스트 (권장)
    embed_and_ingest_chunks(all_texts, all_metadatas, len(all_texts))