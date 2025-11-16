# RAG Bot 개발 진행 상황

## 프로젝트 개요
OpenAI API와 LangChain을 활용한 마크다운 및 PDF 파일 RAG(Retrieval-Augmented Generation) 에이전트 개발

---

## 전체 개발 단계

### Phase 1: 기본 인프라 구축 ✅ (완료)
**목표**: 프로젝트 기본 구조 및 설정 관리 시스템 구축

**작업 내용**:
- [x] 프로젝트 디렉토리 구조 생성
  - `data/markdown/` - 마크다운 파일 저장
  - `data/pdf/` - PDF 파일 저장
  - `src/` - 소스 코드
  - `vectorstore/` - 벡터 DB 저장
  - `tests/` - 테스트 코드
- [x] `config.py` 작성
  - 환경 변수 로드 (.env)
  - OpenAI API 키 및 모델 설정
  - 문서 처리 설정 (CHUNK_SIZE, CHUNK_OVERLAP)
  - 벡터 스토어 경로 설정
  - 프롬프트 템플릿 정의
- [x] `src/utils.py` 작성
  - 디렉토리 관리 함수
  - 파일 검색 유틸리티
  - 색상 출력 함수
  - 문서 포맷팅 함수
- [x] `src/__init__.py` 작성
- [x] `test_setup.py` 작성 및 검증

**산출물**:
- `config.py` - 설정 관리 모듈
- `src/utils.py` - 유틸리티 함수 모듈
- `src/__init__.py` - 패키지 초기화
- `test_setup.py` - Phase 1 검증 스크립트
- `.env.example` - 환경 변수 예시
- `.gitignore` - Git 제외 파일
- `requirements.txt` - 의존성 패키지 목록 (최신 버전 반영)

**테스트 결과**:
- ✅ Config 모듈 로드 성공
- ✅ Utils 모듈 테스트 성공
- ✅ API 키 설정 완료
- ✅ OPENAI_BASE_URL 설정 완료 (로컬 LLM 지원)

**추가 업데이트** (2025-11-15):
- [x] `OPENAI_BASE_URL` 환경변수 추가
  - 로컬 LLM (Ollama) 지원
  - OpenAI API 기본값과 호환
  - config.py에 설정 추가 및 display 메서드 업데이트
- [x] .env 파일 설정 완료
  - OpenAI Base URL: http://192.168.0.109:11434/v1
  - OpenAI Model: gpt-oss:20b (Ollama 로컬 모델)
  - API Key: 설정 완료
- [x] 전체 설정 테스트 통과 확인

---

### Phase 2: 문서 로더 구현 ✅ (완료)
**목표**: 마크다운 및 PDF 파일을 로드하고 청킹하는 시스템 구축

**작업 내용**:
- [x] `src/document_loader.py` 구현
  - `DocumentLoader` 클래스 생성
  - 마크다운 파일 로더 (`UnstructuredMarkdownLoader` 사용)
  - PDF 파일 로더 (`PyPDFLoader` 사용)
  - 파일 타입 자동 감지 (`load_file` 메서드)
  - 다중 파일 일괄 로드 기능 (`load_directory` 메서드)
- [x] 문서 청킹 로직 구현
  - `RecursiveCharacterTextSplitter` 사용
  - CHUNK_SIZE 및 CHUNK_OVERLAP 적용
  - 메타데이터 보존 (source, file_type, page 정보)
- [x] 테스트 문서 준비
  - sample1.md: RAG 개요
  - sample2.md: LangChain 프레임워크 가이드
  - sample3.md: OpenAI API 사용 가이드
- [x] 로더 검증 및 테스트

**산출물**:
- `src/document_loader.py` - 문서 로딩 모듈 (328줄)
- `test_loader.py` - 문서 로더 테스트 스크립트
- 테스트용 샘플 문서 3개 (data/markdown/)

**테스트 결과**:
- ✅ 마크다운 로더: 3개 파일 성공적으로 로드
- ✅ 텍스트 분할: 3개 문서 → 12개 청크 (chunk_size=500)
- ✅ 통합 테스트: 6개 청크 생성 (chunk_size=1000)
- ✅ 메타데이터 검증: 파일 타입 및 소스 정보 정상
- ⚠️ PDF 로더: PDF 파일 없음 (예상된 동작)

**주요 기능**:
- `load_markdown()`: 마크다운 파일 로드
- `load_pdf()`: PDF 파일 로드
- `load_file()`: 파일 타입 자동 감지 및 로드
- `load_directory()`: 디렉토리 내 모든 문서 로드
- `split_documents()`: 문서 청킹
- `load_and_split()`: 로드 및 청킹 통합 메서드
- `get_statistics()` & `display_statistics()`: 문서 통계 정보

**통계**:
- 총 문서: 3개 (마크다운)
- 총 청크: 6개 (chunk_size=1000, overlap=200)
- 총 문자 수: 5,254자
- 평균 청크 크기: 876자

