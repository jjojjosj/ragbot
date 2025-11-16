# 코드 커버리지 리포트

## 전체 커버리지 요약

| 메트릭 | 값 |
|--------|-----|
| **전체 커버리지** | **75.88%** |
| 총 구문 수 | 742 |
| 테스트된 구문 | 563 |
| 누락된 구문 | 179 |

## 모듈별 커버리지

| 모듈 | 구문 수 | 누락 | 커버리지 | 상태 |
|------|---------|------|----------|------|
| **config.py** | 49 | 1 | **97.96%** | ✅ 매우 좋음 |
| **src/document_loader.py** | 113 | 11 | **90.27%** | ✅ 매우 좋음 |
| **src/vectorstore.py** | 135 | 32 | **76.30%** | ✅ 좋음 |
| **main.py** | 252 | 70 | **72.22%** | ⚠️ 보통 |
| **src/agent.py** | 135 | 43 | **68.15%** | ⚠️ 보통 |
| **src/utils.py** | 58 | 22 | **62.07%** | ⚠️ 개선 필요 |

## 상세 분석

### 1. config.py (97.96% ✅)

**커버리지**: 매우 높음

**누락된 라인**:
- Line 100: `display()` 메서드의 일부

**권장 사항**:
- `display()` 메서드 테스트 추가로 100% 달성 가능

### 2. src/document_loader.py (90.27% ✅)

**커버리지**: 매우 좋음

**누락된 라인**:
- Lines 81-83: PDF 로딩 예외 처리
- Lines 115-117: 파일 타입 감지 예외 처리
- Lines 183-185: 디렉토리 로딩 예외 처리
- Lines 237-238: 통계 계산 엣지 케이스
- Lines 294-306: `display_statistics()` 메서드

**권장 사항**:
- 예외 처리 경로 테스트 추가
- `display_statistics()` 메서드 호출 테스트 추가

### 3. src/vectorstore.py (76.30% ✅)

**커버리지**: 좋음

**누락된 라인**:
- Lines 90-91, 107-112, 116-118: 초기화 및 설정 예외 처리
- Lines 148-150, 176, 182-186: 벡터 스토어 생성 예외 처리
- Lines 218-220, 240, 252-254: 검색 관련 예외 처리
- Lines 296-298, 335-337, 362-364, 383: 관리 기능 예외 처리

**권장 사항**:
- 예외 처리 및 엣지 케이스 테스트 추가
- 통계 표시 메서드 테스트

### 4. main.py (72.22% ⚠️)

**커버리지**: 보통

**누락된 라인**:
- Lines 23-27: Windows 콘솔 인코딩 (Python < 3.7)
- Lines 99-116: `_initialize()` 메서드의 일부
- Lines 120-160: `_build_vectorstore()` 메서드
- Line 165: Vectorstore 검증 에러 처리
- Lines 363-394: `run()` 메서드 (대화형 루프)
- Line 427: 디렉토리 로딩 예외 처리
- Line 452: 메모리 토글 예외
- Line 459: 명령어 파싱 예외
- Lines 471-489: `_handle_quit()` 및 `main()` 함수
- Line 493: `if __name__ == "__main__"`

**분석**:
- 대화형 루프 (`run()`) 테스트 어려움 → Mock 기반 테스트로 대부분 커버
- `main()` 함수는 실행 진입점으로 테스트 불필요
- 초기화 경로 일부는 통합 테스트에서 커버 가능

**권장 사항**:
- `_build_vectorstore()` 메서드에 대한 직접 테스트 추가
- `run()` 메서드의 입력 처리 부분 Mock 테스트 확장

### 5. src/agent.py (68.15% ⚠️)

**커버리지**: 보통

**누락된 라인**:
- Lines 90-91: 임베딩 초기화 예외 처리
- Lines 107-112: 벡터스토어 생성 엣지 케이스
- Lines 116-118: 벡터스토어 로딩 실패
- Lines 148-150: 문서 추가 예외
- Line 176: 유사도 검색 예외
- Lines 182-186: 유사도 검색 (score 포함) 예외
- Lines 218-220: MMR 검색 예외
- Line 240: Retriever 생성 예외
- Lines 252-254: Retriever 타입 검증
- Lines 296-298: 컬렉션 삭제 예외
- Lines 335-337: 통계 조회 예외
- Lines 362-364: 통계 표시 예외
- Line 383: 디렉토리 검증
- Lines 389-411: 임베딩 모델 자동 감지 로직

