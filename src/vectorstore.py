"""
벡터 스토어 모듈
문서를 벡터화하여 검색 가능한 데이터베이스 구축
"""
from pathlib import Path
from typing import List, Optional, Union
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import OllamaEmbeddings
from langchain_chroma import Chroma
from config import Config
from src.utils import print_colored, print_separator


class VectorStoreManager:
    """벡터 스토어 관리 클래스"""

    def __init__(
        self,
        embedding_model: Optional[str] = None,
        persist_directory: Optional[Union[str, Path]] = None,
        collection_name: str = "ragbot_documents",
    ):
        """
        Args:
            embedding_model: 임베딩 모델 이름 (기본값: Config.EMBEDDING_MODEL)
            persist_directory: 벡터 스토어 저장 디렉토리 (기본값: Config.VECTOR_STORE_PATH)
            collection_name: ChromaDB 컬렉션 이름
        """
        self.embedding_model_name = embedding_model or Config.EMBEDDING_MODEL
        self.persist_directory = Path(persist_directory or Config.VECTOR_STORE_PATH)
        self.collection_name = collection_name

        # persist_directory 생성
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # Embeddings 초기화 (Ollama 또는 OpenAI)
        # Ollama 전용 임베딩 모델인지 확인
        ollama_models = ["nomic-embed-text", "mxbai-embed-large", "all-minilm"]
        is_ollama_model = any(model in self.embedding_model_name.lower() for model in ollama_models)

        if Config.OPENAI_BASE_URL and is_ollama_model:
            # Ollama Embeddings 사용
            # Ollama의 base_url에서 /v1 제거
            base_url = Config.OPENAI_BASE_URL.replace("/v1", "")
            self.embeddings = OllamaEmbeddings(
                model=self.embedding_model_name,
                base_url=base_url,
            )
        else:
            # OpenAI Embeddings 사용
            embedding_kwargs = {
                "model": self.embedding_model_name,
            }
            if Config.OPENAI_BASE_URL:
                embedding_kwargs["base_url"] = Config.OPENAI_BASE_URL

            self.embeddings = OpenAIEmbeddings(**embedding_kwargs)

        # VectorStore 초기화 (나중에 로드 또는 생성)
        self.vectorstore: Optional[Chroma] = None

        print_colored(
            f"VectorStoreManager 초기화 완료\n"
            f"  - 임베딩 모델: {self.embedding_model_name}\n"
            f"  - 저장 경로: {self.persist_directory}\n"
            f"  - 컬렉션: {self.collection_name}",
            "green"
        )

    def create_vectorstore(
        self,
        documents: List[Document],
        show_progress: bool = True,
    ) -> Chroma:
        """
        새로운 벡터 스토어 생성

        Args:
            documents: 임베딩할 문서 리스트
            show_progress: 진행 상황 출력 여부

        Returns:
            Chroma: 생성된 벡터 스토어
        """
        if not documents:
            raise ValueError("문서 리스트가 비어 있습니다.")

        if show_progress:
            print_separator()
            print_colored(
                f"벡터 스토어 생성 시작: {len(documents)}개 문서",
                "cyan",
                bold=True
            )

        try:
            # ChromaDB 벡터 스토어 생성
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                collection_name=self.collection_name,
                persist_directory=str(self.persist_directory),
            )

            if show_progress:
                print_colored(
                    f"벡터 스토어 생성 완료: {len(documents)}개 문서 임베딩됨",
                    "green",
                    bold=True
                )
                print_separator()

            return self.vectorstore

        except Exception as e:
            print_colored(f"벡터 스토어 생성 실패: {e}", "red")
            raise

    def load_vectorstore(self) -> Optional[Chroma]:
        """
        기존 벡터 스토어 로드

        Returns:
            Optional[Chroma]: 로드된 벡터 스토어 (없으면 None)
        """
        try:
            # ChromaDB는 persist_directory에 데이터가 있으면 자동으로 로드
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=str(self.persist_directory),
            )

            # 문서 수 확인
            doc_count = self.vectorstore._collection.count()

            if doc_count > 0:
                print_colored(
                    f"벡터 스토어 로드 완료: {doc_count}개 문서",
                    "green"
                )
                return self.vectorstore
            else:
                print_colored("빈 벡터 스토어입니다.", "yellow")
                return None

        except Exception as e:
            print_colored(f"벡터 스토어 로드 실패: {e}", "yellow")
            return None

    def add_documents(
        self,
        documents: List[Document],
        show_progress: bool = True,
    ) -> None:
        """
        기존 벡터 스토어에 문서 추가 (증분 업데이트)

        Args:
            documents: 추가할 문서 리스트
            show_progress: 진행 상황 출력 여부
        """
        if not documents:
            print_colored("추가할 문서가 없습니다.", "yellow")
            return

        if self.vectorstore is None:
            print_colored(
                "벡터 스토어가 없습니다. create_vectorstore()를 먼저 실행하세요.",
                "red"
            )
            raise ValueError("벡터 스토어가 초기화되지 않았습니다.")

        if show_progress:
            print_colored(f"문서 추가 중: {len(documents)}개", "cyan")

        try:
            self.vectorstore.add_documents(documents)

            if show_progress:
                print_colored(f"문서 추가 완료: {len(documents)}개", "green")

        except Exception as e:
            print_colored(f"문서 추가 실패: {e}", "red")
            raise

    def similarity_search(
        self,
        query: str,
        k: int = None,
        filter: Optional[dict] = None,
    ) -> List[Document]:
        """
        유사도 검색

        Args:
            query: 검색 쿼리
            k: 반환할 문서 수 (기본값: Config.TOP_K_RESULTS)
            filter: 메타데이터 필터

        Returns:
            List[Document]: 검색된 문서 리스트
        """
        if self.vectorstore is None:
            raise ValueError("벡터 스토어가 초기화되지 않았습니다.")

        k = k or Config.TOP_K_RESULTS

        try:
            results = self.vectorstore.similarity_search(
                query=query,
                k=k,
                filter=filter,
            )
            return results

        except Exception as e:
            print_colored(f"검색 실패: {e}", "red")
            raise

    def similarity_search_with_score(
        self,
        query: str,
        k: int = None,
        filter: Optional[dict] = None,
    ) -> List[tuple[Document, float]]:
        """
        유사도 검색 (스코어 포함)

        Args:
            query: 검색 쿼리
            k: 반환할 문서 수 (기본값: Config.TOP_K_RESULTS)
            filter: 메타데이터 필터

        Returns:
            List[tuple[Document, float]]: (문서, 유사도 스코어) 튜플 리스트
        """
        if self.vectorstore is None:
            raise ValueError("벡터 스토어가 초기화되지 않았습니다.")

        k = k or Config.TOP_K_RESULTS

        try:
            results = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k,
                filter=filter,
            )
            return results

        except Exception as e:
            print_colored(f"검색 실패: {e}", "red")
            raise

    def max_marginal_relevance_search(
        self,
        query: str,
        k: int = None,
        fetch_k: int = None,
        lambda_mult: float = 0.5,
        filter: Optional[dict] = None,
    ) -> List[Document]:
        """
        MMR(Maximal Marginal Relevance) 검색
        관련성과 다양성을 균형있게 고려한 검색

        Args:
            query: 검색 쿼리
            k: 반환할 문서 수 (기본값: Config.TOP_K_RESULTS)
            fetch_k: 초기 검색할 문서 수 (기본값: k * 2)
            lambda_mult: 다양성 가중치 (0~1, 기본값: 0.5)
                       - 1에 가까울수록 관련성 중시
                       - 0에 가까울수록 다양성 중시
            filter: 메타데이터 필터

        Returns:
            List[Document]: 검색된 문서 리스트
        """
        if self.vectorstore is None:
            raise ValueError("벡터 스토어가 초기화되지 않았습니다.")

        k = k or Config.TOP_K_RESULTS
        fetch_k = fetch_k or (k * 2)

        try:
            results = self.vectorstore.max_marginal_relevance_search(
                query=query,
                k=k,
                fetch_k=fetch_k,
                lambda_mult=lambda_mult,
                filter=filter,
            )
            return results

        except Exception as e:
            print_colored(f"MMR 검색 실패: {e}", "red")
            raise

    def get_retriever(
        self,
        search_type: str = "similarity",
        search_kwargs: Optional[dict] = None
    ):
        """
        Retriever 객체 반환

        Args:
            search_type: 검색 타입 ("similarity" 또는 "mmr")
            search_kwargs: 검색 파라미터
                         - similarity: {"k": 5}
                         - mmr: {"k": 5, "fetch_k": 10, "lambda_mult": 0.5}

        Returns:
            VectorStoreRetriever: Retriever 객체
        """
        if self.vectorstore is None:
            raise ValueError("벡터 스토어가 초기화되지 않았습니다.")

        if search_kwargs is None:
            search_kwargs = {"k": Config.TOP_K_RESULTS}

        return self.vectorstore.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs
        )

    def delete_collection(self) -> None:
        """컬렉션 삭제"""
        if self.vectorstore is not None:
            try:
                self.vectorstore.delete_collection()
                self.vectorstore = None
                print_colored(f"컬렉션 '{self.collection_name}' 삭제 완료", "green")
            except Exception as e:
                print_colored(f"컬렉션 삭제 실패: {e}", "red")
                raise

    def get_statistics(self) -> dict:
        """
        벡터 스토어 통계 정보 반환

        Returns:
            dict: 통계 정보
        """
        if self.vectorstore is None:
            return {
                "total_documents": 0,
                "collection_name": self.collection_name,
                "persist_directory": str(self.persist_directory),
            }

        try:
            doc_count = self.vectorstore._collection.count()

            return {
                "total_documents": doc_count,
                "collection_name": self.collection_name,
                "persist_directory": str(self.persist_directory),
                "embedding_model": self.embedding_model_name,
            }
        except Exception as e:
            print_colored(f"통계 정보 조회 실패: {e}", "red")
            return {
                "total_documents": 0,
                "collection_name": self.collection_name,
                "persist_directory": str(self.persist_directory),
                "error": str(e),
            }

    def display_statistics(self) -> None:
        """벡터 스토어 통계 정보 출력"""
        stats = self.get_statistics()

        print_separator()
        print_colored("벡터 스토어 통계", "cyan", bold=True)
        print(f"컬렉션 이름: {stats['collection_name']}")
        print(f"저장 경로: {stats['persist_directory']}")
        print(f"총 문서 수: {stats['total_documents']:,}개")
        if 'embedding_model' in stats:
            print(f"임베딩 모델: {stats['embedding_model']}")
        if 'error' in stats:
            print_colored(f"오류: {stats['error']}", "red")
        print_separator()


if __name__ == "__main__":
    # 간단한 테스트
    from src.document_loader import DocumentLoader

    print_colored("VectorStoreManager 모듈 테스트", "magenta", bold=True)

    # 문서 로더로 샘플 문서 로드
    loader = DocumentLoader()
    documents = loader.load_and_split(Config.MARKDOWN_DIR, is_directory=True)

    if documents:
        # 벡터 스토어 생성
        manager = VectorStoreManager()
        manager.create_vectorstore(documents)
        manager.display_statistics()

        # 검색 테스트
        print_colored("\n검색 테스트: 'RAG'", "cyan", bold=True)
        results = manager.similarity_search("RAG", k=3)

        for i, doc in enumerate(results, 1):
            print(f"\n[{i}] {doc.metadata.get('source', 'Unknown')}")
            print(f"내용: {doc.page_content[:200]}...")
    else:
        print_colored("테스트할 문서가 없습니다.", "yellow")