---

### Phase 3: 벡터 스토어 구축 ✅ (완료)
**목표**: 문서를 벡터화하여 검색 가능한 데이터베이스 구축

**작업 내용**:
- [x] `src/vectorstore.py` 구현
  - `VectorStoreManager` 클래스 생성
  - OpenAI Embeddings 통합 (`text-embedding-3-small`)
  - ChromaDB 벡터 스토어 설정
  - 문서 임베딩 생성 및 저장 (`create_vectorstore`)
  - 벡터 스토어 로드 기능 (`load_vectorstore`)
  - 증분 업데이트 지원 (`add_documents`)
  - 유사도 검색 기능 (`similarity_search`, `similarity_search_with_score`)
  - Retriever 객체 반환 (`get_retriever`)
  - 통계 정보 조회 (`get_statistics`, `display_statistics`)
  - 컬렉션 삭제 기능 (`delete_collection`)
- [x] `tests/test_vectorstore.py` 작성
  - 24개 pytest 테스트 케이스 작성
  - 단위 테스트 (초기화, 통계 등)
  - 통합 테스트 (벡터 스토어 생성, 검색, 문서 추가 등)
- [x] `langchain-chroma` 패키지 추가 (1.0.0)

**산출물**:
- `src/vectorstore.py` - 벡터 스토어 관리 모듈 (392줄)
- `tests/test_vectorstore.py` - 벡터 스토어 테스트 (24개 테스트)
- `requirements.txt` 업데이트 (langchain-chroma 추가)

**테스트 결과**:
- ✅ **전체 24개 테스트 통과** (100%)
- ⏱️ 실행 시간: 9.90초
- Ollama 임베딩 모델 사용: nomic-embed-text
- 테스트 항목:
  - 초기화 테스트 (3개)
  - 벡터 스토어 생성 및 영속성 (3개)
  - 벡터 스토어 로딩 (2개)
  - 문서 추가 (3개)
  - 유사도 검색 (4개)
  - Retriever 생성 (3개)
  - 컬렉션 삭제 (2개)
  - 통계 조회 (3개)
  - 실제 문서 통합 (1개)

**주요 기능**:
- `create_vectorstore()`: 새 벡터 스토어 생성 및 문서 임베딩
- `load_vectorstore()`: 기존 벡터 스토어 로드
- `add_documents()`: 벡터 스토어에 문서 추가 (증분 업데이트)
- `similarity_search()`: 유사도 기반 문서 검색
- `similarity_search_with_score()`: 스코어 포함 검색
- `get_retriever()`: LangChain Retriever 객체 반환
- `delete_collection()`: 컬렉션 삭제
- `get_statistics()` & `display_statistics()`: 통계 정보

**참고 사항**:
- ✅ 코드 구현 완료, 모든 기능 정상 작동 확인
- ✅ Ollama Embeddings 지원 추가
  - OpenAI Embeddings와 Ollama Embeddings 자동 선택
  - 임베딩 모델명으로 자동 감지 (nomic-embed-text, mxbai-embed-large, all-minilm)
- ✅ 실제 Ollama 서버와 통합 테스트 완료
- OpenAI API 사용 시 .env 파일에서 EMBEDDING_MODEL을 OpenAI 모델로 변경

---

### Phase 4: MMR 검색 구현 ✅ (완료)
**목표**: MMR(Maximal Marginal Relevance) 검색 기능 추가

**작업 내용**:
- [x] `src/vectorstore.py`에 MMR 검색 기능 추가
  - `max_marginal_relevance_search()` 메서드 구현
  - 관련성과 다양성 균형 조절 (lambda_mult 파라미터)
  - fetch_k 파라미터로 초기 검색 범위 설정
- [x] `get_retriever()` 메서드 업데이트
  - search_type 파라미터 추가 ("similarity" 또는 "mmr")
  - search_kwargs로 검색 파라미터 전달
- [x] `tests/test_vectorstore.py`에 MMR 테스트 추가
  - 4개 MMR 검색 테스트 작성 (기본 동작, lambda_mult, fetch_k, 예외 처리)
  - 2개 Retriever 타입 테스트 추가 (MMR, similarity)

**산출물**:
- `src/vectorstore.py` - MMR 검색 기능 추가 (430줄)
- `tests/test_vectorstore.py` - MMR 테스트 추가 (30개 테스트)

**테스트 결과**:
- ✅ **전체 30개 테스트 통과** (100%)
- ⏱️ 실행 시간: 9.52초
- 테스트 항목:
  - MMR 검색 기본 동작 테스트
  - lambda_mult 파라미터 테스트 (관련성/다양성 조절)
  - fetch_k 파라미터 테스트
  - MMR 타입 Retriever 생성 테스트

**주요 기능**:
- `max_marginal_relevance_search()`: 관련성과 다양성을 고려한 검색
  - `lambda_mult`: 0~1 사이 값 (1=관련성 중시, 0=다양성 중시)
  - `fetch_k`: 초기 검색 문서 수 (기본값: k * 2)