**분석**:
- 예외 처리 경로 대부분 누락
- Ollama 임베딩 자동 감지 로직 테스트 부족

**권장 사항**:
- 예외 처리 경로 테스트 추가
- Ollama 임베딩 모델 테스트 추가 (현재 OpenAI만 테스트)

### 6. src/utils.py (62.07% ⚠️)

**커버리지**: 개선 필요

**누락된 라인**:
- Line 170: 체인 초기화 예외
- Lines 204-234: `ask()` 메서드 일부 (출처/컨텍스트 표시)
- Lines 253-284: `ask_stream()` 메서드
- Lines 372-410: `_setup_chain()` 및 내부 로직

**분석**:
- `ask_stream()` 메서드가 주요 누락 (스트리밍 테스트 어려움)
- 출처/컨텍스트 표시 옵션 테스트 부족

**권장 사항**:
- `ask()` 메서드의 `show_sources`, `show_context` 파라미터 테스트 추가
- `ask_stream()` 메서드 Mock 기반 테스트 추가


## 커버리지 개선 우선순위

### 높은 우선순위 (즉시)

1. **src/utils.py** (53% → 70% 목표)
   - `print_separator()`, `print_header()` 테스트 추가
   - 또는 미사용 함수 제거

2. **src/agent.py** (60% → 75% 목표)
   - `ask()` 메서드의 출처/컨텍스트 표시 테스트
   - `ask_stream()` Mock 테스트

### 중간 우선순위 (단기)

3. **src/vectorstore.py** (69% → 80% 목표)
   - 예외 처리 경로 테스트
   - Ollama 임베딩 테스트

4. **main.py** (72% → 80% 목표)
   - `_build_vectorstore()` 직접 테스트
   - 초기화 경로 통합 테스트

### 낮은 우선순위 (장기)

5. **src/document_loader.py** (84% → 90% 목표)
   - 예외 처리 경로 테스트
   - `display_statistics()` 테스트

6. **config.py** (98% → 100% 목표)
   - `display()` 메서드 테스트

## 테스트 실행 방법

### 기본 커버리지 측정

```bash
pytest tests/ -m "not slow"
```

### 커버리지만 측정 (테스트 실행 안 함)

```bash
pytest tests/ -m "not slow" --cov-only
```

### HTML 리포트 생성

```bash
pytest tests/ -m "not slow" --cov-report=html
```

HTML 리포트는 `htmlcov/index.html`에서 확인할 수 있습니다.

### 특정 모듈만 측정

```bash
# agent.py만 측정
pytest tests/test_agent.py --cov=src/agent

# utils.py만 측정
pytest tests/test_utils.py --cov=src/utils
```

### 누락된 라인 확인

```bash
pytest tests/ --cov-report=term-missing
```

## 커버리지 목표

| 단계 | 목표 | 기한 |
|------|------|------|
| 현재 | 71% | - |
| 단기 | 75% | 1주 |
| 중기 | 80% | 1개월 |
| 장기 | 85%+ | 3개월 |

## 제외된 코드

다음 코드는 커버리지 측정에서 의도적으로 제외됩니다:

1. **`if __name__ == "__main__"`**: 실행 진입점
2. **Windows 인코딩 설정**: 환경별 코드
3. **대화형 루프 (`run()`)**: 사용자 입력 필요
4. **`display()` 메서드들**: 출력 전용, 로직 없음

## 참고 사항

- **slow 마커 테스트 제외**: 실제 LLM 호출 테스트는 커버리지에서 제외됨
- **Mock 기반 테스트**: 대부분의 테스트가 Mock을 사용하여 외부 의존성 제거
- **통합 테스트**: 일부 경로는 통합 테스트에서만 커버됨

## 추가 자료

- [pytest-cov 문서](https://pytest-cov.readthedocs.io/)
- [Coverage.py 문서](https://coverage.readthedocs.io/)
- [테스트 가이드](../tests/README.md)
