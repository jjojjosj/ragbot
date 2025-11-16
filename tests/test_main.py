#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Tests for main.py RAGBotApp

이 모듈은 RAGBotApp 애플리케이션의 테스트를 포함합니다.
초기화, CLI 명령어 처리, 질의응답, 통합 시나리오를 테스트합니다.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import sys
from datetime import datetime

# 프로젝트 루트를 경로에 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import RAGBotApp
from src.agent import RAGAgent
from src.vectorstore import VectorStoreManager
from src.document_loader import DocumentLoader


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def mock_vectorstore_manager():
    """VectorStoreManager 모킹"""
    manager = Mock(spec=VectorStoreManager)
    manager.vectorstore = Mock()
    manager.load_vectorstore.return_value = True
    manager.get_statistics.return_value = {
        'total_documents': 100,
        'collection_name': 'test_collection'
    }
    return manager


@pytest.fixture
def mock_agent():
    """RAGAgent 모킹"""
    agent = Mock(spec=RAGAgent)
    agent.use_memory = True
    agent.get_history.return_value = []
    agent.ask.return_value = "Test answer"
    agent.ask_stream.return_value = iter(["Test ", "answer"])
    agent.get_relevant_documents.return_value = []
    return agent


@pytest.fixture
def mock_document_loader():
    """DocumentLoader 모킹"""
    loader = Mock(spec=DocumentLoader)
    loader.load_and_split.return_value = [Mock(page_content="test", metadata={"source": "test.md"})]
    return loader


@pytest.fixture
def app_with_mocks(mock_vectorstore_manager, mock_agent, mock_document_loader):
    """모킹된 컴포넌트를 가진 RAGBotApp 인스턴스"""
    with patch('main.VectorStoreManager', return_value=mock_vectorstore_manager), \
         patch('main.DocumentLoader', return_value=mock_document_loader), \
         patch('main.RAGAgent', return_value=mock_agent), \
         patch('main.Config.validate'):

        app = RAGBotApp(auto_build=False, auto_load=True, use_memory=True)
        app.vectorstore_manager = mock_vectorstore_manager
        app.agent = mock_agent
        app.document_loader = mock_document_loader

        return app


# ============================================================================
# Test RAGBotApp Initialization
# ============================================================================

class TestRAGBotAppInit:
    """RAGBotApp 초기화 테스트"""

    @pytest.mark.unit
    def test_init_default_parameters(self):
        """기본 파라미터로 초기화 테스트"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.RAGAgent'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp()

            assert app.auto_build is True
            assert app.auto_load is True
            assert app.use_memory is True
            assert app.search_type == "similarity"
            assert app.stats["total_questions"] == 0
            assert app.stats["total_searches"] == 0
            assert isinstance(app.stats["session_start"], datetime)

    @pytest.mark.unit
    def test_init_custom_parameters(self):
        """커스텀 파라미터로 초기화 테스트"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.RAGAgent'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp(
                auto_build=False,
                auto_load=False,
                use_memory=False,
                search_type="mmr"
            )

            assert app.auto_build is False
            assert app.auto_load is False
            assert app.use_memory is False
            assert app.search_type == "mmr"

    @pytest.mark.unit
    def test_init_calls_validate(self):
        """초기화 시 Config.validate() 호출 확인"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.RAGAgent'), \
             patch('main.Config.validate') as mock_validate, \
             patch.object(RAGBotApp, '_initialize'):

            RAGBotApp()

            mock_validate.assert_called_once()

    @pytest.mark.unit
    def test_init_with_invalid_config(self):
        """잘못된 설정으로 초기화 시 에러 발생"""
        with patch('main.Config.validate', side_effect=ValueError("Invalid config")):

            with pytest.raises(ValueError, match="Invalid config"):
                RAGBotApp()


# ============================================================================
# Test Question Answering
# ============================================================================

class TestQuestionAnswering:
    """질의응답 기능 테스트"""

    @pytest.mark.unit
    def test_ask_non_streaming(self, app_with_mocks):
        """비스트리밍 질의응답 테스트"""
        answer = app_with_mocks.ask("What is RAG?", streaming=False)

        assert answer == "Test answer"
        assert app_with_mocks.stats["total_questions"] == 1
        app_with_mocks.agent.ask.assert_called_once_with("What is RAG?")

    @pytest.mark.unit
    def test_ask_streaming(self, app_with_mocks):
        """스트리밍 질의응답 테스트"""
        with patch('builtins.print'):  # print 출력 억제
            answer = app_with_mocks.ask("What is RAG?", streaming=True)

        assert "Test answer" in answer
        assert app_with_mocks.stats["total_questions"] == 1
        app_with_mocks.agent.ask_stream.assert_called_once_with("What is RAG?")

    @pytest.mark.unit
    def test_ask_without_agent(self):
        """에이전트 없이 질문 시 에러 처리"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp()
            app.agent = None

            answer = app.ask("test question")

            assert answer == ""

    @pytest.mark.unit
    def test_ask_with_exception(self, app_with_mocks):
        """질문 처리 중 예외 발생 테스트"""
        app_with_mocks.agent.ask.side_effect = Exception("Test error")

        answer = app_with_mocks.ask("test", streaming=False)

        assert answer == ""


