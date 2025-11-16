"""
RAGAgent 모듈 테스트
"""
import pytest
from pathlib import Path
from src.agent import RAGAgent
from src.vectorstore import VectorStoreManager
from src.document_loader import DocumentLoader
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, AIMessage
from config import Config


@pytest.fixture
def sample_documents():
    """샘플 문서 fixture"""
    return [
        Document(
            page_content="RAG는 Retrieval-Augmented Generation의 약자입니다. "
                        "RAG는 검색 기반 생성 모델로, 외부 지식을 활용하여 더 정확한 답변을 생성합니다.",
            metadata={"source": "test1.md", "file_type": "markdown"}
        ),
        Document(
            page_content="LangChain은 LLM 애플리케이션 개발 프레임워크입니다. "
                        "RAG 시스템 구축에 매우 유용한 도구입니다.",
            metadata={"source": "test2.md", "file_type": "markdown"}
        ),
        Document(
            page_content="OpenAI API를 사용하여 임베딩을 생성할 수 있습니다. "
                        "임베딩은 텍스트를 벡터로 변환하는 과정입니다.",
            metadata={"source": "test3.md", "file_type": "markdown"}
        ),
    ]


@pytest.fixture
def vectorstore_with_data(tmp_path, sample_documents):
    """데이터가 포함된 VectorStore fixture"""
    manager = VectorStoreManager(
        persist_directory=tmp_path / "test_vectorstore",
        collection_name="test_collection"
    )
    manager.create_vectorstore(sample_documents, show_progress=False)
    return manager


@pytest.fixture
def rag_agent(vectorstore_with_data):
    """RAGAgent 인스턴스 fixture"""
    return RAGAgent(
        vectorstore_manager=vectorstore_with_data,
        use_memory=True
    )


@pytest.fixture
def rag_agent_no_memory(vectorstore_with_data):
    """메모리 없는 RAGAgent 인스턴스 fixture"""
    return RAGAgent(
        vectorstore_manager=vectorstore_with_data,
        use_memory=False
    )


class TestRAGAgentInit:
    """RAGAgent 초기화 테스트"""

    @pytest.mark.unit
    def test_init_default_settings(self, vectorstore_with_data):
        """기본 설정으로 초기화"""
        agent = RAGAgent(vectorstore_manager=vectorstore_with_data)

        assert agent.model_name == Config.OPENAI_MODEL
        assert agent.temperature == Config.TEMPERATURE
        assert agent.search_type == "similarity"
        assert agent.use_memory is True
        assert agent.llm is not None
        assert agent.base_retriever is not None
        assert agent.chain is not None
        assert len(agent.chat_history) == 0

    @pytest.mark.unit
    def test_init_custom_settings(self, vectorstore_with_data):
        """커스텀 설정으로 초기화"""
        agent = RAGAgent(
            vectorstore_manager=vectorstore_with_data,
            model_name="gpt-4",
            temperature=0.5,
            search_type="mmr",
            search_kwargs={"k": 3, "fetch_k": 6, "lambda_mult": 0.7},
            use_memory=False
        )

        assert agent.model_name == "gpt-4"
        assert agent.temperature == 0.5
        assert agent.search_type == "mmr"
        assert agent.search_kwargs == {"k": 3, "fetch_k": 6, "lambda_mult": 0.7}
        assert agent.use_memory is False

    @pytest.mark.unit
    def test_llm_initialization(self, rag_agent):
        """LLM 초기화 확인"""
        assert rag_agent.llm is not None
        assert hasattr(rag_agent.llm, 'invoke')

    @pytest.mark.unit
    def test_retriever_initialization(self, rag_agent):
        """Retriever 초기화 확인"""
        assert rag_agent.base_retriever is not None
        assert hasattr(rag_agent.base_retriever, 'invoke')


class TestDocumentRetrieval:
    """문서 검색 테스트"""

    @pytest.mark.integration
    def test_get_relevant_documents(self, rag_agent):
        """관련 문서 검색"""
        docs = rag_agent.get_relevant_documents("RAG")

        assert isinstance(docs, list)
        assert len(docs) > 0
        assert all(isinstance(doc, Document) for doc in docs)

    @pytest.mark.integration
    def test_get_relevant_documents_query(self, rag_agent):
        """특정 쿼리로 문서 검색"""
        docs = rag_agent.get_relevant_documents("LangChain")

        assert isinstance(docs, list)
        assert len(docs) > 0


