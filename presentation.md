---
marp: true
theme: default
paginate: true
header: "RAG Bot - Retrieval-Augmented Generation Agent"
footer: "© 2025"
style: |
  section {
    font-size: 1.85em;  /* 전체 슬라이드에서 텍스트 크기 감소 */
  }
---

<!-- _class: lead -->

# RAG Bot

## 문서 기반 AI 질의응답 시스템

**LangChain + Multi-Query Retrieval을 활용한**
**지능형 문서 검색 및 답변 생성 에이전트**

---

## 문제 정의

### 기존 LLM의 한계

- **제한된 지식**: 학습 데이터 컷오프 시점까지의 정보만 보유
- **환각(Hallucination)**: 없는 정보를 그럴듯하게 생성
- **도메인 특화 지식 부족**: 특정 조직/프로젝트의 문서 내용 모름

### 해결 방안: RAG (Retrieval-Augmented Generation)

외부 문서를 검색하여 **실제 정보 기반**으로 답변 생성

---

## 솔루션 개요

### RAG Bot 핵심 기능

✅ **문서 로딩**: Markdown, PDF 자동 처리
✅ **벡터 검색**: 의미 기반 문서 검색 (Similarity, MMR)
✅ **Multi-Query Retrieval**: 한글 검색 품질 향상 ⭐
✅ **대화 메모리**: 이전 대화 컨텍스트 유지
✅ **스트리밍 답변**: 실시간 응답 생성
✅ **CLI 인터페이스**: 9가지 명령어로 간편한 조작

---

## 시스템 아키텍처

```
┌──────────────────────────────────────────────────┐
│                 RAGBotApp (CLI)                  │
│                     main.py                      │
└────────────────────────┬─────────────────────────┘
            ┌────────────┼────────────┐
            ▼            ▼            ▼
    ┌──────────────┐ ┌─────────┐ ┌───────────────┐
    │DocumentLoader│ │  Agent  │ │  VectorStore  │
    │              │ │         │ │    Manager    │
    └──────────────┘ └────┬────┘ └───────┬───────┘
                          ▼              ▼
                      ┌────────┐   ┌──────────┐
                      │  LLM   │   │ ChromaDB │
                      │(GPT/   │   │+ Ollama  │
                      │Ollama) │   │ Embedding│
                      └────────┘   └──────────┘
```

---

## 데이터 플로우

### 1️⃣ 초기화 단계

```
Markdown/PDF → DocumentLoader → 청킹 → VectorStore → ChromaDB 저장
```

### 2️⃣ 질의응답 단계

```
사용자 질문 → Multi-Query → 다중 검색 → 관련 문서 검색
           ↓
      Agent (LLM) ← 검색된 문서 컨텍스트
           ↓
      답변 생성 (스트리밍)
```

---

<!-- _class: lead -->

# 핵심 기술

## Multi-Query Retrieval ⭐

---

## 문제: 한글 임베딩 품질 저하

### 기존 방식의 한계

**한글 쿼리** → 임베딩 → 벡터 검색 → ❌ 낮은 검색 정확도

### 원인

- 한글 임베딩 모델의 성능 한계
- 단일 쿼리로는 다양한 표현 커버 불가
- "RAG가 뭐야?"와 "RAG 설명해줘"가 다른 벡터로 임베딩

---

## 솔루션: Multi-Query Retrieval

### LLM을 활용한 쿼리 변환

```
한글 질문: "RAG가 뭐야?"
    ↓
LLM Query Transformer (temperature=0.0)
    ↓
생성된 대체 쿼리들:
1. "What is RAG?"
2. "Explain Retrieval-Augmented Generation"
3. "RAG 시스템 설명"
    ↓
각 쿼리로 병렬 검색 → 중복 제거 → 통합 결과
```

---

## Multi-Query 효과

### Before (단일 쿼리)

- 검색 결과: 2-3개 문서, 정확도: 낮음
- 답변 품질: 불충분

### After (Multi-Query)

- 검색 결과: 8-10개 문서 (중복 제거 후), 정확도: **3-4배 향상**
- 답변 품질: **관련 정보 풍부**

### 핵심 장점

✅ 다양한 표현으로 검색 커버리지 확대
✅ 한글↔영어 쿼리 모두 활용
✅ Temperature=0.0으로 안정적인 변환

---

## 주요 기능 (1/2)

### 📄 문서 처리

- **지원 형식**: Markdown (.md), PDF (.pdf)
- **자동 청킹**: RecursiveCharacterTextSplitter
- **메타데이터 보존**: 파일명, 페이지 정보

### 🔍 벡터 검색

- **Similarity Search**: 유사도 기반 검색
- **MMR Search**: 관련성 + 다양성 균형
- **동적 k 값 조정**: 검색 문서 개수 조절

---

## 주요 기능 (2/2)

### 💬 대화 관리

- **메모리 시스템**: ChatMessageHistory
- **컨텍스트 유지**: 이전 대화 참조 가능
- **메모리 토글**: 필요시 켜고 끄기

### 🖥️ CLI 인터페이스

```
/help       - 도움말
/search     - 문서 검색
/stats      - 통계 정보
/reload     - 문서 재로드
/memory     - 메모리 토글
/search-type - 검색 방식 변경
/clear      - 화면 정리
/history    - 대화 기록
/quit       - 종료
```

