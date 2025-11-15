# -*- coding: utf-8 -*-
"""
RAGBotApp - 대화형 CLI 챗봇 애플리케이션
검색 증강 생성(RAG) 기반 챗봇으로 대화형 CLI 인터페이스를 제공합니다.
메모리, 검색, 문서 관리 기능을 갖춘 질의응답 시스템입니다.
"""

import sys
import os
from pathlib import Path
from typing import Optional, List
from datetime import datetime
import shlex

# 프로젝트 루트를 Python 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))

# Windows 콘솔 인코딩 수정
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        # Python < 3.7
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from config import Config
from src.agent import RAGAgent
from src.vectorstore import VectorStoreManager
from src.document_loader import DocumentLoader
from src.utils import print_colored, print_separator, print_header, truncate_text


class RAGBotApp:
    """RAG Bot 애플리케이션 - 대화형 CLI 챗봇을 위한 메인 애플리케이션 클래스"""

    def __init__(
        self,
        auto_build: bool = True,
        auto_load: bool = True,
        use_memory: bool = True,
        search_type: str = "similarity",
    ):
        """
        RAGBotApp 초기화

        Args:
            auto_build: 벡터 스토어가 없을 경우 자동으로 생성
            auto_load: 기존 벡터 스토어가 있을 경우 자동으로 로드
            use_memory: 대화 메모리/히스토리 활성화
            search_type: 검색 알고리즘 ("similarity" 또는 "mmr")
        """
        self.auto_build = auto_build
        self.auto_load = auto_load
        self.use_memory = use_memory
        self.search_type = search_type

        # 통계 정보
        self.stats = {
            "total_questions": 0,
            "total_searches": 0,
            "session_start": datetime.now(),
        }

        # 컴포넌트 초기화
        self.vectorstore_manager: Optional[VectorStoreManager] = None
        self.agent: Optional[RAGAgent] = None
        self.document_loader: Optional[DocumentLoader] = None

        # 설정 검증
        try:
            Config.validate()
        except ValueError as e:
            print_colored(f"Configuration Error: {e}", "red")
            raise

        # 애플리케이션 초기화
        self._initialize()

    def _initialize(self):
        """벡터 스토어와 에이전트 초기화"""
        print_header("RAGBot Application - Initialization", "magenta")

        try:
            # 컴포넌트 초기화
            self.document_loader = DocumentLoader()
            self.vectorstore_manager = VectorStoreManager()

            # 기존 벡터 스토어 로드 시도
            if self.auto_load:
                print_colored("Attempting to load existing vectorstore...", "cyan")
                if self.vectorstore_manager.load_vectorstore():
                    self._setup_agent()
                    return

            # 벡터 스토어가 없으면 자동 생성
            if self.auto_build:
                print_colored(
                    "No vectorstore found. Building from documents...", "yellow"
                )
                self._build_vectorstore()
                self._setup_agent()
            else:
                print_colored(
                    "Warning: No vectorstore found and auto_build is disabled.",
                    "yellow",
                )
                print_colored(
                    "Use /reload to load documents and build vectorstore.", "yellow"
                )

        except Exception as e:
            print_colored(f"Initialization Error: {e}", "red")
            raise

    def _build_vectorstore(self):
        """문서로부터 벡터 스토어 생성"""
        try:
            all_documents = []

            # 마크다운 문서 로드
            print_colored("Loading markdown documents...", "cyan")
            markdown_docs = self.document_loader.load_and_split(
                Config.MARKDOWN_DIR, is_directory=True
            )
            if markdown_docs:
                all_documents.extend(markdown_docs)
                print_colored(f"Loaded {len(markdown_docs)} markdown documents", "green")
            else:
                print_colored("No markdown documents found", "yellow")

            # PDF 문서 로드
            print_colored("Loading PDF documents...", "cyan")
            pdf_docs = self.document_loader.load_and_split(
                Config.PDF_DIR, is_directory=True
            )
            if pdf_docs:
                all_documents.extend(pdf_docs)
                print_colored(f"Loaded {len(pdf_docs)} PDF documents", "green")
            else:
                print_colored("No PDF documents found", "yellow")

            if not all_documents:
                print_colored(
                    "No documents found in markdown or PDF directories. "
                    "Please add documents to continue.",
                    "yellow",
                )
                return

            # 벡터 스토어 생성
            print_colored(f"Creating vectorstore with {len(all_documents)} total documents...", "cyan")
            self.vectorstore_manager.create_vectorstore(all_documents)
            print_colored("Vectorstore created successfully!", "green")

        except Exception as e:
            print_colored(f"Error building vectorstore: {e}", "red")
            raise

    def _setup_agent(self):
        """벡터 스토어를 사용하여 RAG 에이전트 설정"""
        if self.vectorstore_manager.vectorstore is None:
            raise ValueError("Vectorstore not initialized")

        self.agent = RAGAgent(
            vectorstore_manager=self.vectorstore_manager,
            search_type=self.search_type,
            use_memory=self.use_memory,
        )
        print_colored("RAG Agent initialized successfully!", "green")

    def ask(self, question: str, streaming: bool = True) -> str:
        """
        질문하고 답변 받기

        Args:
            question: 질문 내용
            streaming: 스트리밍 응답 사용 여부

        Returns:
            str: 에이전트로부터의 답변
        """
        if self.agent is None:
            print_colored("Error: Agent not initialized. Please reload documents.", "red")
            return ""

        self.stats["total_questions"] += 1

        try:
            print_colored("Searching documents... 🔍", "cyan")

            if streaming:
                answer = ""
                for chunk in self.agent.ask_stream(question):
                    print(chunk, end="", flush=True)
                    answer += chunk
                print()  # 스트리밍 후 줄바꿈
                return answer
            else:
                answer = self.agent.ask(question)
                print(f"\n{answer}")
                return answer

        except Exception as e:
            print_colored(f"Error: {e}", "red")
            return ""

    def search(self, query: str, k: int = 5):
        """
        답변 생성 없이 문서만 검색

        Args:
            query: 검색 쿼리
            k: 반환할 문서 수
        """
        if self.agent is None:
            print_colored("Error: Agent not initialized.", "red")
            return

        self.stats["total_searches"] += 1

        try:
            docs = self.agent.get_relevant_documents(query)
            if not docs:
                print_colored("No documents found.", "yellow")
                return

            print_separator()
            print_colored(f"Found {len(docs)} relevant documents:", "cyan", bold=True)
            print_separator()

            for i, doc in enumerate(docs, 1):
                source = doc.metadata.get("source", "Unknown")
                source_name = Path(source).name if source != "Unknown" else source
                content_preview = truncate_text(doc.page_content, max_length=150)

                print_colored(f"\n[{i}] {source_name}", "blue", bold=True)
                print(f"    {content_preview}")

            print_separator()

        except Exception as e:
            print_colored(f"Search Error: {e}", "red")

    def clear_history(self):
        """대화 히스토리 초기화"""
        if self.agent is None:
            print_colored("Error: Agent not initialized.", "red")
            return

        self.agent.clear_history()

    def show_history(self):
        """대화 히스토리 표시"""
        if self.agent is None:
            print_colored("Error: Agent not initialized.", "red")
            return

        self.agent.display_history()

    def show_stats(self):
        """애플리케이션 통계 정보 표시"""
        print_separator()
        print_colored("Statistics", "cyan", bold=True)
        print_separator()

        print(f"Session Start: {self.stats['session_start'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(
            f"Session Duration: "
            f"{(datetime.now() - self.stats['session_start']).seconds // 60} minutes"
        )
        print(f"Total Questions: {self.stats['total_questions']}")
        print(f"Total Searches: {self.stats['total_searches']}")

        if self.vectorstore_manager:
            vectorstore_stats = self.vectorstore_manager.get_statistics()
            print(f"Documents in Vectorstore: {vectorstore_stats.get('total_documents', 0):,}")

        if self.agent:
            history = self.agent.get_history()
            print(f"Conversation Turns: {len(history) // 2}")

        print_separator()

    def reload_documents(self):
        """문서를 다시 로드하고 벡터 스토어 재구성"""
        try:
            print_colored("Reloading documents...", "cyan")

            # 벡터 스토어 초기화
            if self.vectorstore_manager.vectorstore is not None:
                self.vectorstore_manager.delete_collection()

            # 재구성
            self._build_vectorstore()
            self._setup_agent()

            print_colored("Documents reloaded successfully! ✅", "green")

        except Exception as e:
            print_colored(f"Error reloading documents: {e}", "red")

    def update_search_type(self, search_type: str):
        """
        검색 타입 업데이트 (similarity 또는 mmr)

        Args:
            search_type: "similarity" 또는 "mmr"
        """
        if search_type not in ["similarity", "mmr"]:
            print_colored(
                f"Invalid search type. Use 'similarity' or 'mmr'.", "red"
            )
            return

        if self.agent is None:
            print_colored("Error: Agent not initialized.", "red")
            return

        self.agent.update_retriever(search_type=search_type)
        self.search_type = search_type
        print_colored(f"Search type updated to: {search_type} ✅", "green")

    def display_help(self):
        """사용 가능한 명령어 도움말 표시"""
        print_separator()
        print_colored("RAGBot - Interactive Help", "cyan", bold=True)
        print_separator()

        help_text = """
Commands:
  /help       - Show this help message
  /quit       - Exit the application
  /clear      - Clear conversation history
  /history    - Show conversation history
  /stats      - Display statistics
  /reload     - Reload documents and rebuild vectorstore
  /search     - Search documents (usage: /search <query>)
  /memory     - Toggle conversation memory
  /search-type - Change search type (usage: /search-type <similarity|mmr>)

Regular Input:
  - Type any question to ask the RAGBot
  - Use Ctrl+C to interrupt ongoing responses

Examples:
  /search machine learning
  /search-type mmr
  /stats

Tips:
  - Enable memory to maintain context across multiple questions
  - Use /reload when you add new documents to the data directory
  - Search before asking for refined results
        """
        print(help_text)
        print_separator()

    def run(self):
        """대화형 CLI 루프 실행"""
        print_header("RAGBot - Interactive Chatbot", "magenta")
        print_colored(
            "Welcome to RAGBot! Type '/help' for available commands. 🤖", "green"
        )
        print()

        try:
            while True:
                try:
                    # 사용자 입력 받기
                    print_colored("You: ", "blue", bold=True, end="")
                    user_input = input().strip()

                    if not user_input:
                        continue

                    # 명령어 처리
                    if user_input.startswith("/"):
                        self._handle_command(user_input)
                    else:
                        # 일반 질문
                        print_colored("RAGBot: ", "green", bold=True)
                        self.ask(user_input, streaming=True)
                        print()

                except KeyboardInterrupt:
                    print_colored("\n\nInterrupted by user.", "yellow")
                    print()

        except EOFError:
            print()
            self._handle_quit()

    def _handle_command(self, command_line: str):
        """
        CLI 명령어 처리

        Args:
            command_line: 전체 명령어 라인 입력
        """
        try:
            # 명령어와 인자 파싱
            parts = shlex.split(command_line)
            command = parts[0].lower()
            args = parts[1:] if len(parts) > 1 else []

            # 적절한 핸들러로 라우팅
            if command == "/help":
                self.display_help()

            elif command == "/quit":
                self._handle_quit()

            elif command == "/clear":
                self.clear_history()
                print_colored("Conversation history cleared. ✅", "green")

            elif command == "/history":
                self.show_history()

            elif command == "/stats":
                self.show_stats()

            elif command == "/reload":
                self.reload_documents()

            elif command == "/search":
                if not args:
                    print_colored(
                        "Usage: /search <query>", "yellow"
                    )
                else:
                    query = " ".join(args)
                    self.search(query)

            elif command == "/search-type":
                if not args:
                    print_colored(
                        "Usage: /search-type <similarity|mmr>", "yellow"
                    )
                else:
                    self.update_search_type(args[0])

            elif command == "/memory":
                if self.agent:
                    self.agent.use_memory = not self.agent.use_memory
                    status = "enabled" if self.agent.use_memory else "disabled"
                    print_colored(f"Memory {status}. ✅", "green")
                else:
                    print_colored("Error: Agent not initialized.", "red")

            else:
                print_colored(f"Unknown command: {command}", "red")
                print_colored("Type '/help' for available commands.", "yellow")

        except Exception as e:
            print_colored(f"Command Error: {e}", "red")

    def _handle_quit(self):
        """종료 명령어 처리"""
        print_separator()
        print_colored("Thank you for using RAGBot! Goodbye! 👋", "green")
        print_separator()
        sys.exit(0)


def main():
    """RAGBot 애플리케이션 메인 진입점"""
    try:
        # 앱 생성 및 실행
        app = RAGBotApp(
            auto_build=True,
            auto_load=True,
            use_memory=True,
            search_type="similarity",
        )

        # 대화형 루프 시작
        app.run()

    except KeyboardInterrupt:
        print_colored("\n\nApplication interrupted by user.", "yellow")
        sys.exit(0)

    except Exception as e:
        print_colored(f"Fatal Error: {e}", "red")
        sys.exit(1)


if __name__ == "__main__":
    main()