class TestQuestionAnswering:
    """질문 답변 테스트"""

    @pytest.mark.integration
    @pytest.mark.slow
    def test_ask_basic(self, rag_agent):
        """기본 질문 답변"""
        answer = rag_agent.ask("RAG란 무엇인가요?", show_sources=False)

        assert isinstance(answer, str)
        assert len(answer) > 0

    @pytest.mark.integration
    @pytest.mark.slow
    def test_ask_with_sources(self, rag_agent, capsys):
        """출처 포함 질문 답변"""
        answer = rag_agent.ask("RAG란 무엇인가요?", show_sources=True)

        assert isinstance(answer, str)
        captured = capsys.readouterr()
        assert "출처:" in captured.out

    @pytest.mark.integration
    @pytest.mark.slow
    def test_ask_with_context(self, rag_agent, capsys):
        """컨텍스트 출력 포함 질문 답변"""
        answer = rag_agent.ask(
            "LangChain이란 무엇인가요?",
            show_context=True,
            show_sources=False
        )

        assert isinstance(answer, str)
        captured = capsys.readouterr()
        assert "검색된 컨텍스트" in captured.out


class TestConversationMemory:
    """대화 히스토리 테스트"""

    @pytest.mark.integration
    @pytest.mark.slow
    def test_memory_update(self, rag_agent):
        """메모리 업데이트 확인"""
        initial_history_len = len(rag_agent.chat_history)

        rag_agent.ask("RAG란 무엇인가요?", show_sources=False)

        # 질문 + 답변 = 2개 추가
        assert len(rag_agent.chat_history) == initial_history_len + 2

    @pytest.mark.integration
    @pytest.mark.slow
    def test_memory_content(self, rag_agent):
        """메모리 내용 확인"""
        question = "RAG란 무엇인가요?"
        answer = rag_agent.ask(question, show_sources=False)

        assert len(rag_agent.chat_history) >= 2
        assert isinstance(rag_agent.chat_history[-2], HumanMessage)
        assert isinstance(rag_agent.chat_history[-1], AIMessage)
        assert rag_agent.chat_history[-2].content == question
        assert rag_agent.chat_history[-1].content == answer

    @pytest.mark.integration
    @pytest.mark.slow
    def test_no_memory(self, rag_agent_no_memory):
        """메모리 비활성화 테스트"""
        rag_agent_no_memory.ask("RAG란 무엇인가요?", show_sources=False)

        # 메모리 비활성화 시 히스토리 저장 안 됨
        assert len(rag_agent_no_memory.chat_history) == 0

    @pytest.mark.unit
    def test_clear_history(self, rag_agent):
        """히스토리 초기화"""
        # 히스토리에 더미 데이터 추가
        rag_agent.chat_history.append(HumanMessage(content="Test"))
        rag_agent.chat_history.append(AIMessage(content="Test answer"))

        assert len(rag_agent.chat_history) > 0

        rag_agent.clear_history()

        assert len(rag_agent.chat_history) == 0

    @pytest.mark.unit
    def test_get_history(self, rag_agent):
        """히스토리 조회"""
        # 더미 히스토리 추가
        rag_agent.chat_history.append(HumanMessage(content="Question 1"))
        rag_agent.chat_history.append(AIMessage(content="Answer 1"))
        rag_agent.chat_history.append(HumanMessage(content="Question 2"))
        rag_agent.chat_history.append(AIMessage(content="Answer 2"))

        history = rag_agent.get_history()

        assert len(history) == 4
        assert history[0] == {"role": "user", "content": "Question 1"}
        assert history[1] == {"role": "assistant", "content": "Answer 1"}
        assert history[2] == {"role": "user", "content": "Question 2"}
        assert history[3] == {"role": "assistant", "content": "Answer 2"}

    @pytest.mark.unit
    def test_display_history(self, rag_agent, capsys):
        """히스토리 출력"""
        # 더미 히스토리 추가
        rag_agent.chat_history.append(HumanMessage(content="Test question"))
        rag_agent.chat_history.append(AIMessage(content="Test answer"))

        rag_agent.display_history()

        captured = capsys.readouterr()
        assert "대화 히스토리" in captured.out
        assert "사용자:" in captured.out
        assert "어시스턴트:" in captured.out
        assert "Test question" in captured.out
        assert "Test answer" in captured.out

    @pytest.mark.unit
    def test_display_empty_history(self, rag_agent, capsys):
        """빈 히스토리 출력"""
        rag_agent.display_history()

        captured = capsys.readouterr()
        assert "비어 있습니다" in captured.out


