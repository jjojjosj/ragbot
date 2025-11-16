# RAG Bot

OpenAI API(또는 로컬 LLM)와 LangChain을 활용한 마크다운 및 PDF 파일 RAG(Retrieval-Augmented Generation) 챗봇

## 프로젝트 개요

마크다운(.md)과 PDF(.pdf) 파일을 벡터 데이터베이스에 저장하고, 사용자의 질문에 대해 관련 문서를 검색하여 LLM을 통해 정확한 답변을 제공하는 CLI 기반 RAG 시스템입니다.

## 주요 기능

### 핵심 기능
- **다양한 문서 형식 지원**: 마크다운(.md)과 PDF(.pdf) 파일 자동 로딩
- **벡터 임베딩**: Ollama 임베딩 (nomic-embed-text) 또는 OpenAI 임베딩
- **Multi-Query Retrieval** ✨: 한글 쿼리를 영어 등으로 자동 변환하여 검색 품질 향상
- **MMR 검색**: 유사도와 다양성을 모두 고려한 검색
- **대화 히스토리**: 이전 대화 맥락을 유지한 연속 대화
- **스트리밍 응답**: 실시간 토큰 스트리밍 출력

### CLI 명령어
- `/help` - 도움말 표시
- `/quit` - 프로그램 종료
- `/clear` - 대화 히스토리 초기화
- `/history` - 대화 히스토리 표시
- `/stats` - 세션 통계 표시
- `/reload` - 문서 재로드 및 벡터 스토어 재구성
- `/search <query>` - 문서 검색
- `/memory <on|off>` - 대화 메모리 토글
- `/search-type <similarity|mmr>` - 검색 타입 변경

## 시스템 아키텍처

```
┌─────────────────┐
│  사용자 질문     │
└────────┬────────┘
         │
         ▼
┌────────────────────────────────┐
│  Multi-Query Retrieval          │
│  - 한글 → 영어 자동 변환         │
│  - 학술적 변형                   │
│  - 키워드 확장                   │
└────────┬───────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  벡터 검색 (Similarity/MMR)  │
│  - ChromaDB 벡터 스토어       │
│  - Ollama nomic-embed-text   │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  문서 통합 및 중복 제거       │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  LLM 응답 생성 (LCEL)        │
│  - Ollama gpt-oss:20b        │
│  - 대화 히스토리 포함         │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────┐
│  스트리밍 응답   │
└─────────────────┘
```

## 프로젝트 구조

```
ragbot/
├── main.py                 # 메인 CLI 애플리케이션
├── config.py               # 설정 관리
├── requirements.txt        # 의존성 패키지
├── .env                    # 환경 변수
├── .env.example            # 환경 변수 예시
├── progress.md             # 개발 진행 상황
│
├── data/                   # 원본 문서 저장
│   ├── markdown/           # 마크다운 파일 (sample1-3.md)
│   └── pdf/                # PDF 파일
│
├── src/
│   ├── __init__.py
│   ├── document_loader.py  # 문서 로딩 (마크다운/PDF)
│   ├── vectorstore.py      # 벡터 스토어 관리 (ChromaDB)
│   ├── agent.py            # RAG 에이전트 (Multi-query 포함)
│   └── utils.py            # 유틸리티 함수
│
├── vectorstore/            # ChromaDB 저장소
│   └── chroma/
│
└── tests/                  # pytest 테스트 (86개)
    ├── conftest.py
    ├── test_config.py
    ├── test_document_loader.py
    ├── test_vectorstore.py
    ├── test_agent.py
    └── test_multi_query.py  # Multi-query retrieval 테스트
```

## 설치 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd ragbot
```

### 2. 가상환경 생성 (uv 사용)

```bash
# uv 설치 (없는 경우)
pip install uv

# 의존성 설치
uv pip install -r requirements.txt
```

### 3. 환경 변수 설정

`.env.example` 파일을 `.env`로 복사하고 설정합니다:

```bash
cp .env.example .env
```

`.env` 파일 내용:
```env
# OpenAI API Configuration (로컬 LLM 사용 시)
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1

# Model Configuration
OPENAI_MODEL=gpt-oss:20b
EMBEDDING_MODEL=nomic-embed-text

# RAG Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=10

# Vector Store Configuration
VECTOR_STORE_TYPE=chroma
VECTOR_STORE_PATH=./vectorstore/chroma
```

### 4. Ollama 설정 (로컬 LLM 사용 시)

```bash
# Ollama 설치
# https://ollama.ai 에서 다운로드

# 필요한 모델 다운로드
ollama pull gpt-oss:20b
ollama pull nomic-embed-text
```

## 사용 방법

### 1. 문서 추가

`data/markdown/` 또는 `data/pdf/` 디렉토리에 문서를 추가합니다.

```bash
# 예시
cp your-document.md data/markdown/
cp your-document.pdf data/pdf/
```

### 2. 애플리케이션 실행

```bash
python main.py
```

### 3. 대화 시작

```
================================================================================
                       RAGBot - Ask me anything!
================================================================================
Commands: /help, /quit, /clear, /history, /stats, /reload, /search, /memory, /search-type

You: RAG란 무엇인가요?

Searching documents... 🔍

**RAG( Retrieval‑Augmented Generation )**
RAG는 "검색 기반 보강 생성"을 의미합니다.
- 먼저 **벡터 스토어(예: Chroma, FAISS)** 에 문서들을 임베딩해 저장합니다.
- 사용자가 질문을 하면 **retriever** 가 가장 관련성 높은 문서를 찾아내고,
- 그 문서 내용과 함께 **LLM** 으로 답변을 생성합니다.

