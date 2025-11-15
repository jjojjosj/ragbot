# RAG Bot

OpenAI API와 LangChain을 활용한 마크다운 및 PDF 파일 RAG(Retrieval-Augmented Generation) 에이전트

## 프로젝트 개요

이 프로젝트는 마크다운(.md)과 PDF(.pdf) 파일을 벡터 데이터베이스에 저장하고, 사용자의 질문에 대해 관련 문서를 검색하여 OpenAI API를 통해 정확한 답변을 제공하는 RAG 시스템입니다.

## 주요 기능

- **다양한 문서 형식 지원**: 마크다운(.md)과 PDF(.pdf) 파일 처리
- **벡터 임베딩**: OpenAI 임베딩 모델을 사용한 문서 벡터화
- **의미 기반 검색**: 사용자 질문과 유사한 문서 청크 검색
- **컨텍스트 기반 응답**: 검색된 문서를 기반으로 한 정확한 답변 생성
- **대화 히스토리**: 이전 대화 맥락을 고려한 연속적인 대화 지원

## 시스템 아키텍처

```
┌─────────────────┐
│  사용자 질문     │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│  문서 로딩 및 전처리         │
│  - 마크다운 파일 로더        │
│  - PDF 파일 로더             │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  문서 청킹 (Chunking)        │
│  - RecursiveCharacterSplitter│
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  벡터 임베딩 생성            │
│  - OpenAI Embeddings         │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  벡터 스토어 저장            │
│  - ChromaDB / FAISS          │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  유사도 검색 (Retrieval)     │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  LLM 응답 생성               │
│  - OpenAI GPT-4/GPT-3.5      │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────┐
│  응답 반환      │
└─────────────────┘
```

## 프로젝트 구조

```
ragbot/
├── main.py                 # 메인 실행 파일
├── config.py               # 설정 파일
├── requirements.txt        # 의존성 패키지
├── .env                    # 환경 변수 (OpenAI API 키)
├── .env.example            # 환경 변수 예시
├── .gitignore             # Git 무시 파일
├── README.md              # 프로젝트 문서
│
├── data/                  # 원본 문서 저장
│   ├── markdown/          # 마크다운 파일
│   └── pdf/               # PDF 파일
│
├── src/
│   ├── __init__.py
│   ├── document_loader.py  # 문서 로딩 모듈
│   ├── vectorstore.py      # 벡터 스토어 관리
│   ├── retriever.py        # 문서 검색 모듈
│   ├── agent.py            # RAG 에이전트 로직
│   └── utils.py            # 유틸리티 함수
│
├── vectorstore/           # 벡터 DB 저장소
│   └── chroma/            # ChromaDB 데이터
│
└── tests/                 # 테스트 코드
    ├── __init__.py
    └── test_agent.py
```

## 설치 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd ragbot
```

### 2. 가상환경 생성 및 활성화

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. 의존성 패키지 설치

```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정

`.env.example` 파일을 `.env`로 복사하고 OpenAI API 키를 설정합니다.

```bash
cp .env.example .env
```

`.env` 파일 내용:
```
OPENAI_API_KEY=your-api-key-here
```

## 사용 방법

### 1. 문서 추가

`data/markdown/` 또는 `data/pdf/` 디렉토리에 문서 파일을 추가합니다.

### 2. 에이전트 실행

```bash
python main.py
```

### 3. 질문하기

터미널에서 질문을 입력하면 관련 문서를 검색하여 답변을 제공합니다.

```
질문을 입력하세요 (종료: exit): 마크다운 문서의 주요 내용은 무엇인가요?
```

## 기술 스택

- **Python**: 3.9+
- **LangChain**: RAG 파이프라인 구축
- **OpenAI API**: 임베딩 및 텍스트 생성
- **ChromaDB/FAISS**: 벡터 데이터베이스
- **PyPDF2/pdfplumber**: PDF 파일 처리
- **python-dotenv**: 환경 변수 관리

## 주요 구현 계획

### Phase 1: 기본 인프라 구축
- [x] 프로젝트 구조 설계
- [ ] 환경 설정 및 의존성 관리
- [ ] 문서 로더 구현 (마크다운, PDF)
- [ ] 벡터 스토어 설정 (ChromaDB)

### Phase 2: RAG 파이프라인 구현
- [ ] 문서 청킹 로직 구현
- [ ] OpenAI 임베딩 통합
- [ ] 유사도 검색 기능 구현
- [ ] LLM 체인 구성

### Phase 3: 에이전트 고도화
- [ ] 대화 히스토리 관리
- [ ] 프롬프트 엔지니어링
- [ ] 응답 품질 개선
- [ ] 에러 핸들링

### Phase 4: 최적화 및 배포
- [ ] 성능 최적화
- [ ] 로깅 시스템 추가
- [ ] 테스트 코드 작성
- [ ] CLI 인터페이스 개선

## 설정 옵션

`config.py`에서 다음 설정을 조정할 수 있습니다:

- `CHUNK_SIZE`: 문서 청크 크기 (기본값: 1000)
- `CHUNK_OVERLAP`: 청크 간 겹치는 크기 (기본값: 200)
- `MODEL_NAME`: OpenAI 모델 (기본값: "gpt-4")
- `EMBEDDING_MODEL`: 임베딩 모델 (기본값: "text-embedding-3-small")
- `TOP_K`: 검색할 문서 수 (기본값: 3)

## 라이선스

MIT License

## 기여

이슈 및 풀 리퀘스트는 언제나 환영합니다!

## 문의

프로젝트 관련 문의사항은 이슈를 통해 남겨주세요.
