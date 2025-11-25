import os
from pptxtopdf import convert
import glob

# 설정: 파일 경로
# 현재 파일 (conver_pdf.py)이 있는 디렉토리
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
# PPTX 파일이 들어있는 'pdf' 폴더 경로 (현재 파일의 상위 폴더 내 'pdf' 폴더)
INPUT_DIR = os.path.join(CURRENT_DIR, 'pdf')
# 변환된 PDF 파일을 저장할 폴더 경로 (여기서는 같은 'pdf' 폴더에 저장)
OUTPUT_DIR = INPUT_DIR

# 변환 함수 정의
def convert_pptx_to_pdf_in_folder(input_dir, output_dir):
    """
    지정된 폴더의 모든 .pptx 파일을 PDF로 변환하고, 
    변환 성공 시 원본 PPTX 파일을 삭제합니다.
    (Windows 환경에서 MS PowerPoint이 설치되어 있어야 작동합니다.)
    """
    
    if not os.path.exists(input_dir):
        print(f"오류: 입력 디렉토리를 찾을 수 없습니다: {input_dir}")
        return

    print(f"[{input_dir}] 폴더에서 PPTX 파일 검색 중...")
    
    # .pptx 확장자를 가진 모든 파일 찾기
    # 삭제를 위해 원본 파일 경로 목록이 필요합니다.
    pptx_files = glob.glob(os.path.join(input_dir, '*.pptx'))
    
    if not pptx_files:
        print("변환할 .pptx 파일을 찾을 수 없습니다.")
        return

    print(f"{len(pptx_files)}개의 .pptx 파일을 찾았습니다. 변환을 시작합니다.")

    # 출력 디렉토리가 없으면 생성
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 각 파일을 PDF로 변환
    try:
        # pptxtopdf 라이브러리의 convert 함수를 사용하여 변환
        convert(input_dir, output_dir)
        print("---")
        print("✅ 모든 PPTX 파일이 PDF로 성공적으로 변환되었습니다.")
        print(f"결과는 [{output_dir}]에 저장되었습니다.")
        
        # 🗑️ 추가된 코드: 원본 PPTX 파일 삭제 🗑️
        print("\n🗑️ 원본 PPTX 파일 삭제를 시작합니다...")
        deleted_count = 0
        for pptx_file in pptx_files:
            try:
                os.remove(pptx_file)
                deleted_count += 1
            except OSError as e:
                # 삭제 권한 등의 오류가 발생했을 경우
                print(f"  ❌ 파일 삭제 오류 ({pptx_file}): {e}")
        
        print(f"✅ 총 {deleted_count}개의 PPTX 원본 파일이 삭제되었습니다.")
        # ---------------------------------------------
        
        print("---")
        
    except Exception as e:
        print(f"❌ 변환 중 오류가 발생했습니다: {e}")
        # 참고: pptxtopdf 라이브러리는 내부적으로 MS PowerPoint COM 객체를 사용하므로
        # Windows 환경 및 PowerPoint 설치가 필수입니다.
        print("\n* 참고: 이 라이브러리는 Windows 환경과 MS PowerPoint 설치가 필요합니다.")

if __name__ == "__main__":
    convert_pptx_to_pdf_in_folder(INPUT_DIR, OUTPUT_DIR)
    
# 인터프린터 경로>>C:\Users\사용자명\.pyenv\pyenv-win\versions\3.11.9\python.exe