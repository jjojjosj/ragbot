"""
DocumentLoader 모듈 테스트
"""
import pytest
from pathlib import Path
from src.document_loader import DocumentLoader
from config import Config


@pytest.fixture
def document_loader():
    """DocumentLoader 인스턴스 fixture"""
    return DocumentLoader()


@pytest.fixture
def custom_document_loader():
    """커스텀 설정의 DocumentLoader fixture"""
    return DocumentLoader(chunk_size=500, chunk_overlap=50)


class TestDocumentLoaderInit:
    """DocumentLoader 초기화 테스트"""

    def test_init_default_settings(self, document_loader):
        """기본 설정으로 초기화"""
        assert document_loader.chunk_size == Config.CHUNK_SIZE
        assert document_loader.chunk_overlap == Config.CHUNK_OVERLAP
        assert document_loader.text_splitter is not None

    def test_init_custom_settings(self, custom_document_loader):
        """커스텀 설정으로 초기화"""
        assert custom_document_loader.chunk_size == 500
        assert custom_document_loader.chunk_overlap == 50

    def test_text_splitter_exists(self, document_loader):
        """텍스트 스플리터 존재 확인"""
        assert hasattr(document_loader, 'text_splitter')
        assert document_loader.text_splitter is not None


class TestMarkdownLoading:
    """마크다운 파일 로딩 테스트"""

    @pytest.mark.unit
    def test_load_markdown_file_exists(self, document_loader, sample_markdown_files):
        """마크다운 파일 로드"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        file_path = sample_markdown_files[0]
        documents = document_loader.load_markdown(file_path)

        assert documents is not None
        assert len(documents) > 0
        assert all(hasattr(doc, 'page_content') for doc in documents)
        assert all(hasattr(doc, 'metadata') for doc in documents)

    @pytest.mark.unit
    def test_load_markdown_metadata(self, document_loader, sample_markdown_files):
        """마크다운 파일 메타데이터 확인"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        file_path = sample_markdown_files[0]
        documents = document_loader.load_markdown(file_path)

        for doc in documents:
            assert 'source' in doc.metadata
            assert 'file_type' in doc.metadata
            assert doc.metadata['file_type'] == 'markdown'
            assert str(file_path) in doc.metadata['source']

    @pytest.mark.unit
    def test_load_markdown_nonexistent_file(self, document_loader):
        """존재하지 않는 마크다운 파일 로드"""
        with pytest.raises(FileNotFoundError):
            document_loader.load_markdown("nonexistent_file.md")


class TestPDFLoading:
    """PDF 파일 로딩 테스트"""

    @pytest.mark.unit
    def test_load_pdf_file_exists(self, document_loader, sample_pdf_files):
        """PDF 파일 로드"""
        if not sample_pdf_files:
            pytest.skip("샘플 PDF 파일이 없습니다")

        file_path = sample_pdf_files[0]
        documents = document_loader.load_pdf(file_path)

        assert documents is not None
        assert len(documents) > 0

    @pytest.mark.unit
    def test_load_pdf_metadata(self, document_loader, sample_pdf_files):
        """PDF 파일 메타데이터 확인"""
        if not sample_pdf_files:
            pytest.skip("샘플 PDF 파일이 없습니다")

        file_path = sample_pdf_files[0]
        documents = document_loader.load_pdf(file_path)

        for doc in documents:
            assert 'source' in doc.metadata
            assert 'file_type' in doc.metadata
            assert 'page' in doc.metadata
            assert doc.metadata['file_type'] == 'pdf'

    @pytest.mark.unit
    def test_load_pdf_nonexistent_file(self, document_loader):
        """존재하지 않는 PDF 파일 로드"""
        with pytest.raises(FileNotFoundError):
            document_loader.load_pdf("nonexistent_file.pdf")


