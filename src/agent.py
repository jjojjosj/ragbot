"""
RAG 에이전트 모듈
검색된 문서를 기반으로 질문에 답변하는 에이전트
"""
from typing import List, Optional, Dict, Any
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from config import Config
from src.utils import print_colored, print_separator
from src.vectorstore import VectorStoreManager


class RAGAgent:
    """RAG 에이전트 클래스"""

    def __init__(
        self,
        vectorstore_manager: VectorStoreManager,
        model_name: Optional[str] = None,
        temperature: float = None,
        search_type: str = "similarity",
        search_kwargs: Optional[dict] = None,
        use_memory: bool = True,
    ):
        """
        Args:
            vectorstore_manager: VectorStoreManager 인스턴스
            model_name: LLM 모델 이름 (기본값: Config.OPENAI_MODEL)
            temperature: 온도 설정 (기본값: Config.TEMPERATURE)
            search_type: 검색 타입 ("similarity" 또는 "mmr")
            search_kwargs: 검색 파라미터
            use_memory: 대화 히스토리 사용 여부
        """
        self.vectorstore_manager = vectorstore_manager
        self.model_name = model_name or Config.OPENAI_MODEL
        self.temperature = temperature if temperature is not None else Config.TEMPERATURE
        self.search_type = search_type
        self.search_kwargs = search_kwargs or {"k": Config.TOP_K_RESULTS}
        self.use_memory = use_memory

        # 대화 히스토리 (메모리)
        self.chat_history: List[HumanMessage | AIMessage] = []

        # LLM 초기화
        llm_kwargs = {
            "model": self.model_name,
            "temperature": self.temperature,
        }
        if Config.OPENAI_BASE_URL:
            llm_kwargs["base_url"] = Config.OPENAI_BASE_URL

        self.llm = ChatOpenAI(**llm_kwargs)

        # Retriever 초기화
        self.base_retriever = self.vectorstore_manager.get_retriever(
            search_type=self.search_type,
            search_kwargs=self.search_kwargs
        )

        # 쿼리 변환 LLM (multi-query용)
        self.query_transformer_llm = ChatOpenAI(
            model=self.model_name,
            temperature=0.0,  # 쿼리 변환은 deterministic하게
            base_url=Config.OPENAI_BASE_URL if Config.OPENAI_BASE_URL else None
        )

        # RAG 체인 구성
        self._setup_chain()

        print_colored(
            f"RAGAgent 초기화 완료\n"
            f"  - LLM 모델: {self.model_name}\n"
            f"  - 온도: {self.temperature}\n"
            f"  - 검색 타입: {self.search_type}\n"
            f"  - 검색 파라미터: {self.search_kwargs}\n"
            f"  - 메모리 사용: {self.use_memory}\n"
            f"  - Multi-query 검색: 활성화",
            "green"
        )

    def _generate_alternative_queries(self, question: str) -> List[str]:
        """
        원래 질문을 다양한 형태로 변환

        Note: LangChain 1.0+에는 MultiQueryRetriever가 제거되어 직접 구현.
        한글 쿼리의 낮은 임베딩 품질 문제를 해결하기 위해
        영어 번역, 학술적 변형, 키워드 확장 쿼리를 생성.

        Args:
            question: 원래 질문

        Returns:
            List[str]: 변환된 질문 리스트 (원래 질문 포함)
        """
        prompt = f"""You are an AI assistant helping to generate alternative search queries.
Given a user question, generate 3 different versions of the question to retrieve relevant documents.
The variations should include:
1. The original question translated to English if it's not in English
2. A more formal/academic version
3. A version with expanded keywords

Original question: {question}

Generate 3 alternative queries (one per line):"""

        try:
            response = self.query_transformer_llm.invoke(prompt)
            alternative_queries = [q.strip() for q in response.content.strip().split('\n') if q.strip()]

            # 원래 질문도 포함
            all_queries = [question] + alternative_queries[:3]  # 최대 4개 쿼리

            return all_queries
        except Exception as e:
            print_colored(f"쿼리 변환 실패, 원래 쿼리만 사용: {e}", "yellow")
            return [question]

    def _multi_query_retrieve(self, question: str) -> List[Document]:
        """
        Multi-query retrieval: 여러 쿼리로 검색 후 결과 통합

        Args:
            question: 사용자 질문

        Returns:
            List[Document]: 검색된 문서 (중복 제거됨)
        """
        # 대체 쿼리 생성
        queries = self._generate_alternative_queries(question)

        # 각 쿼리로 검색
        all_docs = []
        seen_contents = set()

        for query in queries:
            docs = self.base_retriever.invoke(query)
            for doc in docs:
                # 중복 제거 (내용 기반)
                content_hash = hash(doc.page_content[:100])  # 처음 100자로 중복 체크
                if content_hash not in seen_contents:
                    seen_contents.add(content_hash)
                    all_docs.append(doc)

        return all_docs

    def _setup_chain(self):
        """RAG 체인 설정"""
        # 프롬프트 템플릿 구성
        if self.use_memory:
            # 대화 히스토리 포함 프롬프트
            prompt = ChatPromptTemplate.from_messages([
                ("system", Config.SYSTEM_PROMPT),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", Config.QA_PROMPT_TEMPLATE),
            ])
        else:
            # 단순 QA 프롬프트
            prompt = ChatPromptTemplate.from_messages([
                ("system", Config.SYSTEM_PROMPT),
                ("human", Config.QA_PROMPT_TEMPLATE),
            ])

        # RAG 체인 구성
        def format_docs(docs: List[Document]) -> str:
            """문서를 컨텍스트 문자열로 포맷"""
            return "\n\n".join(
                f"[출처: {doc.metadata.get('source', 'Unknown')}]\n{doc.page_content}"
                for doc in docs
            )

        # 체인 구성 (multi-query retrieval 사용)
        self.chain = (
            {
                "context": lambda q: format_docs(self._multi_query_retrieve(q)),
                "question": RunnablePassthrough(),
                "chat_history": lambda _: self.chat_history if self.use_memory else [],
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )

    def ask(
        self,
        question: str,
        show_context: bool = False,
        show_sources: bool = True,
    ) -> str:
        """
        질문에 답변

        Args:
            question: 사용자 질문
            show_context: 컨텍스트 출력 여부
            show_sources: 출처 출력 여부

        Returns:
            str: 답변
        """
        try:
            # 관련 문서 검색 (multi-query)
            retrieved_docs = self._multi_query_retrieve(question)

            # 컨텍스트 출력
            if show_context and retrieved_docs:
                print_separator()
                print_colored("검색된 컨텍스트:", "cyan", bold=True)
                for i, doc in enumerate(retrieved_docs, 1):
                    print(f"\n[{i}] {doc.metadata.get('source', 'Unknown')}")
                    print(f"{doc.page_content[:200]}...")
                print_separator()

            # 답변 생성
            answer = self.chain.invoke(question)

            # 대화 히스토리 업데이트
            if self.use_memory:
                self.chat_history.append(HumanMessage(content=question))
                self.chat_history.append(AIMessage(content=answer))

            # 출처 출력
            if show_sources and retrieved_docs:
                sources = set(doc.metadata.get('source', 'Unknown') for doc in retrieved_docs)
                print_colored(f"\n출처: {', '.join(sources)}", "yellow")

            return answer

        except Exception as e:
            print_colored(f"답변 생성 실패: {e}", "red")
            raise

    def ask_stream(
        self,
        question: str,
        show_context: bool = False,
        show_sources: bool = True,
    ):
        """
        질문에 대한 스트리밍 답변 생성

        Args:
            question: 사용자 질문
            show_context: 컨텍스트 출력 여부
            show_sources: 출처 출력 여부

        Yields:
            str: 답변 청크
        """
        try:
            # 관련 문서 검색 (multi-query)
            retrieved_docs = self._multi_query_retrieve(question)

            # 컨텍스트 출력
            if show_context and retrieved_docs:
                print_separator()
                print_colored("검색된 컨텍스트:", "cyan", bold=True)
                for i, doc in enumerate(retrieved_docs, 1):
                    print(f"\n[{i}] {doc.metadata.get('source', 'Unknown')}")
                    print(f"{doc.page_content[:200]}...")
                print_separator()

            # 스트리밍 답변 생성
            full_answer = ""
            for chunk in self.chain.stream(question):
                full_answer += chunk
                yield chunk

            # 대화 히스토리 업데이트
            if self.use_memory:
                self.chat_history.append(HumanMessage(content=question))
                self.chat_history.append(AIMessage(content=full_answer))

            # 출처 출력
            if show_sources and retrieved_docs:
                sources = set(doc.metadata.get('source', 'Unknown') for doc in retrieved_docs)
                print_colored(f"\n\n출처: {', '.join(sources)}", "yellow")

        except Exception as e:
            print_colored(f"스트리밍 답변 생성 실패: {e}", "red")
            raise

    def get_relevant_documents(self, query: str) -> List[Document]:
        """
        관련 문서 검색

        Args:
            query: 검색 쿼리

        Returns:
            List[Document]: 검색된 문서 리스트
        """
        return self._multi_query_retrieve(query)

    def clear_history(self):
        """대화 히스토리 초기화"""
        self.chat_history = []
        print_colored("대화 히스토리가 초기화되었습니다.", "green")

    def get_history(self) -> List[Dict[str, Any]]:
        """
        대화 히스토리 반환

        Returns:
            List[Dict]: 대화 히스토리 (role, content)
        """
        history = []
        for msg in self.chat_history:
            if isinstance(msg, HumanMessage):
                history.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                history.append({"role": "assistant", "content": msg.content})
        return history

    def display_history(self):
        """대화 히스토리 출력"""
        if not self.chat_history:
            print_colored("대화 히스토리가 비어 있습니다.", "yellow")
            return

        print_separator()
        print_colored("대화 히스토리", "cyan", bold=True)
        for i, msg in enumerate(self.chat_history, 1):
            if isinstance(msg, HumanMessage):
                print_colored(f"\n[{i}] 사용자:", "blue", bold=True)
                print(msg.content)
            elif isinstance(msg, AIMessage):
                print_colored(f"\n[{i}] 어시스턴트:", "green", bold=True)
                print(msg.content)
        print_separator()

    def update_retriever(
        self,
        search_type: Optional[str] = None,
        search_kwargs: Optional[dict] = None,
    ):
        """
        Retriever 설정 업데이트

        Args:
            search_type: 검색 타입 ("similarity" 또는 "mmr")
            search_kwargs: 검색 파라미터
        """
        if search_type is not None:
            self.search_type = search_type

        if search_kwargs is not None:
            self.search_kwargs = search_kwargs

        # Retriever 재생성
        self.base_retriever = self.vectorstore_manager.get_retriever(
            search_type=self.search_type,
            search_kwargs=self.search_kwargs
        )

        # 체인 재구성
        self._setup_chain()

        print_colored(
            f"Retriever 설정 업데이트 완료\n"
            f"  - 검색 타입: {self.search_type}\n"
            f"  - 검색 파라미터: {self.search_kwargs}",
            "green"
        )


if __name__ == "__main__":
    # 간단한 테스트
    from src.document_loader import DocumentLoader

    print_colored("RAGAgent 모듈 테스트", "magenta", bold=True)

    # 문서 로더로 샘플 문서 로드
    loader = DocumentLoader()
    documents = loader.load_and_split(Config.MARKDOWN_DIR, is_directory=True)

    if documents:
        # 벡터 스토어 생성
        vectorstore_manager = VectorStoreManager()

        # 기존 벡터 스토어 로드 시도
        loaded = vectorstore_manager.load_vectorstore()
        if not loaded:
            # 없으면 새로 생성
            vectorstore_manager.create_vectorstore(documents)

        # RAG 에이전트 생성
        agent = RAGAgent(
            vectorstore_manager=vectorstore_manager,
            search_type="similarity",
            use_memory=True
        )

        # 테스트 질문
        print_colored("\n테스트 질문 1: 'RAG란 무엇인가요?'", "cyan", bold=True)
        answer1 = agent.ask("RAG란 무엇인가요?", show_sources=True)
        print(f"\n답변: {answer1}")

        print_colored("\n\n테스트 질문 2: '어떤 장점이 있나요?'", "cyan", bold=True)
        answer2 = agent.ask("어떤 장점이 있나요?", show_sources=True)
        print(f"\n답변: {answer2}")

        # 대화 히스토리 출력
        agent.display_history()

    else:
        print_colored("테스트할 문서가 없습니다.", "yellow")
