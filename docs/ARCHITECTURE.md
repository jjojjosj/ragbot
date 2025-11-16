# RAG Bot 아키텍처

## 시스템 개요

RAG Bot은 검색 증강 생성(Retrieval-Augmented Generation) 기술을 사용하여 문서 기반 질의응답을 제공하는 시스템입니다.

## 전체 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                       RAGBotApp (main.py)                   │
│                    대화형 CLI 애플리케이션                    │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ 사용자 입력/출력
                      │
        ┌─────────────┴────────────┐
        │                          │
        ▼                          ▼
┌──────────────┐          ┌──────────────┐
│  RAGAgent    │          │    Utils     │
│ (agent.py)   │          │  (utils.py)  │
└──────┬───────┘          └──────────────┘
       │                   색상 출력, 포맷팅
       │
       ├─────────────┬─────────────────────┐
       │             │                     │
       ▼             ▼                     ▼
┌─────────────┐ ┌──────────────┐  ┌──────────────┐
│     LLM     │ │  Retriever   │  │   Memory     │
│  (ChatGPT)  │ │ (Multi-Query)│  │ (ChatHistory)│
└─────────────┘ └──────┬───────┘  └──────────────┘
                       │
                       ▼
             ┌──────────────────┐
             │ VectorStoreManager│
             │ (vectorstore.py) │
             └─────────┬─────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌─────────────┐ ┌────────────┐ ┌──────────┐
│  Embeddings │ │  ChromaDB  │ │Statistics│
│  (OpenAI/   │ │  (Vector   │ │(문서 통계)│
│   Ollama)   │ │   Store)   │ │          │
└─────────────┘ └─────┬──────┘ └──────────┘
                      │
                      ▼
             ┌──────────────────┐
             │ DocumentLoader   │
             │(document_loader.py)│
             └─────────┬─────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌─────────────┐ ┌────────────┐ ┌──────────┐
│  Markdown   │ │    PDF     │ │Text      │
│   Loader    │ │   Loader   │ │Splitter  │
└─────────────┘ └────────────┘ └──────────┘
        │              │              │
        └──────────────┴──────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │  data/markdown/ │
              │  data/pdf/      │
              │ (원본 문서 파일) │
              └─────────────────┘
```

## 컴포넌트 설명

### 1. RAGBotApp (main.py)

**역할**: 대화형 CLI 인터페이스 제공

**주요 기능**:
- 사용자 입력 처리
- CLI 명령어 라우팅 (9개 명령어)
- 세션 통계 관리
- 스트리밍/비스트리밍 응답 처리

**의존성**:
- RAGAgent (질의응답)
- VectorStoreManager (문서 관리)
- DocumentLoader (문서 로딩)
- Utils (출력 포맷팅)

### 2. RAGAgent (src/agent.py)

**역할**: RAG 기반 질의응답 엔진

**주요 기능**:
- Multi-Query Retrieval (한글 임베딩 품질 문제 해결)
- 대화 메모리 관리 (ChatHistory)
- 스트리밍/비스트리밍 응답
- 프롬프트 엔지니어링

**핵심 프로세스**:
```
사용자 질문
    │
    ▼
Multi-Query 변환 (한글→영어, 학술적 변형, 키워드 확장)
    │
    ▼
여러 쿼리로 병렬 검색
    │
    ▼
중복 제거 및 통합
    │
    ▼
관련 문서 컨텍스트 구성
    │
    ▼
LLM 프롬프트 생성 (시스템 프롬프트 + 컨텍스트 + 질문)
    │
    ▼
답변 생성 (스트리밍/비스트리밍)
    │
    ▼
대화 히스토리 업데이트
```

**의존성**:
- VectorStoreManager (문서 검색)
- ChatOpenAI (LLM)
- ChatPromptTemplate (프롬프트)

### 3. VectorStoreManager (src/vectorstore.py)

**역할**: 벡터 데이터베이스 관리

**주요 기능**:
- 문서 임베딩 생성 (OpenAI/Ollama)
- ChromaDB 벡터 스토어 관리
- 유사도 검색 (Similarity Search)
- MMR 검색 (Maximal Marginal Relevance)
- 증분 업데이트 (add_documents)

**검색 알고리즘**:

**Similarity Search**:
```
쿼리 → 임베딩 → 코사인 유사도 계산 → Top-K 문서 반환
```

**MMR (Maximal Marginal Relevance)**:
```
쿼리 → 임베딩 → Fetch-K 후보 검색
    │
    ▼
다양성 계산 (이미 선택된 문서와의 유사도)
    │
    ▼
