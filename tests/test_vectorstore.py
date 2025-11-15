"""
VectorStoreManager 모듈 테스트
"""
import pytest
from pathlib import Path
from src.vectorstore import VectorStoreManager
from src.document_loader import DocumentLoader
from langchain_core.documents import Document
from config import Config


@pytest.fixture
def sample_documents():
    """샘플 문서 fixture"""
    return [
        Document(
            page_content="RAG는 Retrieval-Augmented Generation의 약자입니다.",
            metadata={"source": "test1.md", "file_type": "markdown"}
        ),
        Document(
            page_content="LangChain은 LLM 애플리케이션 개발 프레임워크입니다.",
            metadata={"source": "test2.md", "file_type": "markdown"}
        ),
        Document(
            page_content="OpenAI API를 사용하여 임베딩을 생성할 수 있습니다.",
            metadata={"source": "test3.md", "file_type": "markdown"}
        ),
    ]


@pytest.fixture
def vectorstore_manager(tmp_path):
    """VectorStoreManager 인스턴스 fixture (임시 디렉토리 사용)"""
    return VectorStoreManager(
        persist_directory=tmp_path / "test_vectorstore",
        collection_name="test_collection"
    )


@pytest.fixture
def vectorstore_with_data(vectorstore_manager, sample_documents):
    """데이터가 포함된 VectorStore fixture"""
    vectorstore_manager.create_vectorstore(sample_documents, show_progress=False)
    return vectorstore_manager


class TestVectorStoreManagerInit:
    """VectorStoreManager 초기화 테스트"""

    def test_init_default_settings(self):
        """기본 설정으로 초기화"""
        manager = VectorStoreManager()
        assert manager.embedding_model_name == Config.EMBEDDING_MODEL
        assert manager.persist_directory == Config.VECTOR_STORE_PATH
        assert manager.embeddings is not None
        assert manager.vectorstore is None

    def test_init_custom_settings(self, tmp_path):
        """커스텀 설정으로 초기화"""
        custom_dir = tmp_path / "custom_vectorstore"
        manager = VectorStoreManager(
            embedding_model="text-embedding-3-small",
            persist_directory=custom_dir,
            collection_name="custom_collection"
        )
        assert manager.embedding_model_name == "text-embedding-3-small"
        assert manager.persist_directory == custom_dir
        assert manager.collection_name == "custom_collection"
        assert custom_dir.exists()

    def test_embeddings_initialization(self, vectorstore_manager):
        """임베딩 객체 초기화 확인"""
        assert vectorstore_manager.embeddings is not None
        assert hasattr(vectorstore_manager.embeddings, 'embed_query')
        assert hasattr(vectorstore_manager.embeddings, 'embed_documents')


class TestVectorStoreCreation:
    """벡터 스토어 생성 테스트"""

    @pytest.mark.integration
    def test_create_vectorstore(self, vectorstore_manager, sample_documents):
        """벡터 스토어 생성"""
        vectorstore = vectorstore_manager.create_vectorstore(
            sample_documents,
            show_progress=False
        )

        assert vectorstore is not None
        assert vectorstore_manager.vectorstore is not None
        assert vectorstore_manager.vectorstore._collection.count() == len(sample_documents)

    @pytest.mark.integration
    def test_create_vectorstore_empty_documents(self, vectorstore_manager):
        """빈 문서 리스트로 벡터 스토어 생성 시도"""
        with pytest.raises(ValueError, match="문서 리스트가 비어 있습니다"):
            vectorstore_manager.create_vectorstore([], show_progress=False)

    @pytest.mark.integration
    def test_create_vectorstore_persistence(self, vectorstore_manager, sample_documents):
        """벡터 스토어 영속성 확인"""
        vectorstore_manager.create_vectorstore(sample_documents, show_progress=False)

        # persist_directory에 파일이 생성되었는지 확인
        assert vectorstore_manager.persist_directory.exists()
        assert len(list(vectorstore_manager.persist_directory.iterdir())) > 0


class TestVectorStoreLoading:
    """벡터 스토어 로딩 테스트"""

    @pytest.mark.integration
    def test_load_existing_vectorstore(self, vectorstore_with_data, sample_documents):
        """기존 벡터 스토어 로드"""
        # 새로운 manager 인스턴스 생성 (같은 디렉토리)
        new_manager = VectorStoreManager(
            persist_directory=vectorstore_with_data.persist_directory,
            collection_name=vectorstore_with_data.collection_name
        )

        loaded = new_manager.load_vectorstore()
        assert loaded is not None
        assert new_manager.vectorstore is not None
        assert new_manager.vectorstore._collection.count() == len(sample_documents)

    @pytest.mark.integration
    def test_load_nonexistent_vectorstore(self, tmp_path):
        """존재하지 않는 벡터 스토어 로드"""
        manager = VectorStoreManager(
            persist_directory=tmp_path / "nonexistent",
            collection_name="nonexistent_collection"
        )

        loaded = manager.load_vectorstore()
        # 빈 컬렉션이 생성됨
        assert loaded is None or manager.vectorstore._collection.count() == 0


