"""
RAG Bot Configuration
환경 변수와 애플리케이션 설정을 관리하는 모듈
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 프로젝트 루트 디렉토리
BASE_DIR = Path(__file__).resolve().parent


class Config:
    """애플리케이션 설정 클래스"""

    # ========================================
    # API 설정
    # ========================================
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    # OpenAI API Base URL (로컬 LLM 사용 시 변경 가능)
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", None)

    # ========================================
    # 모델 설정
    # ========================================
    # LLM 모델 (gpt-4, gpt-4-turbo, gpt-3.5-turbo 등)
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

    # 임베딩 모델
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    # LLM 응답 창의성 (0.0 = 결정적, 1.0 = 창의적)
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

    # 최대 토큰 수
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))

    # ========================================
    # 문서 처리 설정
    # ========================================
    # 문서 청크 크기 (문자 단위)
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))

    # 청크 간 겹치는 크기 (문맥 유지를 위해)
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

    # ========================================
    # 검색 설정
    # ========================================
    # 검색할 관련 문서 개수
    TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "3"))

    # 유사도 검색 알고리즘 (similarity, mmr)
    SEARCH_TYPE = os.getenv("SEARCH_TYPE", "similarity")

    # ========================================
    # 경로 설정
    # ========================================
    # 데이터 디렉토리
    DATA_DIR = BASE_DIR / "data"
    MARKDOWN_DIR = DATA_DIR / "markdown"
    PDF_DIR = DATA_DIR / "pdf"

    # 벡터 스토어 설정
    VECTOR_STORE_TYPE = os.getenv("VECTOR_STORE_TYPE", "chroma")
    VECTOR_STORE_PATH = BASE_DIR / os.getenv("VECTOR_STORE_PATH", "vectorstore/chroma")

    # ========================================
    # 프롬프트 템플릿
    # ========================================
    SYSTEM_PROMPT = """당신은 제공된 문서를 기반으로 질문에 답변하는 AI 어시스턴트입니다.

다음 규칙을 따라주세요:
1. 제공된 문서(Context)의 내용을 기반으로만 답변하세요.
2. 문서에 없는 내용은 추측하지 말고, "제공된 문서에서 해당 정보를 찾을 수 없습니다"라고 답변하세요.
3. 답변은 명확하고 간결하게 작성하세요.
4. 가능한 경우 문서의 관련 부분을 인용하세요.
"""

    QA_PROMPT_TEMPLATE = """Context:
{context}

Question: {question}

Answer:"""

    # ========================================
    # 로깅 설정
    # ========================================
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls):
        """설정 유효성 검사"""
        if not cls.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY가 설정되지 않았습니다. "
                ".env 파일을 확인하세요."
            )

        # 디렉토리 생성
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.MARKDOWN_DIR.mkdir(exist_ok=True)
        cls.PDF_DIR.mkdir(exist_ok=True)
        cls.VECTOR_STORE_PATH.parent.mkdir(parents=True, exist_ok=True)

        return True

    @classmethod
    def display(cls):
        """현재 설정 출력"""
        print("=" * 50)
        print("RAG Bot Configuration")
        print("=" * 50)
        print(f"OpenAI Model: {cls.OPENAI_MODEL}")
        print(f"OpenAI Base URL: {cls.OPENAI_BASE_URL or 'Default (OpenAI)'}")
        print(f"Embedding Model: {cls.EMBEDDING_MODEL}")
        print(f"Temperature: {cls.TEMPERATURE}")
        print(f"Chunk Size: {cls.CHUNK_SIZE}")
        print(f"Chunk Overlap: {cls.CHUNK_OVERLAP}")
        print(f"Top K Results: {cls.TOP_K_RESULTS}")
        print(f"Vector Store: {cls.VECTOR_STORE_TYPE}")
        print(f"Vector Store Path: {cls.VECTOR_STORE_PATH}")
        print("=" * 50)


# 설정 인스턴스 (싱글톤 패턴)
config = Config()
