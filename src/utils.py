"""
유틸리티 함수 모듈
공통으로 사용되는 헬퍼 함수들을 제공
"""
import os
from pathlib import Path
from typing import List, Optional
from colorama import Fore, Style, init

# colorama 초기화
init(autoreset=True)


def ensure_dir(directory: str | Path) -> Path:
    """
    디렉토리가 존재하지 않으면 생성

    Args:
        directory: 생성할 디렉토리 경로

    Returns:
        Path: 생성된 디렉토리 경로
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_file_extension(file_path: str | Path) -> str:
    """
    파일 확장자 추출 (소문자, 점 제외)

    Args:
        file_path: 파일 경로

    Returns:
        str: 확장자 (예: 'pdf', 'md')
    """
    return Path(file_path).suffix.lower().lstrip('.')


def list_files_in_directory(
    directory: str | Path,
    extensions: Optional[List[str]] = None,
    recursive: bool = False
) -> List[Path]:
    """
    디렉토리에서 특정 확장자 파일 목록 반환

    Args:
        directory: 검색할 디렉토리
        extensions: 필터링할 확장자 리스트 (예: ['pdf', 'md'])
        recursive: 하위 디렉토리도 검색할지 여부

    Returns:
        List[Path]: 파일 경로 리스트
    """
    path = Path(directory)

    if not path.exists():
        return []

    if recursive:
        files = path.rglob('*')
    else:
        files = path.glob('*')

    # 파일만 필터링
    files = [f for f in files if f.is_file()]

    # 확장자 필터링
    if extensions:
        extensions = [ext.lower().lstrip('.') for ext in extensions]
        files = [f for f in files if get_file_extension(f) in extensions]

    return sorted(files)


def validate_api_key(api_key: Optional[str]) -> bool:
    """
    OpenAI API 키 유효성 검사

    Args:
        api_key: API 키

    Returns:
        bool: 유효 여부

    Raises:
        ValueError: API 키가 없거나 형식이 잘못된 경우
    """
    if not api_key:
        raise ValueError(
            "OpenAI API 키가 설정되지 않았습니다.\n"
            ".env 파일에 OPENAI_API_KEY를 설정하세요."
        )

    if not api_key.startswith('sk-'):
        raise ValueError(
            "OpenAI API 키 형식이 올바르지 않습니다.\n"
            "API 키는 'sk-'로 시작해야 합니다."
        )

    return True


def print_colored(message: str, color: str = "white", bold: bool = False, end: str = "\n") -> None:
    """
    터미널에 색상 출력

    Args:
        message: 출력할 메시지
        color: 색상 (red, green, yellow, blue, magenta, cyan, white)
        bold: 굵게 표시 여부
        end: 줄 끝 문자 (기본값: "\n")
    """
    color_map = {
        "red": Fore.RED,
        "green": Fore.GREEN,
        "yellow": Fore.YELLOW,
        "blue": Fore.BLUE,
        "magenta": Fore.MAGENTA,
        "cyan": Fore.CYAN,
        "white": Fore.WHITE,
    }

    color_code = color_map.get(color.lower(), Fore.WHITE)
    style = Style.BRIGHT if bold else ""

    print(f"{style}{color_code}{message}{Style.RESET_ALL}", end=end)


def format_docs(docs: List) -> str:
    """
    검색된 문서들을 포맷팅하여 단일 문자열로 변환

    Args:
        docs: 문서 리스트 (LangChain Document 객체)

    Returns:
        str: 포맷팅된 문서 내용
    """
    formatted = []
    for i, doc in enumerate(docs, 1):
        content = doc.page_content
        metadata = doc.metadata

        # 문서 소스 정보
        source = metadata.get('source', 'Unknown')
        source_name = Path(source).name if source != 'Unknown' else source

        formatted.append(f"[Document {i} - {source_name}]")
        formatted.append(content)
        formatted.append("-" * 80)

    return "\n".join(formatted)


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    텍스트를 지정된 길이로 자르기

    Args:
        text: 원본 텍스트
        max_length: 최대 길이
        suffix: 잘린 경우 추가할 접미사

    Returns:
        str: 잘린 텍스트
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def count_tokens_estimate(text: str) -> int:
    """
    텍스트의 대략적인 토큰 수 추정
    (정확한 계산은 tiktoken 사용)

    Args:
        text: 텍스트

    Returns:
        int: 추정 토큰 수
    """
    # 간단한 추정: 단어 수 * 1.3 (영어 기준)
    # 한국어는 더 많은 토큰을 사용하므로 * 2
    words = text.split()
    return int(len(words) * 1.5)


def print_separator(char: str = "=", length: int = 80, color: str = "cyan") -> None:
    """
    구분선 출력

    Args:
        char: 구분선 문자
        length: 구분선 길이
        color: 색상
    """
    print_colored(char * length, color)


def print_header(title: str, color: str = "cyan") -> None:
    """
    헤더 출력

    Args:
        title: 제목
        color: 색상
    """
    print_separator(color=color)
    print_colored(title.center(80), color, bold=True)
    print_separator(color=color)


if __name__ == "__main__":
    # 테스트 코드
    print_header("Utility Functions Test")

    print_colored("Testing colored output:", "green", bold=True)
    print_colored("Red message", "red")
    print_colored("Yellow message", "yellow")
    print_colored("Blue message", "blue")

    print_separator()

    # 파일 리스팅 테스트
    print_colored("Testing file listing:", "green", bold=True)
    md_files = list_files_in_directory("data/markdown", ["md"])
    print(f"Found {len(md_files)} markdown files")

    pdf_files = list_files_in_directory("data/pdf", ["pdf"])
    print(f"Found {len(pdf_files)} PDF files")
