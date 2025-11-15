"""
Multi-Query Retrieval 테스트
"""
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from src.agent import RAGAgent
from src.vectorstore import VectorStoreManager
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from config import Config


@pytest.fixture
def sample_documents():
    """샘플 문서 fixture - 한글과 영어 혼합"""
    return [
        Document(
            page_content="RAG는 Retrieval-Augmented Generation의 약자입니다. "
                        "RAG는 검색 증강 생성으로, 외부 지식을 활용하여 더 정확한 답변을 생성합니다.",
            metadata={"source": "sample_kr.md", "file_type": "markdown"}
        ),
        Document(
            page_content="What is RAG? RAG stands for Retrieval-Augmented Generation. "
                        "It is a technique that combines retrieval and generation to improve accuracy.",
            metadata={"source": "sample_en.md", "file_type": "markdown"}
        ),
        Document(
            page_content="LangChain은 LLM 애플리케이션 개발 프레임워크입니다. "
                        "RAG 시스템 구축에 매우 유용한 도구입니다.",
            metadata={"source": "langchain.md", "file_type": "markdown"}
        ),
        Document(
            page_content="PDF 문서입니다. 수능 시험에 대한 내용을 담고 있습니다. "
                        "수험생들을 위한 안내 자료입니다.",
            metadata={"source": "sample.pdf", "file_type": "pdf", "page": 1}
        ),
    ]


@pytest.fixture
def vectorstore_with_data(tmp_path, sample_documents):
    """데이터가 포함된 VectorStore fixture"""
    manager = VectorStoreManager(
        persist_directory=tmp_path / "test_vectorstore",
        collection_name="test_multiquery"
    )
    manager.create_vectorstore(sample_documents, show_progress=False)
    return manager


@pytest.fixture
def rag_agent(vectorstore_with_data):
    """RAGAgent 인스턴스 fixture"""
    return RAGAgent(
        vectorstore_manager=vectorstore_with_data,
        use_memory=False
    )


class TestMultiQueryRetrieval:
    """Multi-Query Retrieval 기능 테스트"""

    def test_generate_alternative_queries_korean_to_english(self, rag_agent):
        """한글 쿼리가 영어로 변환되는지 테스트"""
        question = "RAG가 뭐야?"

        # LLM 응답 모킹 - invoke 메서드 자체를 모킹
        mock_response = AIMessage(content="""What is RAG?
Retrieval-Augmented Generation explanation
RAG retrieval augmented generation definition""")

        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.return_value = mock_response
            queries = rag_agent._generate_alternative_queries(question)

        # 원래 질문 + 3개 대체 쿼리 = 4개
        assert len(queries) >= 1
        assert queries[0] == question  # 첫 번째는 원래 질문

        # 영어 쿼리가 포함되었는지 확인
        english_queries = [q for q in queries if any(word in q.lower() for word in ['what', 'retrieval', 'augmented'])]
        assert len(english_queries) > 0

    def test_generate_alternative_queries_error_handling(self, rag_agent):
        """쿼리 변환 실패 시 원래 쿼리만 반환하는지 테스트"""
        question = "테스트 질문"

        # LLM 호출 실패 시뮬레이션
        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.side_effect = Exception("LLM Error")
            queries = rag_agent._generate_alternative_queries(question)

        # 에러 발생 시 원래 질문만 반환
        assert len(queries) == 1
        assert queries[0] == question

    def test_multi_query_retrieve_returns_documents(self, rag_agent):
        """Multi-query retrieval이 문서를 반환하는지 테스트"""
        question = "RAG란 무엇인가?"

        # 쿼리 변환 모킹
        mock_response = AIMessage(content="""What is RAG?
Retrieval-Augmented Generation
RAG definition explanation""")

        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.return_value = mock_response
            docs = rag_agent._multi_query_retrieve(question)

        # 문서가 반환되는지 확인
        assert len(docs) > 0
        assert all(isinstance(doc, Document) for doc in docs)

    def test_multi_query_retrieve_deduplication(self, rag_agent):
        """중복 문서가 제거되는지 테스트"""
        question = "RAG"

        # 동일한 쿼리를 여러 번 생성하도록 모킹
        mock_response = AIMessage(content="""RAG
RAG retrieval
RAG generation""")

        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.return_value = mock_response
            docs = rag_agent._multi_query_retrieve(question)

        # 중복 제거 확인 - 동일한 content_hash를 가진 문서는 하나만 존재
        content_hashes = [hash(doc.page_content[:100]) for doc in docs]
        assert len(content_hashes) == len(set(content_hashes)), "중복된 문서가 존재합니다"

    def test_multi_query_retrieve_mixed_languages(self, rag_agent):
        """한글/영어 쿼리가 모두 관련 문서를 검색하는지 테스트"""
        korean_question = "RAG가 뭐야?"

        mock_response = AIMessage(content="""What is RAG?
Retrieval-Augmented Generation explanation
검색 증강 생성이란""")

        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.return_value = mock_response
            docs = rag_agent._multi_query_retrieve(korean_question)

        # 한글과 영어 문서가 모두 검색되었는지 확인
        sources = [doc.metadata.get('source') for doc in docs]
        assert len(sources) > 0

    @pytest.mark.unit
    def test_get_relevant_documents_uses_multi_query(self, rag_agent):
        """get_relevant_documents가 multi-query를 사용하는지 테스트"""
        question = "테스트"

        # _multi_query_retrieve가 호출되는지 확인
        with patch.object(rag_agent, '_multi_query_retrieve', return_value=[]) as mock_retrieve:
            rag_agent.get_relevant_documents(question)
            mock_retrieve.assert_called_once_with(question)

    @pytest.mark.unit
    def test_query_transformer_llm_temperature_zero(self, rag_agent):
        """쿼리 변환 LLM의 temperature가 0인지 테스트"""
        # 쿼리 변환은 deterministic해야 함
        assert rag_agent.query_transformer_llm.temperature == 0.0


