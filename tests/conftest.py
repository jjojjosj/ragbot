"""
pytest 설정 및 공통 fixture
"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import pytest
from config import Config


@pytest.fixture(scope="session")
def config():
    """Config 인스턴스 fixture"""
    return Config


@pytest.fixture(scope="session")
def data_dir():
    """데이터 디렉토리 경로 fixture"""
    return Config.DATA_DIR


@pytest.fixture(scope="session")
def markdown_dir():
    """마크다운 디렉토리 경로 fixture"""
    return Config.MARKDOWN_DIR


@pytest.fixture(scope="session")
def pdf_dir():
    """PDF 디렉토리 경로 fixture"""
    return Config.PDF_DIR


@pytest.fixture
def sample_markdown_files(markdown_dir):
    """샘플 마크다운 파일 목록 fixture"""
    from src.utils import list_files_in_directory
    return list_files_in_directory(markdown_dir, ["md"])


@pytest.fixture
def sample_pdf_files(pdf_dir):
    """샘플 PDF 파일 목록 fixture"""
    from src.utils import list_files_in_directory
    return list_files_in_directory(pdf_dir, ["pdf"])