- `get_retriever()`: search_type="mmr"로 MMR 검색 지원

**참고 사항**:
- ✅ 기존 유사도 검색 기능과 호환
- ✅ 전체 프로젝트 테스트 64개 통과 (100%)
- MMR은 중복성을 줄이고 다양한 관점의 문서를 검색하는데 유용

---

### Phase 5: RAG 에이전트 구현 ✅ (완료)
**목표**: 검색된 문서를 기반으로 질문에 답변하는 에이전트 구현

**작업 내용**:
- [x] `src/agent.py` 구현
  - `RAGAgent` 클래스 생성
  - LangChain LLM 체인 구성 (LCEL 방식)
  - 프롬프트 엔지니어링 (시스템 프롬프트 + QA 템플릿)
  - 컨텍스트 + 질문 → 답변 생성
  - 대화 히스토리 관리 (메시지 리스트 방식)
  - 스트리밍 응답 지원 (`ask_stream()`)
  - Retriever 동적 업데이트 기능
- [x] `tests/test_agent.py` 작성
  - 22개 pytest 테스트 케이스 작성
  - 단위 테스트 (초기화, 메모리 관리, Retriever 업데이트)
  - 통합 테스트 (문서 검색, 질문 답변, 스트리밍)

**산출물**:
- `src/agent.py` - RAG 에이전트 모듈 (330줄)
- `tests/test_agent.py` - 에이전트 테스트 (22개 테스트)

**테스트 결과**:
- ✅ **전체 13개 non-slow 테스트 통과** (100%)
- ⏱️ 실행 시간: 5.41초
- 테스트 항목:
  - 초기화 테스트 (4개)
  - 문서 검색 테스트 (2개)
  - 대화 히스토리 관리 테스트 (5개)
  - Retriever 업데이트 테스트 (3개)

**주요 기능**:
- `ask()`: 질문에 대한 답변 생성 (컨텍스트, 출처 표시 옵션)
- `ask_stream()`: 스트리밍 방식 답변 생성
- `get_relevant_documents()`: 관련 문서 검색
- `clear_history()`: 대화 히스토리 초기화
- `get_history()` & `display_history()`: 히스토리 조회 및 출력
- `update_retriever()`: 검색 타입 및 파라미터 동적 변경

**참고 사항**:
- ✅ LCEL(LangChain Expression Language) 기반 체인 구성
- ✅ ChatPromptTemplate with MessagesPlaceholder 사용
- ✅ 메모리 on/off 지원
- ✅ similarity 및 MMR 검색 타입 지원
- ✅ 전체 프로젝트 테스트 76개 통과 (100%, non-slow)

---

### Phase 6: 메인 애플리케이션 구현 ✅ (완료)
**목표**: CLI 인터페이스를 갖춘 완전한 애플리케이션 구현

**작업 내용**:
- [x] `main.py` 구현
  - `RAGBotApp` 클래스 구현 (493줄)
  - 초기화 로직 (벡터 스토어 자동 로드/생성)
  - CLI 인터페이스 (대화형 질의응답)
  - 명령어 처리 시스템 (9개 명령어 지원)
  - 에러 핸들링 및 예외 처리
  - 통계 추적 (세션 정보, 질문/검색 횟수)
  - **마크다운 및 PDF 문서 통합 로딩** (수정됨)
- [x] Multi-Query Retrieval 구현 ✨ (신규)
  - **문제 발견**: PDF 파일(13MB, 577청크)이 마크다운(8KB, 6청크)을 압도
  - **근본 원인**: nomic-embed-text 모델의 한글 임베딩 품질 문제
    - 한글 쿼리 "RAG가 뭐야?" → PDF만 검색
    - 영어 쿼리 "What is Retrieval-Augmented Generation" → 마크다운 검색 성공
  - **해결 방안**: 커스텀 Multi-Query Retrieval 구현
    - LangChain 1.0.7에는 MultiQueryRetriever가 제거되어 직접 구현
    - LLM 기반 자동 쿼리 변환 (한글→영어, 학술적 변형, 키워드 확장)
    - 여러 쿼리로 검색 후 결과 통합 (중복 제거)
  - `_generate_alternative_queries()` 메서드 추가 (쿼리 변환)
  - `_multi_query_retrieve()` 메서드 추가 (통합 검색)
  - TOP_K_RESULTS 기본값 3→10 증가 (.env 설정)
  - **검증 완료**: "RAG란 무엇인가요?" 질문이 마크다운 파일(sample2.md) 검색 성공!
- [x] 사용자 경험 개선
  - 색상 출력 (colorama 활용)
  - 이모지 지원 (UTF-8 인코딩)
  - 진행 상황 표시
  - 스트리밍 응답 지원
  - 문서 로딩 상태 표시 (마크다운/PDF 별도 표시)