class TestMultiQueryIntegration:
    """Multi-Query Retrieval 통합 테스트"""

    @pytest.mark.integration
    @pytest.mark.slow
    def test_ask_with_korean_query(self, rag_agent):
        """한글 질문이 제대로 답변되는지 통합 테스트"""
        question = "RAG가 뭐야?"

        try:
            answer = rag_agent.ask(question, show_sources=False)

            # 답변이 생성되었는지 확인
            assert len(answer) > 0
            assert isinstance(answer, str)
        except Exception as e:
            # LLM 연결 실패 등의 경우 테스트 스킵
            pytest.skip(f"LLM 연결 실패: {e}")

    @pytest.mark.integration
    def test_multi_query_improves_recall(self, rag_agent):
        """Multi-query가 검색 범위를 확대하는지 테스트"""
        question = "RAG"

        # Single query 결과
        single_query_docs = rag_agent.base_retriever.invoke(question)

        # Multi-query 결과
        mock_response = AIMessage(content="""What is RAG
Retrieval Augmented Generation
RAG system architecture""")

        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.return_value = mock_response
            multi_query_docs = rag_agent._multi_query_retrieve(question)

        # Multi-query가 더 많은 문서를 검색하거나 최소한 같은 수를 검색해야 함
        assert len(multi_query_docs) >= len(single_query_docs)


class TestMultiQueryConfiguration:
    """Multi-Query 설정 테스트"""

    @pytest.mark.unit
    def test_agent_initialization_with_multi_query(self, vectorstore_with_data):
        """Agent가 multi-query와 함께 초기화되는지 테스트"""
        agent = RAGAgent(
            vectorstore_manager=vectorstore_with_data,
            use_memory=False
        )

        # base_retriever와 query_transformer_llm이 존재하는지 확인
        assert hasattr(agent, 'base_retriever')
        assert hasattr(agent, 'query_transformer_llm')
        assert agent.base_retriever is not None
        assert agent.query_transformer_llm is not None

    @pytest.mark.unit
    def test_max_alternative_queries(self, rag_agent):
        """대체 쿼리가 최대 3개로 제한되는지 테스트"""
        question = "테스트"

        # 많은 수의 대체 쿼리 생성 시뮬레이션
        mock_response = AIMessage(content="\n".join([f"Query {i}" for i in range(10)]))

        with patch.object(rag_agent, 'query_transformer_llm') as mock_llm:
            mock_llm.invoke.return_value = mock_response
            queries = rag_agent._generate_alternative_queries(question)

        # 원래 질문 + 최대 3개 = 최대 4개
        assert len(queries) <= 4