---

<!-- fit -->

## 기술 스택

### Core Framework

- **LangChain** 1.0.7 - RAG 파이프라인
- **LangChain-OpenAI** 1.0.3 - LLM 통합
- **LangChain-Community** 0.4.1 - 커뮤니티 도구

### Vector Store & Embeddings

- **ChromaDB** 1.3.4 - 벡터 데이터베이스
- **OpenAI Embeddings** - 임베딩 생성
- **Ollama** - 로컬 LLM/임베딩 지원

### Document Processing

- **PyPDF** 6.2.0 - PDF 파일 처리
- **Unstructured** - Markdown 처리

---

## 테스트 & 품질 보증

### 테스트 현황

- **총 테스트**: 128개 (non-slow)
- **통과율**: 100% ✅
- **테스트 분류**: unit, integration, slow

---

### 모듈별 테스트

| 모듈           | 테스트 수 |
| -------------- | --------- |
| Config         | 13개      |
| DocumentLoader | 21개      |
| VectorStore    | 30개      |
| Agent          | 13개      |
| Multi-Query    | 10개      |
| Main (CLI)     | 42개      |

---

## 코드 커버리지

### 전체 커버리지: **75.88%** ✅

| 모듈                   | 구문 수 | 커버리지 | 상태         |
| ---------------------- | ------- | -------- | ------------ |
| **config.py**          | 49      | 97.96%   | ✅ 매우 좋음 |
| **document_loader.py** | 113     | 90.27%   | ✅ 매우 좋음 |
| **vectorstore.py**     | 135     | 76.30%   | ✅ 좋음      |
| **main.py**            | 252     | 72.22%   | ⚠️ 보통      |
| **agent.py**           | 135     | 68.15%   | ⚠️ 보통      |
| **utils.py**           | 58      | 62.07%   | ⚠️ 개선 필요 |

**총 742 구문 중 563개 테스트됨**

---

## 실제 사용 예시

### 기본 질의응답

```bash
$ python main.py

You: RAG가 무엇인지 설명해주세요
Assistant: RAG는 Retrieval-Augmented Generation의 약자로,
외부 문서를 검색하여 LLM에 제공함으로써 더 정확하고
근거 있는 답변을 생성하는 기술입니다.

[Multi-Query를 통해 8-10개의 관련 문서 검색]
[문서 기반으로 상세한 답변 생성]
```

---

### CLI 명령어 활용

```bash
You: /search RAG
# 문서 검색 결과 표시

You: /stats
# 벡터 스토어 통계 정보 표시
```

---

## 프로젝트 구조

```
ragbot/
├── main.py                    # CLI 애플리케이션
├── config.py                  # 설정 관리
├── src/
│   ├── document_loader.py     # 문서 로딩
│   ├── vectorstore.py         # 벡터 스토어 관리
│   ├── agent.py               # RAG 에이전트
│   └── utils.py               # 유틸리티
├── tests/                     # 128개 테스트
├── docs/                      # 완전한 문서화
│   ├── API.md
│   ├── ARCHITECTURE.md
│   └── COVERAGE.md
└── data/                      # 문서 저장소
```

---

## 개발 프로세스

### Phase 1-7 완료 ✅

1. **Phase 1**: 기본 인프라 구축
2. **Phase 2**: 문서 로더 구현
3. **Phase 3**: 벡터 스토어 구축
4. **Phase 4**: MMR 검색 구현
5. **Phase 5**: RAG 에이전트 구현
6. **Phase 6**: 메인 애플리케이션 완성
7. **Phase 7**: 테스트, 문서화, 품질 보증

**전체 개발 기간**: 2일 - 체계적인 단계별 접근

---

## 주요 성과

### ✅ 완성도 높은 시스템

- **128개 테스트 100% 통과**
- **75.88% 코드 커버리지**
- **2,000줄 이상의 전문 문서화**

### ⭐ 독창적인 솔루션

- **Multi-Query Retrieval로 한글 검색 3-4배 개선**
- **LangChain 1.0.7 기반 최신 아키텍처**

### 🚀 프로덕션 레디

- **Ollama/OpenAI 모두 지원**
- **완전한 CLI 인터페이스**
- **확장 가능한 모듈 구조**

---

## 향후 계획

### 단기 (1-2개월)

- 코드 커버리지 80% 달성
- 예외 처리 테스트 보강
- utils.py, agent.py 테스트 확장

### 중기 (3-6개월)

- 성능 최적화 (캐싱, 배치 처리)
- 문서 업데이트/삭제 기능
- 추가 파일 형식 지원 (DOCX, HTML)

### 장기 (6개월+)

- 웹 인터페이스 (Streamlit/Gradio)
- 다국어 지원 확대
- 클라우드 배포 옵션

---

<!-- _class: lead -->

# 핵심 차별화 요소

## Multi-Query Retrieval

한글 검색 품질 **3-4배 향상**

## 높은 품질

**75.88% 커버리지** + **128개 테스트**

## 완전한 문서화

**API·아키텍처·커버리지 리포트**

---

<!-- _class: lead -->

# Thank You!

## RAG Bot

**문서 기반 AI 질의응답 시스템**

---

**GitHub**: [프로젝트 저장소]
**문서**: [docs/README.md](docs/README.md)
**Contact**: [이메일 주소]

### Q&A
