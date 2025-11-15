# 테스트 가이드

## pytest 기반 테스트 구조

이 프로젝트는 pytest를 사용하여 테스트를 관리합니다.

## 테스트 파일 구조

```
tests/
├── __init__.py
├── conftest.py              # pytest 설정 및 공통 fixture
├── test_config.py           # Config 모듈 테스트
├── test_document_loader.py  # DocumentLoader 모듈 테스트
├── legacy_test_setup.py     # 기존 Phase 1 테스트 (참고용)
└── legacy_test_loader.py    # 기존 Phase 2 테스트 (참고용)
```

## pytest 설치

```bash
uv pip install pytest pytest-cov
```

## 테스트 실행 방법

### 1. 모든 테스트 실행

```bash
# 가상환경 Python 사용 (권장)
.venv/Scripts/python.exe -m pytest

# 또는 가상환경 활성화 후
pytest
```

### 2. 특정 파일만 테스트

```bash
pytest tests/test_config.py
pytest tests/test_document_loader.py
```

### 3. 특정 클래스만 테스트

```bash
pytest tests/test_config.py::TestConfig
pytest tests/test_document_loader.py::TestMarkdownLoading
```

### 4. 특정 테스트 함수만 실행

```bash
pytest tests/test_config.py::TestConfig::test_api_key_exists
```

### 5. 마커를 사용한 테스트

```bash
# 단위 테스트만 실행
pytest -m unit

# 통합 테스트만 실행
pytest -m integration

# 느린 테스트 제외
pytest -m "not slow"
```

### 6. 상세 출력

```bash
# 더 자세한 출력
pytest -v

# 매우 자세한 출력
pytest -vv

# 실패한 테스트만 자세히
pytest --tb=short
```

### 7. 코드 커버리지

```bash
# 커버리지 측정
pytest --cov=src --cov=config

# HTML 리포트 생성
pytest --cov=src --cov=config --cov-report=html
```

### 8. 실패한 테스트만 재실행

```bash
# 마지막 실행에서 실패한 테스트만
pytest --lf

# 실패한 테스트 먼저, 나머지도 실행
pytest --ff
```

## Windows에서 실행 시 주의사항

가상환경의 Python을 직접 사용하는 것을 권장합니다:

```bash
.venv\Scripts\python.exe -m pytest
```

## 테스트 작성 가이드

### 1. 파일 명명 규칙

- 테스트 파일: `test_*.py`
- 테스트 클래스: `Test*`
- 테스트 함수: `test_*`

### 2. Fixture 사용

`conftest.py`에 정의된 공통 fixture 사용:

```python
def test_something(config, markdown_dir):
    # config와 markdown_dir fixture 사용
    assert config.MARKDOWN_DIR == markdown_dir
```

### 3. 마커 사용

```python
@pytest.mark.unit
def test_unit_example():
    pass

@pytest.mark.integration
def test_integration_example():
    pass

@pytest.mark.slow
def test_slow_example():
    pass
```

### 4. 파라미터화 테스트

```python
@pytest.mark.parametrize("input,expected", [
    (1, 2),
    (2, 4),
    (3, 6),
])
def test_double(input, expected):
    assert input * 2 == expected
```

## 기존 레거시 테스트

기존 Phase별 테스트 파일들은 참고용으로 `legacy_` 접두사를 붙여 보관했습니다:

- `legacy_test_setup.py`: Phase 1 설정 테스트
- `legacy_test_loader.py`: Phase 2 문서 로더 테스트

이 파일들은 독립적으로 실행 가능합니다:

```bash
.venv/Scripts/python.exe tests/legacy_test_setup.py
.venv/Scripts/python.exe tests/legacy_test_loader.py
```

## pytest.ini 설정

`pytest.ini` 파일에서 다음 설정을 관리합니다:

- 테스트 경로
- 출력 옵션
- 마커 정의
- 경고 필터

## CI/CD 통합

GitHub Actions 등에서 사용할 예시:

```yaml
- name: Run tests
  run: |
    pytest --cov=src --cov-report=xml
```

## 참고 자료

- [pytest 공식 문서](https://docs.pytest.org/)
- [pytest-cov 문서](https://pytest-cov.readthedocs.io/)