class TestDocumentAddition:
    """문서 추가 테스트"""

    @pytest.mark.integration
    def test_add_documents(self, vectorstore_with_data):
        """기존 벡터 스토어에 문서 추가"""
        initial_count = vectorstore_with_data.vectorstore._collection.count()

        new_docs = [
            Document(
                page_content="ChromaDB는 벡터 데이터베이스입니다.",
                metadata={"source": "test4.md", "file_type": "markdown"}
            ),
        ]

        vectorstore_with_data.add_documents(new_docs, show_progress=False)

        new_count = vectorstore_with_data.vectorstore._collection.count()
        assert new_count == initial_count + len(new_docs)

    @pytest.mark.integration
    def test_add_documents_without_vectorstore(self, vectorstore_manager):
        """벡터 스토어 없이 문서 추가 시도"""
        new_docs = [
            Document(
                page_content="Test content",
                metadata={"source": "test.md"}
            ),
        ]

        with pytest.raises(ValueError, match="벡터 스토어가 초기화되지 않았습니다"):
            vectorstore_manager.add_documents(new_docs, show_progress=False)

    @pytest.mark.integration
    def test_add_empty_documents(self, vectorstore_with_data, capsys):
        """빈 문서 리스트 추가"""
        vectorstore_with_data.add_documents([], show_progress=True)
        captured = capsys.readouterr()
        assert "추가할 문서가 없습니다" in captured.out


class TestSimilaritySearch:
    """유사도 검색 테스트"""

    @pytest.mark.integration
    def test_similarity_search(self, vectorstore_with_data):
        """유사도 검색"""
        results = vectorstore_with_data.similarity_search("RAG", k=2)

        assert isinstance(results, list)
        assert len(results) <= 2
        assert all(isinstance(doc, Document) for doc in results)

    @pytest.mark.integration
    def test_similarity_search_with_score(self, vectorstore_with_data):
        """유사도 검색 (스코어 포함)"""
        results = vectorstore_with_data.similarity_search_with_score("LangChain", k=2)

        assert isinstance(results, list)
        assert len(results) <= 2
        assert all(isinstance(item, tuple) for item in results)
        assert all(isinstance(item[0], Document) for item in results)
        assert all(isinstance(item[1], float) for item in results)

    @pytest.mark.integration
    def test_similarity_search_default_k(self, vectorstore_with_data):
        """기본 k 값으로 검색"""
        results = vectorstore_with_data.similarity_search("OpenAI")

        assert isinstance(results, list)
        assert len(results) <= Config.TOP_K_RESULTS

    @pytest.mark.integration
    def test_similarity_search_without_vectorstore(self, vectorstore_manager):
        """벡터 스토어 없이 검색 시도"""
        with pytest.raises(ValueError, match="벡터 스토어가 초기화되지 않았습니다"):
            vectorstore_manager.similarity_search("test")


class TestMMRSearch:
    """MMR 검색 테스트"""

    @pytest.mark.integration
    def test_mmr_search(self, vectorstore_with_data):
        """MMR 검색 기본 동작"""
        results = vectorstore_with_data.max_marginal_relevance_search("RAG", k=2)

        assert isinstance(results, list)
        assert len(results) <= 2
        assert all(isinstance(doc, Document) for doc in results)

    @pytest.mark.integration
    def test_mmr_search_with_lambda(self, vectorstore_with_data):
        """MMR 검색 lambda_mult 파라미터 테스트"""
        # lambda_mult=1.0 (관련성 중시)
        results_relevance = vectorstore_with_data.max_marginal_relevance_search(
            "LangChain", k=2, lambda_mult=1.0
        )

        # lambda_mult=0.0 (다양성 중시)
        results_diversity = vectorstore_with_data.max_marginal_relevance_search(
            "LangChain", k=2, lambda_mult=0.0
        )

        assert isinstance(results_relevance, list)
        assert isinstance(results_diversity, list)
        assert len(results_relevance) <= 2
        assert len(results_diversity) <= 2

    @pytest.mark.integration
    def test_mmr_search_with_fetch_k(self, vectorstore_with_data):
        """MMR 검색 fetch_k 파라미터 테스트"""
        results = vectorstore_with_data.max_marginal_relevance_search(
            "OpenAI", k=2, fetch_k=3
        )

        assert isinstance(results, list)
        assert len(results) <= 2

    @pytest.mark.integration
    def test_mmr_search_without_vectorstore(self, vectorstore_manager):
        """벡터 스토어 없이 MMR 검색 시도"""
        with pytest.raises(ValueError, match="벡터 스토어가 초기화되지 않았습니다"):
            vectorstore_manager.max_marginal_relevance_search("test")