class TestStreaming:
    """스트리밍 테스트"""

    @pytest.mark.integration
    @pytest.mark.slow
    def test_ask_stream(self, rag_agent):
        """스트리밍 답변 생성"""
        chunks = []
        for chunk in rag_agent.ask_stream("RAG란 무엇인가요?", show_sources=False):
            chunks.append(chunk)
            assert isinstance(chunk, str)

        # 청크가 생성되었는지 확인
        assert len(chunks) > 0

        # 전체 답변 확인
        full_answer = "".join(chunks)
        assert len(full_answer) > 0

    @pytest.mark.integration
    @pytest.mark.slow
    def test_stream_memory_update(self, rag_agent):
        """스트리밍 시 메모리 업데이트"""
        initial_history_len = len(rag_agent.chat_history)

        # 스트리밍 실행
        for _ in rag_agent.ask_stream("RAG란 무엇인가요?", show_sources=False):
            pass

        # 질문 + 답변 = 2개 추가
        assert len(rag_agent.chat_history) == initial_history_len + 2


class TestRetrieverUpdate:
    """Retriever 업데이트 테스트"""

    @pytest.mark.unit
    def test_update_retriever_search_type(self, rag_agent):
        """검색 타입 업데이트"""
        initial_search_type = rag_agent.search_type

        rag_agent.update_retriever(search_type="mmr")

        assert rag_agent.search_type == "mmr"
        assert rag_agent.search_type != initial_search_type

    @pytest.mark.unit
    def test_update_retriever_search_kwargs(self, rag_agent):
        """검색 파라미터 업데이트"""
        new_kwargs = {"k": 5, "fetch_k": 10, "lambda_mult": 0.5}

        rag_agent.update_retriever(search_kwargs=new_kwargs)

        assert rag_agent.search_kwargs == new_kwargs

    @pytest.mark.unit
    def test_update_retriever_both(self, rag_agent):
        """검색 타입과 파라미터 동시 업데이트"""
        new_kwargs = {"k": 3}

        rag_agent.update_retriever(
            search_type="mmr",
            search_kwargs=new_kwargs
        )

        assert rag_agent.search_type == "mmr"
        assert rag_agent.search_kwargs == new_kwargs


class TestRealDocumentIntegration:
    """실제 문서 로더와의 통합 테스트"""

    @pytest.mark.integration
    @pytest.mark.slow
    def test_integration_with_real_documents(self, tmp_path, sample_markdown_files):
        """실제 마크다운 파일을 사용한 통합 테스트"""
        if not sample_markdown_files:
            pytest.skip("샘플 마크다운 파일이 없습니다")

        # 문서 로더로 문서 로드
        loader = DocumentLoader()
        documents = loader.load_and_split(
            Config.MARKDOWN_DIR,
            is_directory=True
        )

        if not documents:
            pytest.skip("로드된 문서가 없습니다")

        # 벡터 스토어 생성
        manager = VectorStoreManager(
            persist_directory=tmp_path / "integration_test",
            collection_name="integration_test"
        )
        manager.create_vectorstore(documents, show_progress=False)

        # RAG 에이전트 생성
        agent = RAGAgent(
            vectorstore_manager=manager,
            use_memory=True
        )

        # 질문 답변 테스트
        answer = agent.ask("RAG란 무엇인가요?", show_sources=False)

        assert isinstance(answer, str)
        assert len(answer) > 0
        assert len(agent.chat_history) == 2  # 질문 + 답변