- [x] Windows 인코딩 문제 해결
  - UTF-8 콘솔 인코딩 설정
  - 한글 및 이모지 출력 지원
- [x] 전체 시스템 통합 테스트
  - `test_main_manual.py` 작성 및 실행
  - 5개 테스트 모두 통과

**산출물**:
- `main.py` - 메인 실행 파일 (493줄)
- `src/agent.py` - Multi-Query Retrieval 추가 (약 350줄)
- `test_main_manual.py` - 수동 테스트 스크립트
- `test_k_value.py` - k 값 테스트 및 쿼리 언어별 검증
- `src/utils.py` - print_colored 함수 end 파라미터 추가
- `.env` - TOP_K_RESULTS=10 설정

**테스트 결과**:
- ✅ RAGBotApp 초기화 성공
- ✅ Help 명령어 동작 확인
- ✅ Stats 명령어 동작 확인
- ✅ 질의응답 기능 정상 작동
- ✅ 대화 메모리 정상 작동
- ✅ 마크다운 및 PDF 문서 자동 로드 성공 (통합)
- ✅ Multi-Query Retrieval 작동 확인
  - 한글 쿼리 "RAG란 무엇인가요?" → 마크다운 문서(sample2.md) 검색 성공
  - PDF와 마크다운 혼합 검색 결과 제공
  - 정확한 RAG 설명 답변 생성

**주요 기능**:
- `/help` - 도움말 표시
- `/quit` - 프로그램 종료
- `/clear` - 대화 히스토리 초기화
- `/history` - 대화 히스토리 표시
- `/stats` - 통계 정보 표시
- `/reload` - 문서 재로드 및 벡터 스토어 재구성
- `/search <query>` - 문서 검색
- `/memory <on|off>` - 메모리 토글
- `/search-type <similarity|mmr>` - 검색 타입 변경

**개선 사항**:
- 자동 벡터 스토어 로드/생성
- 스트리밍/비스트리밍 응답 지원
- 세션 통계 추적
- 에러 메시지 한글화
- Windows 콘솔 UTF-8 지원
- **마크다운 + PDF 통합 문서 로딩** (개선됨)
  - 두 가지 문서 타입을 자동으로 로드하고 병합
  - 각 문서 타입별 로딩 상태 표시
  - 전체 문서 수 표시로 사용자 피드백 개선
- **Multi-Query Retrieval로 검색 품질 향상** (신규)
  - 한글 임베딩 품질 문제 해결
  - 다양한 쿼리 변형으로 검색 커버리지 확대
  - LangChain 1.0.7 환경에 맞춘 커스텀 구현

---

### Phase 7: 고도화 및 최적화 ✅ (완료)
**목표**: 테스트 확장, 문서화 및 코드 커버리지 측정

**완료된 작업**:
- [x] Multi-Query Retrieval 테스트 코드 작성 ✅
  - `tests/test_multi_query.py` 구현 (236줄)
  - TestMultiQueryRetrieval 클래스 (7개 테스트)
    - 한글→영어 쿼리 변환 테스트
    - 에러 핸들링 테스트
    - 문서 검색 및 중복 제거 테스트
    - 다국어 쿼리 혼합 테스트
    - Multi-query 사용 검증 테스트
    - Query transformer LLM temperature 테스트
  - TestMultiQueryIntegration 클래스 (2개 테스트)
    - 한글 질문 통합 테스트 (slow)
    - 검색 품질 개선 검증 테스트
  - TestMultiQueryConfiguration 클래스 (2개 테스트)
    - Agent 초기화 테스트
    - 대체 쿼리 최대 개수 제한 테스트
  - Pydantic 모델 mocking 이슈 해결
  - ✅ **10개 non-slow 테스트 통과** (100%)