class TestRetriever:
    """Retriever 테스트"""

    @pytest.mark.integration
    def test_get_retriever(self, vectorstore_with_data):
        """Retriever 객체 생성"""
        retriever = vectorstore_with_data.get_retriever()

        assert retriever is not None
        assert hasattr(retriever, 'invoke')

    @pytest.mark.integration
    def test_get_retriever_custom_kwargs(self, vectorstore_with_data):
        """커스텀 파라미터로 Retriever 생성"""
        retriever = vectorstore_with_data.get_retriever(search_kwargs={"k": 2})

        assert retriever is not None

    @pytest.mark.integration
    def test_get_retriever_mmr(self, vectorstore_with_data):
        """MMR 타입으로 Retriever 생성"""
        retriever = vectorstore_with_data.get_retriever(
            search_type="mmr",
            search_kwargs={"k": 2, "fetch_k": 4, "lambda_mult": 0.5}
        )

        assert retriever is not None
        assert hasattr(retriever, 'invoke')

    @pytest.mark.integration
    def test_get_retriever_similarity(self, vectorstore_with_data):
        """Similarity 타입으로 Retriever 생성"""
        retriever = vectorstore_with_data.get_retriever(
            search_type="similarity",
            search_kwargs={"k": 3}
        )

        assert retriever is not None
        assert hasattr(retriever, 'invoke')

    @pytest.mark.integration
    def test_get_retriever_without_vectorstore(self, vectorstore_manager):
        """벡터 스토어 없이 Retriever 생성 시도"""
        with pytest.raises(ValueError, match="벡터 스토어가 초기화되지 않았습니다"):
            vectorstore_manager.get_retriever()


class TestCollectionDeletion:
    """컬렉션 삭제 테스트"""

    @pytest.mark.integration
    def test_delete_collection(self, vectorstore_with_data):
        """컬렉션 삭제"""
        vectorstore_with_data.delete_collection()
        assert vectorstore_with_data.vectorstore is None

    @pytest.mark.integration
    def test_delete_nonexistent_collection(self, vectorstore_manager):
        """존재하지 않는 컬렉션 삭제 시도"""
        # vectorstore가 None이면 아무 동작도 하지 않음
        vectorstore_manager.delete_collection()
        assert vectorstore_manager.vectorstore is None


class TestStatistics:
    """통계 기능 테스트"""

    @pytest.mark.unit
    def test_get_statistics_with_data(self, vectorstore_with_data, sample_documents):
        """데이터가 있는 경우 통계 정보"""
        stats = vectorstore_with_data.get_statistics()

        assert 'total_documents' in stats
        assert 'collection_name' in stats
        assert 'persist_directory' in stats
        assert 'embedding_model' in stats

        assert stats['total_documents'] == len(sample_documents)
        assert stats['collection_name'] == vectorstore_with_data.collection_name

    @pytest.mark.unit
    def test_get_statistics_without_data(self, vectorstore_manager):
        """데이터가 없는 경우 통계 정보"""
        stats = vectorstore_manager.get_statistics()

        assert 'total_documents' in stats
        assert 'collection_name' in stats
        assert 'persist_directory' in stats

        assert stats['total_documents'] == 0

    @pytest.mark.unit
    def test_display_statistics(self, vectorstore_with_data, capsys):
        """통계 정보 출력"""
        vectorstore_with_data.display_statistics()
        captured = capsys.readouterr()

        assert "벡터 스토어 통계" in captured.out
        assert "컬렉션 이름" in captured.out
        assert "총 문서 수" in captured.out


class TestRealDocumentIntegration:
    """실제 문서 로더와의 통합 테스트"""

    @pytest.mark.integration
    @pytest.mark.slow
    def test_integration_with_document_loader(self, tmp_path, sample_markdown_files):
        """DocumentLoader와 통합 테스트"""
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

        # 검색 테스트
        results = manager.similarity_search("RAG", k=3)
        assert isinstance(results, list)
        assert len(results) > 0

        # 통계 확인
        stats = manager.get_statistics()
        assert stats['total_documents'] == len(documents)
