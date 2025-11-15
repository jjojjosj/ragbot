"""
문서 로더 모듈
마크다운과 PDF 파일을 로드하고 청킹하는 기능 제공
"""
from pathlib import Path
from typing import List, Optional, Union
from langchain_core.documents import Document
from langchain_community.document_loaders import (
    UnstructuredMarkdownLoader,
    PyPDFLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import Config
from src.utils import (
    get_file_extension,
    list_files_in_directory,
    print_colored,
    print_separator,
)


class DocumentLoader:
    """문서 로딩 및 청킹 클래스"""

    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
    ):
        """
        Args:
            chunk_size: 청크 크기 (기본값: Config.CHUNK_SIZE)
            chunk_overlap: 청크 겹침 크기 (기본값: Config.CHUNK_OVERLAP)
        """
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP

        # 텍스트 스플리터 초기화
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )

        print_colored(
            f"DocumentLoader 초기화 완료 "
            f"(chunk_size={self.chunk_size}, chunk_overlap={self.chunk_overlap})",
            "green"
        )

    def load_markdown(self, file_path: Union[str, Path]) -> List[Document]:
        """
        마크다운 파일 로드

        Args:
            file_path: 마크다운 파일 경로

        Returns:
            List[Document]: 로드된 문서 리스트
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")

        print_colored(f"마크다운 파일 로드 중: {file_path.name}", "cyan")

        try:
            loader = UnstructuredMarkdownLoader(str(file_path))
            documents = loader.load()

            # 메타데이터 추가
            for doc in documents:
                doc.metadata["source"] = str(file_path)
                doc.metadata["file_type"] = "markdown"

            print_colored(f"  - 로드 완료: {len(documents)}개 문서", "green")
            return documents

        except Exception as e:
            print_colored(f"  - 마크다운 로드 실패: {e}", "red")
            raise

    def load_pdf(self, file_path: Union[str, Path]) -> List[Document]:
        """
        PDF 파일 로드

        Args:
            file_path: PDF 파일 경로

        Returns:
            List[Document]: 로드된 문서 리스트
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")

        print_colored(f"PDF 파일 로드 중: {file_path.name}", "cyan")

        try:
            loader = PyPDFLoader(str(file_path))
            documents = loader.load()

            # 메타데이터 추가
            for i, doc in enumerate(documents):
                doc.metadata["source"] = str(file_path)
                doc.metadata["file_type"] = "pdf"
                doc.metadata["page"] = i + 1

            print_colored(f"  - 로드 완료: {len(documents)}페이지", "green")
            return documents

        except Exception as e:
            print_colored(f"  - PDF 로드 실패: {e}", "red")
            raise

    def load_file(self, file_path: Union[str, Path]) -> List[Document]:
        """
        파일 타입에 따라 자동으로 적절한 로더 선택

        Args:
            file_path: 파일 경로

        Returns:
            List[Document]: 로드된 문서 리스트
        """
        file_path = Path(file_path)
        extension = get_file_extension(file_path)

        if extension == "md":
            return self.load_markdown(file_path)
        elif extension == "pdf":
            return self.load_pdf(file_path)
        else:
            raise ValueError(
                f"지원하지 않는 파일 형식입니다: {extension}\n"
                f"지원 형식: .md, .pdf"
            )

    def load_directory(
        self,
        directory: Union[str, Path],
        extensions: Optional[List[str]] = None,
        recursive: bool = False,
    ) -> List[Document]:
        """
        디렉토리 내 모든 문서 로드

        Args:
            directory: 디렉토리 경로
            extensions: 필터링할 확장자 리스트 (기본값: ['md', 'pdf'])
            recursive: 하위 디렉토리 포함 여부

        Returns:
            List[Document]: 로드된 모든 문서 리스트
        """
        if extensions is None:
            extensions = ["md", "pdf"]

        print_separator()
        print_colored(f"디렉토리 로드 시작: {directory}", "cyan", bold=True)

        files = list_files_in_directory(directory, extensions, recursive)

        if not files:
            print_colored("로드할 파일이 없습니다.", "yellow")
            return []

        print_colored(f"총 {len(files)}개 파일 발견", "cyan")
        print_separator()

        all_documents = []
        success_count = 0
        fail_count = 0

        for file_path in files:
            try:
                documents = self.load_file(file_path)
                all_documents.extend(documents)
                success_count += 1
            except Exception as e:
                print_colored(f"파일 로드 실패: {file_path.name} - {e}", "red")
                fail_count += 1

        print_separator()
        print_colored(
            f"로드 완료: 성공 {success_count}개, 실패 {fail_count}개, "
            f"총 문서 {len(all_documents)}개",
            "green",
            bold=True
        )

        return all_documents

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        문서를 청크로 분할

        Args:
            documents: 분할할 문서 리스트

        Returns:
            List[Document]: 분할된 문서 리스트
        """
        print_colored(f"문서 청킹 시작: {len(documents)}개 문서", "cyan")

        chunks = self.text_splitter.split_documents(documents)

        print_colored(f"청킹 완료: {len(chunks)}개 청크 생성", "green")

        return chunks

    def load_and_split(
        self,
        source: Union[str, Path],
        is_directory: bool = False,
    ) -> List[Document]:
        """
        파일 또는 디렉토리를 로드하고 청킹까지 한 번에 수행

        Args:
            source: 파일 또는 디렉토리 경로
            is_directory: 디렉토리 여부

        Returns:
            List[Document]: 청킹된 문서 리스트
        """
        # 문서 로드
        if is_directory:
            documents = self.load_directory(source)
        else:
            documents = self.load_file(source)

        if not documents:
            print_colored("로드된 문서가 없습니다.", "yellow")
            return []

        # 청킹
        chunks = self.split_documents(documents)

        return chunks

    def get_statistics(self, documents: List[Document]) -> dict:
        """
        문서 통계 정보 반환

        Args:
            documents: 문서 리스트

        Returns:
            dict: 통계 정보
        """
        total_docs = len(documents)
        total_chars = sum(len(doc.page_content) for doc in documents)
        avg_chars = total_chars / total_docs if total_docs > 0 else 0

        # 파일 타입별 통계
        file_types = {}
        for doc in documents:
            file_type = doc.metadata.get("file_type", "unknown")
            file_types[file_type] = file_types.get(file_type, 0) + 1

        return {
            "total_documents": total_docs,
            "total_characters": total_chars,
            "average_characters": avg_chars,
            "file_types": file_types,
        }

    def display_statistics(self, documents: List[Document]) -> None:
        """
        문서 통계 정보 출력

        Args:
            documents: 문서 리스트
        """
        stats = self.get_statistics(documents)

        print_separator()
        print_colored("문서 통계", "cyan", bold=True)
        print(f"총 문서 수: {stats['total_documents']:,}개")
        print(f"총 문자 수: {stats['total_characters']:,}자")
        print(f"평균 문자 수: {stats['average_characters']:,.0f}자")
        print("\n파일 타입별 분포:")
        for file_type, count in stats['file_types'].items():
            print(f"  - {file_type}: {count}개")
        print_separator()


if __name__ == "__main__":
    # 간단한 테스트
    print_colored("DocumentLoader 모듈 테스트", "magenta", bold=True)

    loader = DocumentLoader()

    # 마크다운 디렉토리 로드 테스트
    md_docs = loader.load_directory(Config.MARKDOWN_DIR, extensions=["md"])
    if md_docs:
        loader.display_statistics(md_docs)

    # PDF 디렉토리 로드 테스트
    pdf_docs = loader.load_directory(Config.PDF_DIR, extensions=["pdf"])
    if pdf_docs:
        loader.display_statistics(pdf_docs)