출처: C:\path\to\data\markdown\sample2.md
```

## 기술 스택

### 핵심 라이브러리
- **Python**: 3.12+
- **LangChain**: 1.0.7 (RAG 파이프라인)
- **LangChain-OpenAI**: 1.0.3
- **LangChain-Community**: 0.4.1
- **LangChain-Chroma**: 1.0.0
- **ChromaDB**: 1.3.4 (벡터 데이터베이스)
- **Colorama**: 0.4.6 (콘솔 컬러 출력)
- **python-dotenv**: 1.2.1

### 문서 처리
- **PyPDF**: 6.2.0 (PDF 파일)
- **pdfplumber**: 0.11.8
- **unstructured**: 0.18.20 (마크다운 파일)

## 주요 구현 완료 사항

### ✅ Phase 1-6: 완료
- [x] 기본 인프라 (설정, 유틸리티)
- [x] 문서 로더 (마크다운, PDF)
- [x] 벡터 스토어 (ChromaDB, Ollama 임베딩)
- [x] MMR 검색
- [x] RAG 에이전트 (LCEL 체인, 메모리)
- [x] CLI 애플리케이션
- [x] **Multi-Query Retrieval** (한글 임베딩 품질 개선)
- [x] pytest 테스트 (86개)

### 🚀 Phase 7: 진행 중
- [x] Multi-query retrieval 테스트 (10개 추가)
- [ ] main.py 테스트
- [ ] 문서화 완성
- [ ] 성능 최적화

## 설정 옵션

### 문서 처리
- `CHUNK_SIZE`: 문서 청크 크기 (기본값: 1000)
- `CHUNK_OVERLAP`: 청크 간 겹침 크기 (기본값: 200)

### 검색
- `TOP_K_RESULTS`: 검색할 문서 수 (기본값: 10)
- `SEARCH_TYPE`: 검색 타입 - similarity 또는 mmr

### LLM
- `OPENAI_MODEL`: LLM 모델 이름
- `OPENAI_BASE_URL`: 로컬 LLM 서버 URL
- `TEMPERATURE`: 생성 온도 (기본값: 0.7)

### 임베딩
- `EMBEDDING_MODEL`: 임베딩 모델 (nomic-embed-text, text-embedding-3-small 등)

## Multi-Query Retrieval

### 문제
한글 쿼리 사용 시 nomic-embed-text 모델의 임베딩 품질이 낮아 관련 문서 검색 실패

### 해결
LLM을 사용하여 사용자 쿼리를 다양한 형태로 자동 변환:
1. 한글 → 영어 번역
2. 학술적/공식적 변형
3. 키워드 확장

여러 쿼리로 검색 후 중복 제거하여 검색 커버리지 확대

### 효과
- "RAG가 뭐야?" (한글) → 마크다운 문서 검색 성공 ✅
- PDF 압도 문제 해결 (PDF 577청크 vs 마크다운 6청크)

## 테스트

```bash
# 전체 테스트 실행 (커버리지 포함)
pytest -m "not slow"

# 커버리지 HTML 리포트 생성
pytest tests/ -m "not slow" --cov-report=html
# 리포트 확인: htmlcov/index.html

# Multi-query 테스트만 실행
pytest tests/test_multi_query.py -v

# 특정 마커 테스트
pytest -m unit
pytest -m integration
```

### 테스트 현황
- ✅ Config: 13개
- ✅ DocumentLoader: 21개
- ✅ VectorStore: 30개
- ✅ Agent: 13개
- ✅ Multi-query: 10개
- ✅ Main (RAGBotApp): 42개
- **총 129개 테스트 통과** (non-slow)

### 코드 커버리지
- **전체 커버리지: 75.88%**
- config.py: 97.96%
- src/document_loader.py: 90.27%
- src/vectorstore.py: 76.30%
- main.py: 72.22%
- src/agent.py: 68.15%
- src/utils.py: 62.07%

자세한 커버리지 리포트는 [COVERAGE.md](docs/COVERAGE.md)를 참조하세요.

## 문제 해결

### Q: "RAG가 뭐야?" 질문에 "정보를 찾을 수 없습니다" 응답
**A**: Multi-query retrieval이 활성화되어 있는지 확인하고, TOP_K_RESULTS를 10 이상으로 설정하세요.

### Q: PDF만 검색되고 마크다운이 검색 안됨
**A**: PDF 파일이 클 경우 청크 수가 압도적으로 많아 k 값을 늘려야 합니다. `.env`에서 `TOP_K_RESULTS=10` 설정 권장.

### Q: Ollama 연결 실패
**A**: Ollama 서버가 실행 중인지 확인하고, `.env`의 `OPENAI_BASE_URL`이 올바른지 확인하세요.

## 라이선스

MIT License

## 기여

이슈 및 풀 리퀘스트는 언제나 환영합니다!

## 문서

- **[API 문서](docs/API.md)**: 전체 API 레퍼런스
- **[아키텍처 문서](docs/ARCHITECTURE.md)**: 시스템 아키텍처 및 설계
- **[커버리지 리포트](docs/COVERAGE.md)**: 코드 커버리지 분석 및 개선 방안
- **[개발 진행 상황](progress.md)**: 상세한 개발 기록

## 참고 자료

- [LangChain 공식 문서](https://python.langchain.com/)
- [Ollama 공식 사이트](https://ollama.ai/)
- [ChromaDB 문서](https://docs.trychroma.com/)
