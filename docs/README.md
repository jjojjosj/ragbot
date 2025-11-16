# RAG Bot 문서

RAG Bot 프로젝트의 모든 기술 문서를 한곳에 모았습니다.

## 📚 문서 목록

### [API 레퍼런스](API.md)
전체 API 문서 - 모든 모듈, 클래스, 함수에 대한 상세한 레퍼런스

**포함 내용**:
- Config 모듈 API
- DocumentLoader 모듈 API
- VectorStoreManager 모듈 API
- RAGAgent 모듈 API
- RAGBotApp 모듈 API
- Utils 모듈 API
- 사용 예시 및 에러 처리 가이드

### [아키텍처 문서](ARCHITECTURE.md)
시스템 아키텍처 및 설계 문서

**포함 내용**:
- 전체 시스템 아키텍처 다이어그램
- 컴포넌트별 상세 설명
- 데이터 플로우 (초기화, 질의응답, 검색)
- Multi-Query Retrieval 아키텍처
- 기술 스택 및 성능 최적화
- 확장성 및 보안 고려사항
- 테스트 전략

### [커버리지 리포트](COVERAGE.md)
코드 커버리지 분석 및 개선 방안

**포함 내용**:
- 전체 커버리지 요약 (71%)
- 모듈별 커버리지 분석
- 누락된 라인 상세 분석
- 커버리지 개선 우선순위
- 테스트 실행 방법
- 커버리지 목표 및 로드맵

## 🚀 빠른 시작

RAG Bot을 처음 사용한다면 [메인 README](../README.md)를 먼저 읽어보세요.

## 📖 추가 문서

- **[개발 진행 상황](../progress.md)**: Phase별 상세한 개발 기록
- **[테스트 가이드](../tests/README.md)**: 테스트 작성 및 실행 가이드

## 🔍 문서 찾기

### 모듈별 API 찾기

| 모듈 | 설명 | API 링크 |
|------|------|----------|
| Config | 환경 설정 관리 | [API.md#config-모듈](API.md#config-모듈) |
| DocumentLoader | 문서 로딩 및 청킹 | [API.md#documentloader-모듈](API.md#documentloader-모듈) |
| VectorStoreManager | 벡터 DB 관리 | [API.md#vectorstoremanager-모듈](API.md#vectorstoremanager-모듈) |
| RAGAgent | RAG 질의응답 엔진 | [API.md#ragagent-모듈](API.md#ragagent-모듈) |
| RAGBotApp | CLI 애플리케이션 | [API.md#ragbotapp-모듈](API.md#ragbotapp-모듈) |
| Utils | 유틸리티 함수 | [API.md#utils-모듈](API.md#utils-모듈) |

### 주제별 아키텍처 찾기

| 주제 | 링크 |
|------|------|
| 전체 시스템 구조 | [ARCHITECTURE.md#전체-아키텍처](ARCHITECTURE.md#전체-아키텍처) |
| 데이터 플로우 | [ARCHITECTURE.md#데이터-플로우](ARCHITECTURE.md#데이터-플로우) |
| Multi-Query Retrieval | [ARCHITECTURE.md#multi-query-retrieval-아키텍처](ARCHITECTURE.md#multi-query-retrieval-아키텍처) |
| 성능 최적화 | [ARCHITECTURE.md#성능-최적화](ARCHITECTURE.md#성능-최적화) |
| 테스트 전략 | [ARCHITECTURE.md#테스트-전략](ARCHITECTURE.md#테스트-전략) |
| 코드 커버리지 | [COVERAGE.md](COVERAGE.md) |

## 💡 자주 찾는 예제

### 기본 사용 예제

```python
from src.document_loader import DocumentLoader
from src.vectorstore import VectorStoreManager
from src.agent import RAGAgent

# 문서 로드 및 벡터 스토어 생성
loader = DocumentLoader()
docs = loader.load_and_split("data/markdown", is_directory=True)

manager = VectorStoreManager()
manager.create_vectorstore(docs)

# RAG 에이전트 사용
agent = RAGAgent(vectorstore_manager=manager)
answer = agent.ask("RAG란 무엇인가요?")
```

자세한 예제는 [API.md#사용-예시](API.md#사용-예시)를 참조하세요.

## 🤝 기여하기

문서 개선 제안이나 오타 수정은 언제나 환영합니다!

1. 이슈 등록 또는 Pull Request 생성
2. 명확하고 간결한 설명 작성
3. 코드 예제 포함 (선택사항)

## 📝 변경 이력

주요 문서 업데이트:

- **2025-11**: API 문서 및 아키텍처 문서 최초 작성
- **2025-11**: Multi-Query Retrieval 아키텍처 추가
- **2025-11**: 129개 테스트 통과 기록

## 📞 문의

- GitHub Issues: 버그 리포트 및 기능 요청
- 프로젝트 README: 전반적인 사용 가이드