- [x] main.py 테스트 코드 작성 ✅ (신규)
  - `tests/test_main.py` 구현 (569줄)
  - TestRAGBotAppInit 클래스 (4개 테스트)
    - 기본/커스텀 파라미터 초기화 테스트
    - Config.validate() 호출 확인
    - 잘못된 설정 에러 처리
  - TestQuestionAnswering 클래스 (4개 테스트)
    - 스트리밍/비스트리밍 질의응답
    - 에이전트 없이 질문 시 에러 처리
    - 예외 발생 처리
  - TestSearchFunctionality 클래스 (4개 테스트)
    - 검색 결과 있음/없음 케이스
    - 에이전트 없이 검색 시 에러 처리
    - 검색 예외 처리
  - TestCLICommands 클래스 (12개 테스트)
    - 9개 CLI 명령어 처리 테스트 (/help, /quit, /clear, /history, /stats, /reload, /search, /memory, /search-type)
    - 인자 있음/없음 케이스
    - 잘못된 인자 처리
  - TestHistoryAndMemory 클래스 (4개 테스트)
    - 히스토리 초기화/표시
    - 에이전트 없이 처리 시 에러 처리
  - TestStatistics 클래스 (3개 테스트)
    - 통계 표시
    - 질문/검색 통계 추적
  - TestDocumentReload 클래스 (2개 테스트)
    - 문서 재로드
    - 재로드 중 에러 처리
  - TestSearchTypeUpdate 클래스 (4개 테스트)
    - 검색 타입 변경 (similarity, mmr)
    - 잘못된 검색 타입 처리
  - TestIntegrationScenarios 클래스 (3개 테스트)
    - 전체 대화 플로우
    - 메모리 토글 플로우
    - 검색 타입 전환 플로우
  - TestCommandParsing 클래스 (2개 테스트)
    - 따옴표로 묶인 인자 파싱
    - 여러 인자 파싱
  - ✅ **42개 테스트 통과** (100%)
  - test_main_manual.py 삭제 (pytest 기반으로 대체)
  - tests/test_agent.py 수정 (retriever → base_retriever)
  - **전체 프로젝트 테스트: 129개 통과** (13 Config + 21 DocumentLoader + 30 VectorStore + 13 Agent + 10 Multi-query + 42 Main)

- [x] README.md 문서화 완료 ✅
  - 전체 문서 재작성 (318줄)
  - 프로젝트 개요 및 주요 기능 설명
  - Multi-Query Retrieval 상세 설명 추가
    - 문제 배경 (한글 임베딩 품질 문제)
    - 해결 방안 (LLM 기반 쿼리 변환)
    - 효과 검증 결과
  - 시스템 아키텍처 다이어그램
  - CLI 명령어 가이드 (9개 명령어)
  - 설치 방법 (uv 패키지 매니저 사용)
  - 사용 방법 및 예시
  - 기술 스택 상세 설명
  - 테스트 현황 업데이트 (129개 테스트)
  - 문제 해결 FAQ 섹션
  - 참고 자료 링크

- [x] API 문서 작성 ✅ (신규)
  - `docs/API.md` 작성 (약 850줄)
  - Config 모듈 API 레퍼런스
  - DocumentLoader 모듈 API 레퍼런스
  - VectorStoreManager 모듈 API 레퍼런스
  - RAGAgent 모듈 API 레퍼런스
  - RAGBotApp 모듈 API 레퍼런스
  - Utils 모듈 API 레퍼런스
  - 모든 클래스, 메서드, 파라미터 상세 설명
  - 사용 예시 및 에러 처리 가이드
  - `docs/ARCHITECTURE.md` 작성 (약 550줄)
  - 전체 시스템 아키텍처 다이어그램
  - 컴포넌트 설명 및 데이터 플로우
  - Multi-Query Retrieval 아키텍처
  - 초기화/질의응답/검색 플로우
  - 기술 스택 및 성능 최적화 방안
  - 확장성 및 보안 고려사항
  - README.md에 문서 링크 추가

- [x] 코드 커버리지 측정 ✅ (신규)
  - pytest-cov 패키지 설치 및 통합
  - pytest.ini 커버리지 설정 추가
  - `.coveragerc` 설정 파일 생성
  - 전체 커버리지 측정 완료: **75.88%**
  - 모듈별 커버리지 분석:
    - config.py: 97.96% (매우 좋음)
    - src/document_loader.py: 90.27% (매우 좋음)
    - src/vectorstore.py: 76.30% (좋음)
    - main.py: 72.22% (보통)
    - src/agent.py: 68.15% (보통)
    - src/utils.py: 62.07% (개선 필요)
  - `docs/COVERAGE.md` 작성 (약 400줄)
  - 모듈별 누락 라인 상세 분석
  - 커버리지 개선 우선순위 및 권장사항
  - 테스트 실행 방법 및 커버리지 목표
  - HTML 리포트 생성 (htmlcov/)
  - .gitignore에 커버리지 파일 제외 설정

**작업 예정** (선택적):
- [ ] 커버리지 개선 (75.88% → 80% 목표)
  - src/utils.py 테스트 보강
  - src/agent.py 스트리밍 테스트
  - 예외 처리 경로 테스트
- [ ] 성능 최적화
  - 캐싱 메커니즘 구현
  - 배치 처리 개선
  - 비동기 처리 검토
- [ ] 추가 기능
  - 문서 업데이트/삭제 기능
  - 다양한 파일 형식 지원 확장
  - 웹 인터페이스 (Streamlit/Gradio)
- [ ] 로깅 및 모니터링
  - 상세 로그 기록
  - 사용 통계 추적

**완료된 산출물**:
- `tests/test_multi_query.py` - Multi-Query Retrieval 테스트 (11개 테스트)
- `tests/test_main.py` - RAGBotApp 테스트 (42개 테스트)
- `README.md` - 완전한 사용자 가이드 및 프로젝트 문서
- `docs/API.md` - 전체 API 레퍼런스 문서 (850줄)
- `docs/ARCHITECTURE.md` - 시스템 아키텍처 문서 (550줄)
- `docs/COVERAGE.md` - 코드 커버리지 리포트 (400줄)
- `docs/README.md` - 문서 인덱스 및 네비게이션 (120줄)
- 전체 테스트 통과율: **128개 non-slow 테스트 100% 통과**
- 코드 커버리지: **75.88%**