관련성 × lambda + 다양성 × (1-lambda) 최적화
    │
    ▼
Top-K 문서 반환
```

**의존성**:
- ChromaDB (벡터 DB)
- OpenAIEmbeddings / OllamaEmbeddings

### 4. DocumentLoader (src/document_loader.py)

**역할**: 문서 로딩 및 전처리

**주요 기능**:
- 마크다운 파일 로딩 (UnstructuredMarkdownLoader)
- PDF 파일 로딩 (PyPDFLoader)
- 텍스트 청킹 (RecursiveCharacterTextSplitter)
- 메타데이터 보존 (source, file_type, page)
- 통계 정보 제공

**청킹 프로세스**:
```
원본 문서
    │
    ▼
RecursiveCharacterTextSplitter
(chunk_size=1000, overlap=200)
    │
    ├─ 구분자: ["\n\n", "\n", " ", ""]
    │
    ▼
청크 리스트 (메타데이터 포함)
    │
    ▼
벡터 스토어로 전달
```

**지원 형식**:
- Markdown (.md, .markdown)
- PDF (.pdf)

### 5. Config (config.py)

**역할**: 중앙 설정 관리

**설정 카테고리**:
- API 설정 (OpenAI API Key, Base URL)
- 모델 설정 (LLM, Embedding 모델)
- 문서 처리 (Chunk Size, Overlap)
- 디렉토리 경로
- 프롬프트 템플릿

**환경 변수 로딩**:
```
.env 파일 → dotenv.load_dotenv() → Config 클래스 속성
```

### 6. Utils (src/utils.py)

**역할**: 유틸리티 함수 제공

**주요 기능**:
- 색상 출력 (colorama)
- 텍스트 포맷팅
- 구분선 출력
- 텍스트 자르기

## 데이터 플로우

### 초기화 플로우

```
RAGBotApp 초기화
    │
    ▼
Config.validate() (설정 검증)
    │
    ▼
DocumentLoader 생성
    │
    ▼
VectorStoreManager 생성
    │
    ├─ 기존 벡터 스토어 로드 시도
    │   └─ 성공 → RAGAgent 생성
    │
    └─ 실패 → 문서 로딩
        │
        ├─ 마크다운 로드
        ├─ PDF 로드
        │
        ▼
        청킹 (RecursiveCharacterTextSplitter)
        │
        ▼
        임베딩 생성 및 벡터 스토어 생성
        │
        ▼
        RAGAgent 생성
```

### 질의응답 플로우

```
사용자 질문 입력
    │
    ▼
RAGBotApp.ask(question)
    │
    ▼
RAGAgent.ask(question)
    │
    ├─ Multi-Query 변환 (LLM)
    │   ├─ 한글 → 영어
    │   ├─ 학술적 변형
    │   └─ 키워드 확장
    │
    ▼
여러 쿼리로 병렬 검색
    │
    ├─ Query 1 → Retriever → Docs
    ├─ Query 2 → Retriever → Docs
    ├─ Query 3 → Retriever → Docs
    └─ Query 4 → Retriever → Docs
    │
    ▼
중복 제거 (첫 100자 해싱)
    │
    ▼
통합 문서 리스트
    │
    ▼
프롬프트 구성
    │
    ├─ System Prompt
    ├─ 대화 히스토리 (메모리 활성화 시)
    ├─ Context (검색된 문서)
    └─ Question
    │
    ▼
LLM 호출 (ChatOpenAI)
    │
    ├─ 스트리밍 → 청크별 출력
    └─ 비스트리밍 → 전체 응답 반환
    │
    ▼
대화 히스토리 업데이트
    │
    ▼
답변 출력
```

### 문서 검색 플로우

```
검색 쿼리
    │
    ▼
Multi-Query 변환 (RAGAgent)
    │
    ▼
VectorStoreManager.get_retriever()
    │
    ├─ Similarity Search
    │   │
    │   ▼
    │   쿼리 임베딩 → 코사인 유사도 → Top-K
    │
    └─ MMR Search
        │
        ▼
        쿼리 임베딩 → Fetch-K 후보
        │
        ▼
        관련성/다양성 최적화 → Top-K
    │
    ▼
Document 리스트 반환
```

## Multi-Query Retrieval 아키텍처

### 문제 배경

- **문제**: nomic-embed-text 모델의 한글 임베딩 품질이 낮음
- **증상**: 한글 쿼리 "RAG가 뭐야?" → PDF만 검색, 마크다운 검색 실패
- **원인**:
  - PDF 파일 크기 압도 (577 청크 vs 6 청크)
  - 한글 임베딩의 낮은 의미 유사도

### 해결 아키텍처

```
사용자 질문 (한글)
    │
    ▼
