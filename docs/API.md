# RAG Bot API 문서

이 문서는 RAG Bot의 모든 모듈, 클래스, 함수에 대한 상세한 API 레퍼런스를 제공합니다.

## 목차

1. [Config 모듈](#config-모듈)
2. [DocumentLoader 모듈](#documentloader-모듈)
3. [VectorStoreManager 모듈](#vectorstoremanager-모듈)
4. [RAGAgent 모듈](#ragagent-모듈)
5. [RAGBotApp 모듈](#ragbotapp-모듈)
6. [Utils 모듈](#utils-모듈)

---

## Config 모듈

**파일**: `config.py`

환경 변수와 애플리케이션 설정을 관리하는 모듈입니다.

### Config 클래스

애플리케이션의 모든 설정을 관리하는 중앙 설정 클래스입니다.

#### 주요 속성

**API 설정**
- `OPENAI_API_KEY` (str): OpenAI API 키
- `OPENAI_BASE_URL` (str | None): OpenAI API Base URL (로컬 LLM 사용 시)

**모델 설정**
- `OPENAI_MODEL` (str): 사용할 LLM 모델명 (기본값: "gpt-4")
- `EMBEDDING_MODEL` (str): 임베딩 모델명 (기본값: "text-embedding-3-small")
- `TEMPERATURE` (float): LLM 응답 창의성 (0.0-1.0, 기본값: 0.7)
- `MAX_TOKENS` (int): 최대 토큰 수 (기본값: 1000)

**문서 처리 설정**
- `CHUNK_SIZE` (int): 문서 청크 크기 (기본값: 1000)
- `CHUNK_OVERLAP` (int): 청크 간 겹치는 크기 (기본값: 200)
- `TOP_K_RESULTS` (int): 검색 시 반환할 최대 문서 수 (기본값: 10)

**디렉토리 설정**
- `DATA_DIR` (Path): 데이터 디렉토리 경로
- `MARKDOWN_DIR` (Path): 마크다운 파일 디렉토리
- `PDF_DIR` (Path): PDF 파일 디렉토리
- `VECTOR_STORE_DIR` (Path): 벡터 스토어 저장 경로

**벡터 스토어 설정**
- `VECTOR_STORE_TYPE` (str): 벡터 스토어 타입 (기본값: "chroma")
- `COLLECTION_NAME` (str): ChromaDB 컬렉션명 (기본값: "rag_documents")

**프롬프트 템플릿**
- `SYSTEM_PROMPT` (str): 시스템 프롬프트
- `QA_PROMPT_TEMPLATE` (str): 질의응답 프롬프트 템플릿

#### 메서드

##### validate()

```python
@staticmethod
def validate() -> None
```

설정 값의 유효성을 검증합니다.

**Raises**:
- `ValueError`: 필수 설정 값이 없거나 유효하지 않은 경우

**Example**:
```python
Config.validate()  # API 키 및 설정 검증
```

##### display()

```python
@staticmethod
def display() -> None
```

현재 설정을 콘솔에 출력합니다 (디버깅용).

**Example**:
```python
Config.display()  # 설정 정보 출력
```

---

## DocumentLoader 모듈

**파일**: `src/document_loader.py`

마크다운 및 PDF 파일을 로드하고 청킹하는 모듈입니다.

### DocumentLoader 클래스

문서를 로드하고 처리하는 클래스입니다.

#### 생성자

```python
def __init__(
    self,
    chunk_size: int = None,
    chunk_overlap: int = None
)
```

**Parameters**:
- `chunk_size` (int, optional): 청크 크기. 기본값은 Config.CHUNK_SIZE
- `chunk_overlap` (int, optional): 청크 겹침 크기. 기본값은 Config.CHUNK_OVERLAP

**Example**:
```python
loader = DocumentLoader(chunk_size=1000, chunk_overlap=200)
```

#### 메서드

##### load_markdown()

```python
def load_markdown(self, file_path: str | Path) -> List[Document]
```

마크다운 파일을 로드합니다.

**Parameters**:
- `file_path` (str | Path): 마크다운 파일 경로

**Returns**:
- `List[Document]`: 로드된 문서 리스트

**Raises**:
- `FileNotFoundError`: 파일을 찾을 수 없는 경우

**Example**:
```python
docs = loader.load_markdown("data/markdown/sample.md")
```

##### load_pdf()

```python
def load_pdf(self, file_path: str | Path) -> List[Document]
```

PDF 파일을 로드합니다.

**Parameters**:
- `file_path` (str | Path): PDF 파일 경로

**Returns**:
- `List[Document]`: 로드된 문서 리스트 (페이지별)

**Raises**:
- `FileNotFoundError`: 파일을 찾을 수 없는 경우

**Example**:
```python
docs = loader.load_pdf("data/pdf/document.pdf")
```

##### load_file()

```python
def load_file(self, file_path: str | Path) -> List[Document]
```

파일 타입을 자동 감지하여 로드합니다.

**Parameters**:
- `file_path` (str | Path): 파일 경로

**Returns**:
- `List[Document]`: 로드된 문서 리스트

**Raises**:
- `ValueError`: 지원하지 않는 파일 타입인 경우
- `FileNotFoundError`: 파일을 찾을 수 없는 경우

**Supported Formats**:
- `.md`, `.markdown`: 마크다운
- `.pdf`: PDF

**Example**:
```python
docs = loader.load_file("data/document.md")  # 자동 감지
```

##### load_directory()

```python
def load_directory(
    self,
    directory: str | Path,
    file_types: List[str] = None
) -> List[Document]
```

디렉토리 내의 모든 파일을 로드합니다.

**Parameters**:
- `directory` (str | Path): 디렉토리 경로
- `file_types` (List[str], optional): 로드할 파일 확장자 리스트. 기본값은 ['.md', '.markdown', '.pdf']

**Returns**:
- `List[Document]`: 로드된 모든 문서 리스트

**Example**:
```python
# 모든 지원 파일 로드
docs = loader.load_directory("data/markdown")

# 특정 타입만 로드
docs = loader.load_directory("data", file_types=['.md'])
```

##### split_documents()

```python
def split_documents(self, documents: List[Document]) -> List[Document]
```

문서를 청크로 분할합니다.

**Parameters**:
- `documents` (List[Document]): 분할할 문서 리스트

**Returns**:
- `List[Document]`: 분할된 청크 리스트

**Example**:
```python
docs = loader.load_markdown("file.md")
chunks = loader.split_documents(docs)
```

##### load_and_split()

```python
def load_and_split(
    self,
    path: str | Path,
    is_directory: bool = False
) -> List[Document]
```

파일/디렉토리 로드와 청킹을 한 번에 수행합니다.

**Parameters**:
- `path` (str | Path): 파일 또는 디렉토리 경로
- `is_directory` (bool): 디렉토리 여부. 기본값은 False

**Returns**:
- `List[Document]`: 로드 및 분할된 문서 리스트

**Example**:
```python
# 단일 파일
chunks = loader.load_and_split("data/file.md")

# 디렉토리
chunks = loader.load_and_split("data/markdown", is_directory=True)
```

##### get_statistics()

```python
def get_statistics(self, documents: List[Document]) -> dict
```

문서 통계 정보를 반환합니다.

**Parameters**:
- `documents` (List[Document]): 문서 리스트

**Returns**:
- `dict`: 통계 정보
  - `total_documents` (int): 총 문서 수
  - `total_characters` (int): 총 문자 수
  - `average_chunk_size` (float): 평균 청크 크기

**Example**:
```python
stats = loader.get_statistics(chunks)
print(f"총 청크: {stats['total_documents']}")
```

##### display_statistics()

```python
def display_statistics(self, documents: List[Document]) -> None
```

문서 통계를 콘솔에 출력합니다.

**Parameters**:
- `documents` (List[Document]): 문서 리스트

**Example**:
```python
loader.display_statistics(chunks)
```

---

## VectorStoreManager 모듈

**파일**: `src/vectorstore.py`

문서 벡터화 및 벡터 스토어 관리 모듈입니다.

### VectorStoreManager 클래스

ChromaDB 벡터 스토어를 관리하는 클래스입니다.

#### 생성자

```python
def __init__(
    self,
    collection_name: str = None,
    persist_directory: str = None,
    embedding_model: str = None
)
```

**Parameters**:
- `collection_name` (str, optional): 컬렉션명. 기본값은 Config.COLLECTION_NAME
- `persist_directory` (str, optional): 저장 경로. 기본값은 Config.VECTOR_STORE_DIR
- `embedding_model` (str, optional): 임베딩 모델명. 기본값은 Config.EMBEDDING_MODEL

**Example**:
```python
manager = VectorStoreManager(
    collection_name="my_docs",
    embedding_model="nomic-embed-text"
)
```

#### 메서드

##### create_vectorstore()

```python
def create_vectorstore(self, documents: List[Document]) -> Chroma
```

문서로부터 새로운 벡터 스토어를 생성합니다.

**Parameters**:
- `documents` (List[Document]): 임베딩할 문서 리스트

**Returns**:
- `Chroma`: 생성된 벡터 스토어

**Raises**:
- `ValueError`: 문서가 비어있는 경우

**Example**:
```python
vectorstore = manager.create_vectorstore(chunks)
```

##### load_vectorstore()

```python
def load_vectorstore() -> bool
```

기존 벡터 스토어를 로드합니다.

**Returns**:
- `bool`: 로드 성공 여부

**Example**:
```python
if manager.load_vectorstore():
    print("벡터 스토어 로드 성공")
else:
    print("벡터 스토어가 없습니다")
```

##### add_documents()

```python
def add_documents(self, documents: List[Document]) -> None
```

기존 벡터 스토어에 문서를 추가합니다 (증분 업데이트).

**Parameters**:
- `documents` (List[Document]): 추가할 문서 리스트

**Raises**:
- `ValueError`: 벡터 스토어가 초기화되지 않은 경우

**Example**:
```python
new_docs = loader.load_and_split("new_file.md")
manager.add_documents(new_docs)
```

##### similarity_search()

```python
def similarity_search(self, query: str, k: int = None) -> List[Document]
```

유사도 기반 문서 검색을 수행합니다.

**Parameters**:
- `query` (str): 검색 쿼리
- `k` (int, optional): 반환할 문서 수. 기본값은 Config.TOP_K_RESULTS

**Returns**:
- `List[Document]`: 검색된 문서 리스트

**Example**:
```python
docs = manager.similarity_search("RAG란 무엇인가?", k=5)
```

##### similarity_search_with_score()

```python
def similarity_search_with_score(
    self,
    query: str,
    k: int = None
) -> List[Tuple[Document, float]]
```

유사도 점수와 함께 문서를 검색합니다.

**Parameters**:
- `query` (str): 검색 쿼리
- `k` (int, optional): 반환할 문서 수

**Returns**:
- `List[Tuple[Document, float]]`: (문서, 점수) 튜플 리스트

**Example**:
```python
results = manager.similarity_search_with_score("RAG", k=3)
for doc, score in results:
    print(f"Score: {score:.3f}, Content: {doc.page_content[:100]}")
```

##### max_marginal_relevance_search()

```python
def max_marginal_relevance_search(
    self,
    query: str,
    k: int = None,
    fetch_k: int = None,
    lambda_mult: float = 0.5
) -> List[Document]
```

MMR(Maximal Marginal Relevance) 검색을 수행합니다. 관련성과 다양성을 동시에 고려합니다.

**Parameters**:
- `query` (str): 검색 쿼리
- `k` (int, optional): 반환할 문서 수
- `fetch_k` (int, optional): 초기 검색 문서 수. 기본값은 k * 2
- `lambda_mult` (float): 관련성/다양성 균형 (0.0=다양성 중시, 1.0=관련성 중시)

**Returns**:
- `List[Document]`: 검색된 문서 리스트

**Example**:
```python
# 다양성 중시
docs = manager.max_marginal_relevance_search(
    "machine learning",
    k=5,
    lambda_mult=0.3
)
```

##### get_retriever()

```python
def get_retriever(
    self,
    search_type: str = "similarity",
    search_kwargs: dict = None
) -> VectorStoreRetriever
```

Retriever 객체를 반환합니다.

**Parameters**:
- `search_type` (str): 검색 타입 ("similarity" 또는 "mmr")
- `search_kwargs` (dict, optional): 검색 파라미터

**Returns**:
- `VectorStoreRetriever`: Retriever 객체

**Example**:
```python
# Similarity 검색
retriever = manager.get_retriever(
    search_type="similarity",
    search_kwargs={"k": 5}
)

# MMR 검색
retriever = manager.get_retriever(
    search_type="mmr",
    search_kwargs={"k": 5, "lambda_mult": 0.5}
)
```

##### delete_collection()

```python
def delete_collection() -> None
```

벡터 스토어 컬렉션을 삭제합니다.

**Example**:
```python
manager.delete_collection()
```

##### get_statistics()

```python
def get_statistics() -> dict
```

벡터 스토어 통계 정보를 반환합니다.

**Returns**:
- `dict`: 통계 정보
  - `total_documents` (int): 총 문서 수
  - `collection_name` (str): 컬렉션명
  - `persist_directory` (str): 저장 경로

**Example**:
```python
stats = manager.get_statistics()
print(f"문서 수: {stats['total_documents']}")
```

---

## RAGAgent 모듈

**파일**: `src/agent.py`

RAG 기반 질의응답 에이전트 모듈입니다.

### RAGAgent 클래스

검색 증강 생성(RAG)을 수행하는 에이전트 클래스입니다.

#### 생성자

```python
def __init__(
    self,
    vectorstore_manager: VectorStoreManager,
    model_name: str = None,
    temperature: float = None,
    search_type: str = "similarity",
    search_kwargs: dict = None,
    use_memory: bool = True
)
```

**Parameters**:
- `vectorstore_manager` (VectorStoreManager): 벡터 스토어 매니저
- `model_name` (str, optional): LLM 모델명. 기본값은 Config.OPENAI_MODEL
- `temperature` (float, optional): LLM 온도. 기본값은 Config.TEMPERATURE
- `search_type` (str): 검색 타입 ("similarity" 또는 "mmr")
- `search_kwargs` (dict, optional): 검색 파라미터
- `use_memory` (bool): 대화 메모리 활성화 여부

**Example**:
```python
agent = RAGAgent(
    vectorstore_manager=manager,
    model_name="gpt-4",
    temperature=0.7,
    search_type="mmr",
    use_memory=True
)
```

#### 메서드

##### ask()

```python
def ask(
    self,
    question: str,
    show_sources: bool = False,
    show_context: bool = False
) -> str
```

질문에 대한 답변을 생성합니다.

**Parameters**:
- `question` (str): 질문
- `show_sources` (bool): 출처 표시 여부
- `show_context` (bool): 컨텍스트 표시 여부

**Returns**:
- `str`: 생성된 답변

**Example**:
```python
answer = agent.ask("RAG란 무엇인가요?")
print(answer)

# 출처와 함께
answer = agent.ask("RAG란 무엇인가요?", show_sources=True)
```

##### ask_stream()

```python
def ask_stream(self, question: str) -> Generator[str, None, None]
```

스트리밍 방식으로 답변을 생성합니다.

**Parameters**:
- `question` (str): 질문

**Yields**:
- `str`: 답변 청크

**Example**:
```python
for chunk in agent.ask_stream("RAG란 무엇인가요?"):
    print(chunk, end="", flush=True)
print()  # 줄바꿈
```

##### get_relevant_documents()

```python
def get_relevant_documents(self, query: str) -> List[Document]
```

쿼리와 관련된 문서를 검색합니다 (Multi-Query Retrieval 사용).

**Parameters**:
- `query` (str): 검색 쿼리

**Returns**:
- `List[Document]`: 관련 문서 리스트

**Example**:
```python
docs = agent.get_relevant_documents("machine learning")
for doc in docs:
    print(doc.metadata['source'])
```

##### clear_history()

```python
def clear_history() -> None
```

대화 히스토리를 초기화합니다.

**Example**:
```python
agent.clear_history()
```

##### get_history()

```python
def get_history() -> List[BaseMessage]
```

대화 히스토리를 반환합니다.

**Returns**:
- `List[BaseMessage]`: 메시지 리스트 (HumanMessage, AIMessage)

**Example**:
```python
history = agent.get_history()
print(f"대화 턴 수: {len(history) // 2}")
```

##### display_history()

```python
def display_history() -> None
```

대화 히스토리를 콘솔에 출력합니다.

**Example**:
```python
agent.display_history()
```

##### update_retriever()

```python
def update_retriever(
    self,
    search_type: str = None,
    search_kwargs: dict = None
) -> None
```

Retriever 설정을 동적으로 업데이트합니다.

**Parameters**:
- `search_type` (str, optional): 검색 타입 ("similarity" 또는 "mmr")
- `search_kwargs` (dict, optional): 검색 파라미터

**Example**:
```python
# MMR로 변경
agent.update_retriever(
    search_type="mmr",
    search_kwargs={"k": 10, "lambda_mult": 0.5}
)
```

---

## RAGBotApp 모듈

**파일**: `main.py`

대화형 CLI 애플리케이션 모듈입니다.

### RAGBotApp 클래스

CLI 기반 RAG 챗봇 애플리케이션 클래스입니다.

#### 생성자

```python
def __init__(
    self,
    auto_build: bool = True,
    auto_load: bool = True,
    use_memory: bool = True,
    search_type: str = "similarity"
)
```

**Parameters**:
- `auto_build` (bool): 벡터 스토어가 없을 경우 자동 생성
- `auto_load` (bool): 기존 벡터 스토어 자동 로드
- `use_memory` (bool): 대화 메모리 활성화
- `search_type` (str): 검색 타입 ("similarity" 또는 "mmr")

**Example**:
```python
app = RAGBotApp(
    auto_build=True,
    auto_load=True,
    use_memory=True,
    search_type="similarity"
)
```

#### 메서드

##### ask()

```python
def ask(self, question: str, streaming: bool = True) -> str
```

질문에 대한 답변을 생성합니다.

**Parameters**:
- `question` (str): 질문
- `streaming` (bool): 스트리밍 응답 사용 여부

**Returns**:
- `str`: 생성된 답변

**Example**:
```python
# 스트리밍
answer = app.ask("RAG란 무엇인가요?", streaming=True)

# 비스트리밍
answer = app.ask("RAG란 무엇인가요?", streaming=False)
```

##### search()

```python
def search(self, query: str, k: int = 5) -> None
```

문서를 검색하고 결과를 출력합니다 (답변 생성 없음).

**Parameters**:
- `query` (str): 검색 쿼리
- `k` (int): 반환할 문서 수

**Example**:
```python
app.search("machine learning", k=5)
```

##### reload_documents()

```python
def reload_documents() -> None
```

문서를 다시 로드하고 벡터 스토어를 재구성합니다.

**Example**:
```python
app.reload_documents()
```

##### update_search_type()

```python
def update_search_type(self, search_type: str) -> None
```

검색 타입을 변경합니다.

**Parameters**:
- `search_type` (str): "similarity" 또는 "mmr"

**Example**:
```python
app.update_search_type("mmr")
```

##### clear_history()

```python
def clear_history() -> None
```

대화 히스토리를 초기화합니다.

**Example**:
```python
app.clear_history()
```

##### show_history()

```python
def show_history() -> None
```

대화 히스토리를 출력합니다.

**Example**:
```python
app.show_history()
```

##### show_stats()

```python
def show_stats() -> None
```

애플리케이션 통계 정보를 출력합니다.

**Example**:
```python
app.show_stats()
```

##### run()

```python
def run() -> None
```

대화형 CLI 루프를 시작합니다.

**Example**:
```python
app.run()  # CLI 대화 시작
```

#### CLI 명령어

RAGBotApp은 다음 CLI 명령어를 지원합니다:

- `/help` - 도움말 표시
- `/quit` - 프로그램 종료
- `/clear` - 대화 히스토리 초기화
- `/history` - 대화 히스토리 표시
- `/stats` - 통계 정보 표시
- `/reload` - 문서 재로드 및 벡터 스토어 재구성
- `/search <query>` - 문서 검색
- `/memory <on|off>` - 메모리 토글
- `/search-type <similarity|mmr>` - 검색 타입 변경

**Example**:
```
You: /help
RAGBot: [도움말 표시]

You: /search-type mmr
RAGBot: Search type updated to: mmr ✅

You: RAG란 무엇인가요?
RAGBot: [답변 생성...]
```

---

## Utils 모듈

**파일**: `src/utils.py`

유틸리티 함수 모음 모듈입니다.

### 함수 목록

#### print_colored()

```python
def print_colored(
    text: str,
    color: str = "white",
    bold: bool = False,
    end: str = "\n"
) -> None
```

색상이 적용된 텍스트를 출력합니다.

**Parameters**:
- `text` (str): 출력할 텍스트
- `color` (str): 색상 ("red", "green", "blue", "yellow", "magenta", "cyan", "white")
- `bold` (bool): 볼드체 적용 여부
- `end` (str): 출력 끝 문자

**Example**:
```python
print_colored("성공!", "green", bold=True)
print_colored("경고", "yellow")
```

#### print_separator()

```python
def print_separator(char: str = "=", length: int = 80) -> None
```

구분선을 출력합니다.

**Parameters**:
- `char` (str): 구분선 문자
- `length` (int): 구분선 길이

**Example**:
```python
print_separator()  # ===============...
print_separator("-", 60)  # ---------...
```

#### print_header()

```python
def print_header(text: str, color: str = "cyan") -> None
```

헤더를 출력합니다.

**Parameters**:
- `text` (str): 헤더 텍스트
- `color` (str): 색상

**Example**:
```python
print_header("RAG Bot Application", "magenta")
```

#### truncate_text()

```python
def truncate_text(text: str, max_length: int = 100) -> str
```

텍스트를 지정된 길이로 자릅니다.

**Parameters**:
- `text` (str): 원본 텍스트
- `max_length` (int): 최대 길이

**Returns**:
- `str`: 잘린 텍스트 (필요시 "..." 추가)

**Example**:
```python
short_text = truncate_text("매우 긴 텍스트...", max_length=50)
```

---

## 사용 예시

### 기본 사용 흐름

```python
from src.document_loader import DocumentLoader
from src.vectorstore import VectorStoreManager
from src.agent import RAGAgent

# 1. 문서 로드
loader = DocumentLoader()
docs = loader.load_and_split("data/markdown", is_directory=True)

# 2. 벡터 스토어 생성
manager = VectorStoreManager()
manager.create_vectorstore(docs)

# 3. RAG 에이전트 생성
agent = RAGAgent(vectorstore_manager=manager, use_memory=True)

# 4. 질의응답
answer = agent.ask("RAG란 무엇인가요?")
print(answer)

# 5. 스트리밍 응답
for chunk in agent.ask_stream("LangChain이란?"):
    print(chunk, end="", flush=True)
```

### CLI 애플리케이션 사용

```python
from main import RAGBotApp

# 앱 생성 및 실행
app = RAGBotApp(auto_build=True, use_memory=True)
app.run()  # 대화형 CLI 시작
```

---

## 에러 처리

### 일반적인 예외

- `ValueError`: 잘못된 파라미터 또는 설정
- `FileNotFoundError`: 파일을 찾을 수 없음
- `RuntimeError`: 초기화되지 않은 객체 사용

### 예시

```python
try:
    agent = RAGAgent(vectorstore_manager=manager)
    answer = agent.ask("질문")
except ValueError as e:
    print(f"설정 오류: {e}")
except Exception as e:
    print(f"예상치 못한 오류: {e}")
```

---

## 참고 자료

- [LangChain 공식 문서](https://python.langchain.com/)
- [ChromaDB 문서](https://docs.trychroma.com/)
- [OpenAI API 문서](https://platform.openai.com/docs)
- [프로젝트 README](../README.md)