---

## 기술 스택

### 핵심 라이브러리 (설치 완료)
- **LangChain**: 1.0.7
- **LangChain-OpenAI**: 1.0.3
- **LangChain-Community**: 0.4.1
- **OpenAI**: 2.8.0
- **ChromaDB**: 1.3.4
- **FAISS**: 1.12.0
- **PyPDF**: 6.2.0
- **PDFPlumber**: 0.11.8
- **Markdown**: 3.10
- **Tiktoken**: 0.12.0
- **Python-dotenv**: 1.2.1
- **Colorama**: 0.4.6
- **TQDM**: 4.67.1

### 개발 환경
- Python: 3.9+
- 패키지 관리자: uv
- 운영체제: Windows

---

## 현재 상태

**진행률**: Phase 7 핵심 작업 완료 (100%)

**완료된 Phase**:
- ✅ Phase 1: 기본 인프라 구축
- ✅ Phase 2: 문서 로더 구현
- ✅ Phase 3: 벡터 스토어 구축
- ✅ Phase 4: MMR 검색 구현
- ✅ Phase 5: RAG 에이전트 구현
- ✅ Phase 6: 메인 애플리케이션 구현
- ✅ Phase 7: 고도화 및 최적화 (핵심 작업 완료)
  - ✅ Multi-Query Retrieval 테스트 완료
  - ✅ main.py 테스트 코드 작성 완료
  - ✅ README.md 문서화 완료
  - ✅ API 문서 작성 완료 (API.md, ARCHITECTURE.md, README.md)
  - ✅ 코드 커버리지 측정 완료 (75.88%, COVERAGE.md)

**향후 개선 작업** (선택적):
1. 커버리지 개선 (75.88% → 80% 목표)
2. 성능 최적화
3. 추가 기능 구현

**참고 사항**:
- 문서 로딩 및 청킹 시스템 구축 완료
- 마크다운 파일 로더 정상 작동 확인
- 텍스트 분할 및 메타데이터 보존 검증 완료
- **pytest 기반 테스트 구조로 전환 완료**
  - ✅ **129개 non-slow 테스트 통과** (13 Config + 21 DocumentLoader + 30 VectorStore + 13 Agent + 10 Multi-query + 42 Main)
  - 단위/통합 테스트 마커로 분류
  - fixture 활용한 재사용 가능한 테스트 구조
  - Pydantic 모델 mocking 이슈 해결
  - Mock을 활용한 RAGBotApp 테스트
- Windows 인코딩 문제 해결 완료
- 로컬 LLM (Ollama) 연동 완료
  - Ollama Embeddings 지원 (nomic-embed-text)
  - OpenAI API와 호환되는 구조
  - 자동 임베딩 모델 감지
- MMR 검색 기능 추가 (관련성과 다양성 균형)
- RAG 에이전트 구현 완료 (질문 답변, 스트리밍, 메모리 관리)
- **Multi-Query Retrieval 구현 완료** (한글 임베딩 품질 문제 해결)
- **문서화 완료** (README.md 전체 재작성)
- 가상환경 (.venv) 사용 확인됨

---

## 파일 구조 (현재)

```
ragbot/
├── .venv/                    # 가상환경
├── .claude/                  # Claude Code 설정
├── data/                     # 데이터 디렉토리
│   ├── markdown/            # ✅ 마크다운 파일 (sample1-3.md)
│   └── pdf/                 # PDF 파일 (비어있음)
├── src/                      # 소스 코드
│   ├── __init__.py          # ✅ 패키지 초기화
│   ├── utils.py             # ✅ 유틸리티 함수
│   ├── document_loader.py   # ✅ 문서 로더 (Phase 2)
│   ├── vectorstore.py       # ✅ 벡터 스토어 (Phase 3 & 4)
│   └── agent.py             # ✅ RAG 에이전트 (Phase 5)
├── vectorstore/              # 벡터 DB (비어있음)
│   └── .gitkeep
├── docs/                     # ✅ API 문서
│   ├── API.md               # ✅ 전체 API 레퍼런스 (850줄)
│   └── ARCHITECTURE.md      # ✅ 시스템 아키텍처 (550줄)
├── tests/                    # ✅ pytest 기반 테스트
│   ├── __init__.py
│   ├── conftest.py          # ✅ pytest fixture 정의
│   ├── test_config.py       # ✅ Config 모듈 테스트 (13개)
│   ├── test_document_loader.py  # ✅ DocumentLoader 테스트 (21개)
│   ├── test_vectorstore.py  # ✅ VectorStore 테스트 (30개, MMR 포함)
│   ├── test_agent.py        # ✅ RAGAgent 테스트 (13개 non-slow)
│   ├── test_multi_query.py  # ✅ Multi-Query Retrieval 테스트 (10개 non-slow)
│   ├── test_main.py         # ✅ RAGBotApp 테스트 (42개)
│   ├── legacy_test_setup.py     # 기존 Phase 1 테스트 (참고용)
│   ├── legacy_test_loader.py    # 기존 Phase 2 테스트 (참고용)
│   └── README.md            # ✅ 테스트 가이드
├── .env.example             # ✅ 환경 변수 예시
├── .gitignore               # ✅ Git 제외 파일
├── config.py                # ✅ 설정 파일
├── main.py                  # 메인 실행 파일 (비어있음)
├── progress.md              # ✅ 이 파일
├── pytest.ini               # ✅ pytest 설정 파일
├── README.md                # ✅ 프로젝트 문서
└── requirements.txt         # ✅ 의존성 패키지 (최신 버전)

✅ = 완료
```

