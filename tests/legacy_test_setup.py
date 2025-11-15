"""
Phase 1 설정 검증 테스트
config.py와 utils.py가 정상적으로 작동하는지 확인
"""
import sys
import io

# Windows 인코딩 문제 해결
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from config import Config
from src.utils import (
    print_header,
    print_colored,
    print_separator,
    list_files_in_directory,
    ensure_dir,
)


def test_config():
    """설정 테스트"""
    print_header("Configuration Test")

    try:
        # 설정 출력
        Config.display()

        print_colored("\n[OK] Config 모듈 로드 성공", "green", bold=True)

        # 디렉토리 확인
        print_colored("\n디렉토리 구조:", "cyan", bold=True)
        print(f"  - Data Directory: {Config.DATA_DIR}")
        print(f"  - Markdown Directory: {Config.MARKDOWN_DIR}")
        print(f"  - PDF Directory: {Config.PDF_DIR}")
        print(f"  - Vector Store Path: {Config.VECTOR_STORE_PATH}")

        return True

    except Exception as e:
        print_colored(f"\n[FAIL] Config 테스트 실패: {e}", "red", bold=True)
        return False


def test_utils():
    """유틸리티 함수 테스트"""
    print_separator()
    print_header("Utils Test")

    try:
        # 파일 리스팅 테스트
        print_colored("파일 검색 테스트:", "cyan", bold=True)

        md_files = list_files_in_directory(Config.MARKDOWN_DIR, ["md"])
        print(f"  - Markdown files: {len(md_files)}개")

        pdf_files = list_files_in_directory(Config.PDF_DIR, ["pdf"])
        print(f"  - PDF files: {len(pdf_files)}개")

        print_colored("\n[OK] Utils 모듈 테스트 성공", "green", bold=True)
        return True

    except Exception as e:
        print_colored(f"\n[FAIL] Utils 테스트 실패: {e}", "red", bold=True)
        return False


def test_api_key():
    """API 키 확인"""
    print_separator()
    print_header("API Key Test")

    if Config.OPENAI_API_KEY:
        masked_key = Config.OPENAI_API_KEY[:7] + "..." + Config.OPENAI_API_KEY[-4:]
        print_colored(f"OpenAI API Key: {masked_key}", "green")
        print_colored("[OK] API 키가 설정되어 있습니다", "green", bold=True)
        return True
    else:
        print_colored("[WARN] API 키가 설정되지 않았습니다", "yellow", bold=True)
        print_colored(".env 파일을 생성하고 OPENAI_API_KEY를 설정하세요", "yellow")
        return False


if __name__ == "__main__":
    print_header("RAG Bot - Phase 1 Setup Test", "magenta")

    results = []

    # 테스트 실행
    results.append(test_config())
    results.append(test_utils())
    results.append(test_api_key())

    # 결과 출력
    print_separator("=", 80, "magenta")
    if all(results):
        print_colored("\n[SUCCESS] 모든 테스트 통과! Phase 1 완료", "green", bold=True)
    else:
        print_colored("\n[WARNING] 일부 테스트 실패", "yellow", bold=True)

    print_separator("=", 80, "magenta")
