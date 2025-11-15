"""
Phase 2 문서 로더 테스트
document_loader.py가 정상적으로 작동하는지 확인
"""
import sys
import io

# Windows 인코딩 문제 해결
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from config import Config
from src.document_loader import DocumentLoader
from src.utils import (
    print_header,
    print_colored,
    print_separator,
)


def test_markdown_loader():
    """마크다운 로더 테스트"""
    print_header("Markdown Loader Test")

    try:
        loader = DocumentLoader()

        # 마크다운 파일 로드
        docs = loader.load_directory(Config.MARKDOWN_DIR, extensions=["md"])

        if docs:
            print_colored(f"\n[OK] 마크다운 로드 성공: {len(docs)}개 문서", "green", bold=True)

            # 첫 번째 문서 미리보기
            if len(docs) > 0:
                print_colored("\n첫 번째 문서 미리보기:", "cyan", bold=True)
                preview = docs[0].page_content[:200]
                print(f"{preview}...")
                print(f"\n메타데이터: {docs[0].metadata}")

            return True
        else:
            print_colored("\n[WARN] 마크다운 파일이 없습니다", "yellow", bold=True)
            return False

    except Exception as e:
        print_colored(f"\n[FAIL] 마크다운 로더 테스트 실패: {e}", "red", bold=True)
        import traceback
        traceback.print_exc()
        return False


def test_text_splitting():
    """텍스트 분할 테스트"""
    print_separator()
    print_header("Text Splitting Test")

    try:
        loader = DocumentLoader(chunk_size=500, chunk_overlap=50)

        # 문서 로드
        docs = loader.load_directory(Config.MARKDOWN_DIR, extensions=["md"])

        if not docs:
            print_colored("[WARN] 테스트할 문서가 없습니다", "yellow")
            return False

        print_colored(f"\n분할 전 문서 수: {len(docs)}", "cyan")

        # 청킹
        chunks = loader.split_documents(docs)

        print_colored(f"분할 후 청크 수: {len(chunks)}", "cyan")

        if len(chunks) > 0:
            print_colored(f"\n첫 번째 청크 크기: {len(chunks[0].page_content)}자", "cyan")
            print_colored("\n첫 번째 청크 미리보기:", "cyan", bold=True)
            print(chunks[0].page_content[:300])

            print_colored("\n[OK] 텍스트 분할 성공", "green", bold=True)
            return True
        else:
            print_colored("\n[WARN] 청크가 생성되지 않았습니다", "yellow", bold=True)
            return False

    except Exception as e:
        print_colored(f"\n[FAIL] 텍스트 분할 테스트 실패: {e}", "red", bold=True)
        import traceback
        traceback.print_exc()
        return False


def test_load_and_split():
    """로드 및 분할 통합 테스트"""
    print_separator()
    print_header("Load and Split Integration Test")

    try:
        loader = DocumentLoader()

        # 디렉토리 로드 및 분할
        chunks = loader.load_and_split(
            Config.MARKDOWN_DIR,
            is_directory=True
        )

        if chunks:
            print_colored(f"\n[OK] 통합 테스트 성공: {len(chunks)}개 청크", "green", bold=True)

            # 통계 출력
            loader.display_statistics(chunks)

            return True
        else:
            print_colored("\n[WARN] 청크가 생성되지 않았습니다", "yellow", bold=True)
            return False

    except Exception as e:
        print_colored(f"\n[FAIL] 통합 테스트 실패: {e}", "red", bold=True)
        import traceback
        traceback.print_exc()
        return False


def test_pdf_loader():
    """PDF 로더 테스트"""
    print_separator()
    print_header("PDF Loader Test")

    try:
        loader = DocumentLoader()

        # PDF 파일 로드
        docs = loader.load_directory(Config.PDF_DIR, extensions=["pdf"])

        if docs:
            print_colored(f"\n[OK] PDF 로드 성공: {len(docs)}개 문서", "green", bold=True)

            # 첫 번째 문서 미리보기
            if len(docs) > 0:
                print_colored("\n첫 번째 문서 미리보기:", "cyan", bold=True)
                preview = docs[0].page_content[:200]
                print(f"{preview}...")
                print(f"\n메타데이터: {docs[0].metadata}")

            return True
        else:
            print_colored("\n[WARN] PDF 파일이 없습니다", "yellow", bold=True)
            print_colored("data/pdf/ 디렉토리에 PDF 파일을 추가하세요", "yellow")
            return False

    except Exception as e:
        print_colored(f"\n[FAIL] PDF 로더 테스트 실패: {e}", "red", bold=True)
        import traceback
        traceback.print_exc()
        return False


def test_metadata():
    """메타데이터 테스트"""
    print_separator()
    print_header("Metadata Test")

    try:
        loader = DocumentLoader()

        # 모든 파일 로드
        all_docs = loader.load_directory(Config.DATA_DIR, recursive=True)

        if not all_docs:
            print_colored("[WARN] 테스트할 문서가 없습니다", "yellow")
            return False

        print_colored(f"\n총 {len(all_docs)}개 문서 로드", "cyan")

        # 메타데이터 검증
        print_colored("\n메타데이터 검증:", "cyan", bold=True)

        file_types = set()
        sources = set()

        for doc in all_docs:
            if "file_type" in doc.metadata:
                file_types.add(doc.metadata["file_type"])
            if "source" in doc.metadata:
                sources.add(doc.metadata["source"])

        print(f"파일 타입: {file_types}")
        print(f"고유 소스: {len(sources)}개")

        print_colored("\n[OK] 메타데이터 테스트 성공", "green", bold=True)
        return True

    except Exception as e:
        print_colored(f"\n[FAIL] 메타데이터 테스트 실패: {e}", "red", bold=True)
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print_header("RAG Bot - Phase 2 Document Loader Test", "magenta")

    results = []

    # 테스트 실행
    results.append(test_markdown_loader())
    results.append(test_text_splitting())
    results.append(test_load_and_split())
    results.append(test_pdf_loader())
    results.append(test_metadata())

    # 결과 출력
    print_separator("=", 80, "magenta")

    success_count = sum(results)
    total_count = len(results)

    if all(results):
        print_colored(
            f"\n[SUCCESS] 모든 테스트 통과! ({success_count}/{total_count})",
            "green",
            bold=True
        )
        print_colored("Phase 2 완료: 문서 로더 구현 성공", "green", bold=True)
    else:
        print_colored(
            f"\n[PARTIAL] 일부 테스트 통과 ({success_count}/{total_count})",
            "yellow",
            bold=True
        )
        print_colored("실패한 테스트를 확인하세요", "yellow")

    print_separator("=", 80, "magenta")