---

## 변경 이력

### 2025-11-15

#### Phase 1 완료: 기본 인프라 구축
- 프로젝트 디렉토리 구조 생성
- config.py 구현 (설정 관리)
- src/utils.py 구현 (유틸리티 함수)
- test_setup.py 작성 및 검증
- requirements.txt 최신 LangChain 버전 반영
  - LangChain 1.0.7
  - LangChain-OpenAI 1.0.3
  - LangChain-Community 0.4.1
  - OpenAI 2.8.0
  - ChromaDB 1.3.4
- Windows 인코딩 문제 해결 (UTF-8 설정)

#### 로컬 LLM 지원 추가
- OPENAI_BASE_URL 환경변수 추가
- config.py에 base_url 설정 통합
- Ollama 로컬 LLM 연동 테스트 완료
  - Base URL: http://192.168.0.109:11434/v1
  - Model: gpt-oss:20b
- OpenAI API와 완전 호환 구조 확인

#### 테스트 결과
- ✅ 모든 설정 테스트 통과
- ✅ Config 모듈 정상 작동
- ✅ Utils 모듈 정상 작동
- ✅ API 키 및 Base URL 설정 확인

#### Phase 2 완료: 문서 로더 구현
- src/document_loader.py 구현 (328줄)
  - DocumentLoader 클래스
  - 마크다운/PDF 파일 로더
  - 자동 파일 타입 감지
  - 디렉토리 일괄 로드
  - RecursiveCharacterTextSplitter 청킹
  - 메타데이터 보존 및 통계 기능
- test_loader.py 작성 및 검증
- 테스트용 샘플 문서 3개 생성
  - sample1.md: RAG 개요
  - sample2.md: LangChain 가이드
  - sample3.md: OpenAI API 가이드
- 문서 로더 테스트 결과
  - ✅ 마크다운 로더: 3개 파일 로드 성공
  - ✅ 텍스트 분할: 12개 청크 생성 (chunk_size=500)
  - ✅ 통합 테스트: 6개 청크 생성 (chunk_size=1000)
  - ✅ 메타데이터 검증: 파일 타입 및 소스 정보 확인
  - ⚠️ PDF 로더: 파일 없음 (예상된 동작)

#### pytest 기반 테스트 구조 전환
- pytest 프레임워크 도입
- pytest.ini 설정 파일 작성
  - 테스트 경로 및 파일 패턴 정의
  - 출력 옵션 및 마커 설정
- tests/conftest.py 작성
  - 공통 fixture 정의 (config, data_dir, markdown_dir 등)
  - 프로젝트 경로 설정
- tests/test_config.py 작성
  - Config 클래스 테스트 (13개 테스트)
  - API 키, 모델 설정, 디렉토리 경로 검증
  - 프롬프트 템플릿 확인
- tests/test_document_loader.py 작성
  - DocumentLoader 테스트 (21개 테스트)
  - 단위 테스트: 파일 로드, 메타데이터, 타입 감지
  - 통합 테스트: 디렉토리 로드, 청킹, 통계
  - 마커 활용: @pytest.mark.unit, @pytest.mark.integration
- 기존 테스트 파일 정리
  - test_setup.py → tests/legacy_test_setup.py
  - test_loader.py → tests/legacy_test_loader.py
- tests/README.md 작성 (테스트 사용 가이드)
- Windows 인코딩 문제 해결
  - stdout wrapper 제거로 pytest와 호환성 개선
- pytest 테스트 결과
  - ✅ 31개 테스트 통과
  - ⚠️ 3개 테스트 스킵 (PDF 파일 없음)
  - ⏱️ 실행 시간: 4.45초