class TestFileTypeDetection:
    """파일 타입 자동 감지 테스트"""

    @pytest.mark.unit
    def test_load_file_markdown(self, document_loader, sample_markdown_files):
        """마크다운 파일 자동 로드"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        file_path = sample_markdown_files[0]
        documents = document_loader.load_file(file_path)

        assert documents is not None
        assert len(documents) > 0

    @pytest.mark.unit
    def test_load_file_pdf(self, document_loader, sample_pdf_files):
        """PDF 파일 자동 로드"""
        if not sample_pdf_files:
            pytest.skip("샘플 PDF 파일이 없습니다")

        file_path = sample_pdf_files[0]
        documents = document_loader.load_file(file_path)

        assert documents is not None
        assert len(documents) > 0

    @pytest.mark.unit
    def test_load_file_unsupported_type(self, document_loader, tmp_path):
        """지원하지 않는 파일 타입"""
        # 임시 .txt 파일 생성
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("test content")

        with pytest.raises(ValueError, match="지원하지 않는 파일 형식"):
            document_loader.load_file(txt_file)


class TestDirectoryLoading:
    """디렉토리 로딩 테스트"""

    @pytest.mark.integration
    def test_load_directory_markdown(self, document_loader, markdown_dir):
        """마크다운 디렉토리 로드"""
        documents = document_loader.load_directory(markdown_dir, extensions=["md"])

        # 파일이 없을 수도 있음
        assert isinstance(documents, list)

    @pytest.mark.integration
    def test_load_directory_all_types(self, document_loader, data_dir):
        """모든 타입 파일 로드"""
        documents = document_loader.load_directory(
            data_dir,
            extensions=["md", "pdf"],
            recursive=True
        )

        assert isinstance(documents, list)

    @pytest.mark.integration
    def test_load_directory_empty(self, document_loader, tmp_path):
        """빈 디렉토리 로드"""
        documents = document_loader.load_directory(tmp_path)

        assert documents == []


class TestTextSplitting:
    """텍스트 분할 테스트"""

    @pytest.mark.unit
    def test_split_documents(self, document_loader, sample_markdown_files):
        """문서 분할"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        # 먼저 문서 로드
        documents = document_loader.load_directory(Config.MARKDOWN_DIR, ["md"])

        if not documents:
            pytest.skip("로드된 문서가 없습니다")

        # 분할
        chunks = document_loader.split_documents(documents)

        assert chunks is not None
        assert isinstance(chunks, list)
        # 분할 후 청크 수가 원본 문서 수보다 크거나 같아야 함
        assert len(chunks) >= len(documents)

    @pytest.mark.unit
    def test_split_documents_chunk_size(self, custom_document_loader, sample_markdown_files):
        """청크 크기 확인"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        documents = custom_document_loader.load_directory(Config.MARKDOWN_DIR, ["md"])

        if not documents:
            pytest.skip("로드된 문서가 없습니다")

        chunks = custom_document_loader.split_documents(documents)

        # 대부분의 청크가 설정된 크기보다 작거나 같아야 함
        for chunk in chunks:
            # 마지막 청크는 작을 수 있으므로 유연하게 검사
            assert len(chunk.page_content) <= custom_document_loader.chunk_size + 100


class TestLoadAndSplit:
    """로드 및 분할 통합 테스트"""

    @pytest.mark.integration
    def test_load_and_split_directory(self, document_loader, markdown_dir):
        """디렉토리 로드 및 분할"""
        chunks = document_loader.load_and_split(markdown_dir, is_directory=True)

        assert isinstance(chunks, list)

    @pytest.mark.integration
    def test_load_and_split_file(self, document_loader, sample_markdown_files):
        """파일 로드 및 분할"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        file_path = sample_markdown_files[0]
        chunks = document_loader.load_and_split(file_path, is_directory=False)

        assert isinstance(chunks, list)
        assert len(chunks) > 0


class TestStatistics:
    """통계 기능 테스트"""

    @pytest.mark.unit
    def test_get_statistics(self, document_loader, sample_markdown_files):
        """통계 정보 생성"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        documents = document_loader.load_directory(Config.MARKDOWN_DIR, ["md"])

        if not documents:
            pytest.skip("로드된 문서가 없습니다")

        stats = document_loader.get_statistics(documents)

        assert 'total_documents' in stats
        assert 'total_characters' in stats
        assert 'average_characters' in stats
        assert 'file_types' in stats

        assert stats['total_documents'] == len(documents)
        assert stats['total_characters'] > 0
        assert isinstance(stats['file_types'], dict)

    @pytest.mark.unit
    def test_display_statistics(self, document_loader, sample_markdown_files, capsys):
        """통계 정보 출력"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        documents = document_loader.load_directory(Config.MARKDOWN_DIR, ["md"])

        if not documents:
            pytest.skip("로드된 문서가 없습니다")

        document_loader.display_statistics(documents)
        captured = capsys.readouterr()

        assert "문서 통계" in captured.out
        assert "총 문서 수" in captured.out