# ============================================================================
# Test Search Functionality
# ============================================================================

class TestSearchFunctionality:
    """문서 검색 기능 테스트"""

    @pytest.mark.unit
    def test_search_with_results(self, app_with_mocks):
        """검색 결과가 있는 경우 테스트"""
        mock_doc = Mock()
        mock_doc.page_content = "This is a test document about RAG"
        mock_doc.metadata = {"source": "/path/to/test.md"}

        app_with_mocks.agent.get_relevant_documents.return_value = [mock_doc]

        with patch('builtins.print'):  # print 출력 억제
            app_with_mocks.search("RAG", k=5)

        assert app_with_mocks.stats["total_searches"] == 1
        app_with_mocks.agent.get_relevant_documents.assert_called_once_with("RAG")

    @pytest.mark.unit
    def test_search_no_results(self, app_with_mocks):
        """검색 결과가 없는 경우 테스트"""
        app_with_mocks.agent.get_relevant_documents.return_value = []

        with patch('builtins.print'):
            app_with_mocks.search("nonexistent")

        assert app_with_mocks.stats["total_searches"] == 1

    @pytest.mark.unit
    def test_search_without_agent(self):
        """에이전트 없이 검색 시 에러 처리"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp()
            app.agent = None

            with patch('builtins.print'):
                app.search("test")

            assert app.stats["total_searches"] == 0

    @pytest.mark.unit
    def test_search_with_exception(self, app_with_mocks):
        """검색 중 예외 발생 테스트"""
        app_with_mocks.agent.get_relevant_documents.side_effect = Exception("Search error")

        with patch('builtins.print'):
            app_with_mocks.search("test")


# ============================================================================
# Test CLI Commands
# ============================================================================

class TestCLICommands:
    """CLI 명령어 처리 테스트"""

    @pytest.mark.unit
    def test_handle_help_command(self, app_with_mocks):
        """/help 명령어 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/help")

        # 에러 없이 실행되면 성공

    @pytest.mark.unit
    def test_handle_stats_command(self, app_with_mocks):
        """/stats 명령어 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/stats")

        app_with_mocks.vectorstore_manager.get_statistics.assert_called_once()

    @pytest.mark.unit
    def test_handle_clear_command(self, app_with_mocks):
        """/clear 명령어 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/clear")

        app_with_mocks.agent.clear_history.assert_called_once()

    @pytest.mark.unit
    def test_handle_history_command(self, app_with_mocks):
        """/history 명령어 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/history")

        app_with_mocks.agent.display_history.assert_called_once()

    @pytest.mark.unit
    def test_handle_search_command_with_query(self, app_with_mocks):
        """/search 명령어 (쿼리 포함) 테스트"""
        app_with_mocks.agent.get_relevant_documents.return_value = []

        with patch('builtins.print'):
            app_with_mocks._handle_command("/search test query")

        app_with_mocks.agent.get_relevant_documents.assert_called_once_with("test query")

    @pytest.mark.unit
    def test_handle_search_command_without_query(self, app_with_mocks):
        """/search 명령어 (쿼리 없음) 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/search")

        # 사용법 출력만 하고 검색 안함
        app_with_mocks.agent.get_relevant_documents.assert_not_called()

    @pytest.mark.unit
    def test_handle_memory_command_toggle(self, app_with_mocks):
        """/memory 명령어 토글 테스트"""
        initial_memory = app_with_mocks.agent.use_memory

        with patch('builtins.print'):
            app_with_mocks._handle_command("/memory")

        assert app_with_mocks.agent.use_memory != initial_memory

    @pytest.mark.unit
    def test_handle_search_type_command_valid(self, app_with_mocks):
        """/search-type 명령어 (유효한 타입) 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/search-type mmr")

        app_with_mocks.agent.update_retriever.assert_called_once_with(search_type="mmr")
        assert app_with_mocks.search_type == "mmr"

    @pytest.mark.unit
    def test_handle_search_type_command_invalid(self, app_with_mocks):
        """/search-type 명령어 (잘못된 타입) 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/search-type invalid")

        app_with_mocks.agent.update_retriever.assert_not_called()

    @pytest.mark.unit
    def test_handle_search_type_command_without_arg(self, app_with_mocks):
        """/search-type 명령어 (인자 없음) 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/search-type")

        # 사용법 출력만
        app_with_mocks.agent.update_retriever.assert_not_called()

    @pytest.mark.unit
    def test_handle_unknown_command(self, app_with_mocks):
        """알 수 없는 명령어 테스트"""
        with patch('builtins.print'):
            app_with_mocks._handle_command("/unknown")

        # 에러 메시지만 출력

    @pytest.mark.unit
    def test_handle_quit_command(self, app_with_mocks):
        """/quit 명령어 테스트"""
        with pytest.raises(SystemExit) as exc_info:
            app_with_mocks._handle_command("/quit")

        assert exc_info.value.code == 0


# ============================================================================
# Test History and Memory
# ============================================================================

class TestHistoryAndMemory:
    """대화 히스토리 및 메모리 관리 테스트"""

    @pytest.mark.unit
    def test_clear_history(self, app_with_mocks):
        """히스토리 초기화 테스트"""
        app_with_mocks.clear_history()

        app_with_mocks.agent.clear_history.assert_called_once()

    @pytest.mark.unit
    def test_show_history(self, app_with_mocks):
        """히스토리 표시 테스트"""
        app_with_mocks.show_history()

        app_with_mocks.agent.display_history.assert_called_once()

    @pytest.mark.unit
    def test_clear_history_without_agent(self):
        """에이전트 없이 히스토리 초기화 시 에러 처리"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp()
            app.agent = None

            with patch('builtins.print'):
                app.clear_history()

    @pytest.mark.unit
    def test_show_history_without_agent(self):
        """에이전트 없이 히스토리 표시 시 에러 처리"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp()
            app.agent = None

            with patch('builtins.print'):
                app.show_history()


# ============================================================================
# Test Statistics
# ============================================================================

class TestStatistics:
    """통계 기능 테스트"""

    @pytest.mark.unit
    def test_show_stats(self, app_with_mocks):
        """통계 정보 표시 테스트"""
        app_with_mocks.stats["total_questions"] = 5
        app_with_mocks.stats["total_searches"] = 3

        with patch('builtins.print'):
            app_with_mocks.show_stats()

        app_with_mocks.vectorstore_manager.get_statistics.assert_called_once()
        app_with_mocks.agent.get_history.assert_called_once()

    @pytest.mark.unit
    def test_stats_tracking_questions(self, app_with_mocks):
        """질문 통계 추적 테스트"""
        initial_count = app_with_mocks.stats["total_questions"]

        app_with_mocks.ask("test1", streaming=False)
        app_with_mocks.ask("test2", streaming=False)

        assert app_with_mocks.stats["total_questions"] == initial_count + 2

    @pytest.mark.unit
    def test_stats_tracking_searches(self, app_with_mocks):
        """검색 통계 추적 테스트"""
        app_with_mocks.agent.get_relevant_documents.return_value = []
        initial_count = app_with_mocks.stats["total_searches"]

        with patch('builtins.print'):
            app_with_mocks.search("test1")
            app_with_mocks.search("test2")

        assert app_with_mocks.stats["total_searches"] == initial_count + 2


# ============================================================================
# Test Document Reload
# ============================================================================

class TestDocumentReload:
    """문서 재로드 기능 테스트"""

    @pytest.mark.unit
    def test_reload_documents(self, app_with_mocks):
        """문서 재로드 테스트"""
        with patch.object(app_with_mocks, '_build_vectorstore') as mock_build, \
             patch.object(app_with_mocks, '_setup_agent') as mock_setup, \
             patch('builtins.print'):

            app_with_mocks.reload_documents()

            app_with_mocks.vectorstore_manager.delete_collection.assert_called_once()
            mock_build.assert_called_once()
            mock_setup.assert_called_once()

    @pytest.mark.unit
    def test_reload_documents_with_error(self, app_with_mocks):
        """문서 재로드 중 에러 발생 테스트"""
        app_with_mocks.vectorstore_manager.delete_collection.side_effect = Exception("Delete error")

        with patch('builtins.print'):
            app_with_mocks.reload_documents()


# ============================================================================
# Test Search Type Update
# ============================================================================

class TestSearchTypeUpdate:
    """검색 타입 업데이트 테스트"""

    @pytest.mark.unit
    def test_update_search_type_similarity(self, app_with_mocks):
        """검색 타입을 similarity로 변경 테스트"""
        with patch('builtins.print'):
            app_with_mocks.update_search_type("similarity")

        app_with_mocks.agent.update_retriever.assert_called_once_with(search_type="similarity")
        assert app_with_mocks.search_type == "similarity"

    @pytest.mark.unit
    def test_update_search_type_mmr(self, app_with_mocks):
        """검색 타입을 mmr로 변경 테스트"""
        with patch('builtins.print'):
            app_with_mocks.update_search_type("mmr")

        app_with_mocks.agent.update_retriever.assert_called_once_with(search_type="mmr")
        assert app_with_mocks.search_type == "mmr"

    @pytest.mark.unit
    def test_update_search_type_invalid(self, app_with_mocks):
        """잘못된 검색 타입으로 변경 시도 테스트"""
        with patch('builtins.print'):
            app_with_mocks.update_search_type("invalid")

        app_with_mocks.agent.update_retriever.assert_not_called()

    @pytest.mark.unit
    def test_update_search_type_without_agent(self):
        """에이전트 없이 검색 타입 변경 시도"""
        with patch('main.VectorStoreManager'), \
             patch('main.DocumentLoader'), \
             patch('main.Config.validate'), \
             patch.object(RAGBotApp, '_initialize'):

            app = RAGBotApp()
            app.agent = None

            with patch('builtins.print'):
                app.update_search_type("mmr")


# ============================================================================
# Test Integration Scenarios
# ============================================================================

class TestIntegrationScenarios:
    """통합 시나리오 테스트"""

    @pytest.mark.integration
    def test_full_conversation_flow(self, app_with_mocks):
        """전체 대화 플로우 테스트"""
        # 질문 1
        app_with_mocks.ask("What is RAG?", streaming=False)

        # 검색
        app_with_mocks.agent.get_relevant_documents.return_value = []
        with patch('builtins.print'):
            app_with_mocks.search("RAG")

        # 질문 2
        app_with_mocks.ask("How does it work?", streaming=False)

        # 통계 확인
        assert app_with_mocks.stats["total_questions"] == 2
        assert app_with_mocks.stats["total_searches"] == 1

    @pytest.mark.integration
    def test_memory_toggle_flow(self, app_with_mocks):
        """메모리 토글 플로우 테스트"""
        # 메모리 활성화 상태에서 질문
        app_with_mocks.agent.use_memory = True
        app_with_mocks.ask("test1", streaming=False)

        # 메모리 비활성화
        with patch('builtins.print'):
            app_with_mocks._handle_command("/memory")
        assert app_with_mocks.agent.use_memory is False

        # 메모리 다시 활성화
        with patch('builtins.print'):
            app_with_mocks._handle_command("/memory")
        assert app_with_mocks.agent.use_memory is True

    @pytest.mark.integration
    def test_search_type_switching_flow(self, app_with_mocks):
        """검색 타입 전환 플로우 테스트"""
        # similarity로 질문
        app_with_mocks.search_type = "similarity"
        app_with_mocks.ask("test", streaming=False)

        # mmr로 변경
        with patch('builtins.print'):
            app_with_mocks._handle_command("/search-type mmr")
        assert app_with_mocks.search_type == "mmr"

        # mmr로 질문
        app_with_mocks.ask("test2", streaming=False)


# ============================================================================
# Test Command Parsing
# ============================================================================

class TestCommandParsing:
    """명령어 파싱 테스트"""

    @pytest.mark.unit
    def test_command_with_quoted_args(self, app_with_mocks):
        """따옴표로 묶인 인자가 있는 명령어 파싱"""
        app_with_mocks.agent.get_relevant_documents.return_value = []

        with patch('builtins.print'):
            app_with_mocks._handle_command('/search "machine learning RAG"')

        app_with_mocks.agent.get_relevant_documents.assert_called_once_with('machine learning RAG')

    @pytest.mark.unit
    def test_command_with_multiple_args(self, app_with_mocks):
        """여러 인자가 있는 명령어 파싱"""
        app_with_mocks.agent.get_relevant_documents.return_value = []

        with patch('builtins.print'):
            app_with_mocks._handle_command('/search test multiple args')

        app_with_mocks.agent.get_relevant_documents.assert_called_once_with('test multiple args')