#### Phase 3 완료: 벡터 스토어 구축
- src/vectorstore.py 구현 (400줄)
  - VectorStoreManager 클래스 완성
  - **Ollama Embeddings 지원 추가** (nomic-embed-text, mxbai-embed-large, all-minilm)
  - OpenAI Embeddings와 Ollama Embeddings 자동 선택
  - ChromaDB 벡터 스토어 설정
  - 문서 임베딩 생성 및 저장
  - 벡터 스토어 로드/저장 기능
  - 증분 업데이트 지원 (add_documents)
  - 유사도 검색 (similarity_search, similarity_search_with_score)
  - Retriever 객체 반환 (get_retriever)
  - 컬렉션 관리 (delete_collection)
  - 통계 정보 조회 (get_statistics, display_statistics)
- tests/test_vectorstore.py 작성 및 수정 (24개 테스트)
  - 초기화 테스트 (3개)
  - 벡터 스토어 생성 테스트 (3개)
  - 벡터 스토어 로딩 테스트 (2개)
  - 문서 추가 테스트 (3개)
  - 유사도 검색 테스트 (4개)
  - Retriever 테스트 (3개)
  - 컬렉션 삭제 테스트 (2개)
  - 통계 테스트 (3개)
  - 실제 문서 통합 테스트 (1개)
  - LangChain API 변경 반영 (get_relevant_documents → invoke)
- langchain-chroma 패키지 추가 (1.0.0)
- requirements.txt 업데이트
- 벡터 스토어 테스트 결과
  - ✅ **전체 24개 테스트 통과** (100%)
  - ⏱️ 실행 시간: 9.90초
  - Ollama 서버 연동 성공 (nomic-embed-text 모델)
  - 실제 문서 임베딩 및 검색 테스트 완료

#### Phase 4 완료: MMR 검색 구현
- src/vectorstore.py 업데이트 (430줄)
  - `max_marginal_relevance_search()` 메서드 추가
  - 관련성과 다양성 균형 조절 (lambda_mult 파라미터)
  - fetch_k 파라미터로 초기 검색 범위 설정
  - `get_retriever()` 메서드 업데이트 (search_type 파라미터 추가)
- tests/test_vectorstore.py 업데이트 (30개 테스트)
  - TestMMRSearch 클래스 추가 (4개 테스트)
    - MMR 검색 기본 동작 테스트
    - lambda_mult 파라미터 테스트 (관련성/다양성 조절)
    - fetch_k 파라미터 테스트
    - 예외 처리 테스트
  - TestRetriever 클래스 업데이트 (2개 테스트 추가)
    - MMR 타입 Retriever 생성 테스트
    - Similarity 타입 Retriever 생성 테스트
- MMR 검색 테스트 결과
  - ✅ **전체 30개 테스트 통과** (100%)
  - ⏱️ 실행 시간: 9.52초
  - 전체 프로젝트 테스트: 64개 통과 (100%)

#### Phase 5 완료: RAG 에이전트 구현
- src/agent.py 구현 (330줄)
  - RAGAgent 클래스 완성
  - LCEL(LangChain Expression Language) 기반 체인 구성
  - ChatPromptTemplate with MessagesPlaceholder 사용
  - 대화 히스토리 관리 (HumanMessage, AIMessage 리스트)
  - 질문 답변 기능 (ask, ask_stream)
  - 관련 문서 검색 (get_relevant_documents)
  - Retriever 동적 업데이트 (update_retriever)
  - 히스토리 관리 (clear_history, get_history, display_history)
- tests/test_agent.py 작성 (22개 테스트)
  - TestRAGAgentInit 클래스 (4개 테스트)
    - 기본/커스텀 설정 초기화
    - LLM 및 Retriever 초기화 확인
  - TestDocumentRetrieval 클래스 (2개 테스트)
    - 관련 문서 검색 테스트
  - TestQuestionAnswering 클래스 (3개 테스트, slow)
    - 기본 질문 답변 테스트
    - 출처 및 컨텍스트 표시 테스트
  - TestConversationMemory 클래스 (6개 테스트)
    - 메모리 업데이트 및 내용 확인
    - 메모리 비활성화 테스트
    - 히스토리 초기화 및 조회
  - TestStreaming 클래스 (2개 테스트, slow)
    - 스트리밍 답변 생성 테스트
    - 스트리밍 시 메모리 업데이트
  - TestRetrieverUpdate 클래스 (3개 테스트)
    - 검색 타입 및 파라미터 업데이트
  - TestRealDocumentIntegration 클래스 (1개 테스트, slow)
    - 실제 문서와의 통합 테스트
- RAG 에이전트 테스트 결과
  - ✅ **전체 13개 non-slow 테스트 통과** (100%)
  - ⏱️ 실행 시간: 5.41초
  - 전체 프로젝트 테스트: 76개 non-slow 통과 (100%)

---

## 참고 자료

- [LangChain 공식 문서](https://python.langchain.com/)
- [OpenAI API 문서](https://platform.openai.com/docs)
- [ChromaDB 문서](https://docs.trychroma.com/)
- README.md - 프로젝트 전체 개요