Query Transformer LLM (temperature=0.0)
    │
    ├─ 프롬프트:
    │   "Generate 3 alternative queries:
    │    1. English translation
    │    2. Formal/academic version
    │    3. Expanded keywords"
    │
    ▼
Alternative Queries
    ├─ Original: "RAG가 뭐야?"
    ├─ English: "What is RAG?"
    ├─ Formal: "What is Retrieval-Augmented Generation?"
    └─ Keywords: "RAG retrieval augmented generation definition"
    │
    ▼
병렬 검색 (각 쿼리마다)
    │
    ├─ Base Retriever 호출 (k=10)
    ├─ 각 쿼리별 문서 수집
    │
    ▼
통합 및 중복 제거
    │
    ├─ 첫 100자 해싱
    ├─ 중복 제거
    │
    ▼
통합 문서 리스트 → LLM 전달
```

### 효과

- ✅ 한글 쿼리로도 영어 문서 검색 가능
- ✅ 검색 커버리지 확대 (4배 증가)
- ✅ PDF/마크다운 균형 개선

## 기술 스택

### Core Framework
- **LangChain 1.0.7**: RAG 파이프라인 구성
- **LangChain-OpenAI 1.0.3**: OpenAI 통합
- **LangChain-Community 0.4.1**: 커뮤니티 컴포넌트

### LLM & Embeddings
- **OpenAI API**: GPT-4, text-embedding-3-small
- **Ollama**: 로컬 LLM 지원 (gpt-oss:20b, nomic-embed-text)

### Vector Database
- **ChromaDB 1.3.4**: 벡터 저장 및 검색
- **FAISS 1.12.0**: 대안 벡터 DB (사용 가능)

### Document Processing
- **PyPDF 6.2.0**: PDF 파일 처리
- **PDFPlumber 0.11.8**: PDF 텍스트 추출
- **Unstructured**: 마크다운 로딩

### Utilities
- **python-dotenv 1.2.1**: 환경 변수 관리
- **colorama 0.4.6**: 콘솔 색상 출력
- **tiktoken 0.12.0**: 토큰 계산

## 성능 최적화

### 현재 구현

1. **Multi-Query Retrieval**: 검색 품질 향상
2. **청킹 최적화**: chunk_size=1000, overlap=200
3. **TOP_K 증가**: 3 → 10 (검색 커버리지 확대)

### 향후 개선 방안

1. **캐싱**:
   - LLM 응답 캐싱 (동일 질문 재사용)
   - 검색 결과 캐싱 (쿼리별)

2. **배치 처리**:
   - 임베딩 배치 생성
   - 문서 일괄 로딩

3. **비동기 처리**:
   - 병렬 Multi-Query 검색
   - 비동기 LLM 호출

4. **인덱싱 최적화**:
   - HNSW 인덱스 (ChromaDB)
   - 메타데이터 필터링

## 확장성

### 수평 확장

- **문서 분산**: 여러 컬렉션으로 분리
- **임베딩 모델 교체**: 더 나은 한글 모델 사용
- **LLM 교체**: 다양한 모델 지원

### 수직 확장

- **더 큰 청크**: 긴 컨텍스트 LLM 활용
- **더 많은 문서**: 효율적인 인덱싱

## 보안 고려사항

1. **API 키 관리**: .env 파일, 환경 변수
2. **파일 접근 제어**: 지정된 디렉토리만 로드
3. **입력 검증**: 명령어 인젝션 방지 (shlex.split)

## 테스트 전략

### 테스트 구조

```
tests/
├── test_config.py (13개)          # Config 모듈
├── test_document_loader.py (21개) # DocumentLoader
├── test_vectorstore.py (30개)     # VectorStore
├── test_agent.py (13개)           # RAGAgent
├── test_multi_query.py (10개)     # Multi-Query
└── test_main.py (42개)            # RAGBotApp

총 129개 테스트 (non-slow)
```

### 테스트 카테고리

- **단위 테스트**: 개별 함수/메서드
- **통합 테스트**: 컴포넌트 간 상호작용
- **E2E 테스트**: 전체 플로우 (slow 마커)

## 참고 자료

- [LangChain 공식 문서](https://python.langchain.com/)
- [ChromaDB 문서](https://docs.trychroma.com/)
- [OpenAI API 문서](https://platform.openai.com/docs)
- [API 문서](API.md)
- [README](../README.md)
