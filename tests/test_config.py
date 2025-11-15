"""
Config 모듈 테스트
"""
import pytest
from pathlib import Path
from config import Config


class TestConfig:
    """Config 클래스 테스트"""

    def test_config_instance(self, config):
        """Config 인스턴스 생성 테스트"""
        assert config is not None
        assert isinstance(config, type(Config))

    def test_api_key_exists(self, config):
        """API 키 설정 확인"""
        assert config.OPENAI_API_KEY is not None
        assert len(config.OPENAI_API_KEY) > 0

    def test_base_url_setting(self, config):
        """Base URL 설정 확인"""
        # Base URL은 None이거나 문자열이어야 함
        assert config.OPENAI_BASE_URL is None or isinstance(config.OPENAI_BASE_URL, str)

    def test_model_settings(self, config):
        """모델 설정 확인"""
        assert config.OPENAI_MODEL is not None
        assert config.EMBEDDING_MODEL is not None
        assert isinstance(config.OPENAI_MODEL, str)
        assert isinstance(config.EMBEDDING_MODEL, str)

    def test_chunk_settings(self, config):
        """청크 설정 확인"""
        assert config.CHUNK_SIZE > 0
        assert config.CHUNK_OVERLAP >= 0
        assert config.CHUNK_OVERLAP < config.CHUNK_SIZE
        assert isinstance(config.CHUNK_SIZE, int)
        assert isinstance(config.CHUNK_OVERLAP, int)

    def test_temperature_setting(self, config):
        """Temperature 설정 확인"""
        assert 0.0 <= config.TEMPERATURE <= 1.0
        assert isinstance(config.TEMPERATURE, float)

    def test_top_k_setting(self, config):
        """Top K 설정 확인"""
        assert config.TOP_K_RESULTS > 0
        assert isinstance(config.TOP_K_RESULTS, int)

    def test_directory_paths(self, config):
        """디렉토리 경로 설정 확인"""
        assert config.DATA_DIR.exists()
        assert config.MARKDOWN_DIR.exists()
        assert config.PDF_DIR.exists()
        assert isinstance(config.DATA_DIR, Path)
        assert isinstance(config.MARKDOWN_DIR, Path)
        assert isinstance(config.PDF_DIR, Path)

    def test_vector_store_settings(self, config):
        """벡터 스토어 설정 확인"""
        assert config.VECTOR_STORE_TYPE in ["chroma", "faiss"]
        assert config.VECTOR_STORE_PATH is not None
        assert isinstance(config.VECTOR_STORE_PATH, Path)

    def test_validate_method(self, config):
        """validate 메서드 테스트"""
        try:
            result = config.validate()
            assert result is True
        except ValueError as e:
            pytest.fail(f"Validation failed: {e}")

    def test_display_method(self, config, capsys):
        """display 메서드 테스트"""
        config.display()
        captured = capsys.readouterr()
        assert "RAG Bot Configuration" in captured.out
        assert config.OPENAI_MODEL in captured.out
        assert config.EMBEDDING_MODEL in captured.out


class TestConfigConstants:
    """Config 상수 값 테스트"""

    def test_prompt_templates_exist(self, config):
        """프롬프트 템플릿 존재 확인"""
        assert hasattr(config, 'SYSTEM_PROMPT')
        assert hasattr(config, 'QA_PROMPT_TEMPLATE')
        assert isinstance(config.SYSTEM_PROMPT, str)
        assert isinstance(config.QA_PROMPT_TEMPLATE, str)
        assert len(config.SYSTEM_PROMPT) > 0
        assert len(config.QA_PROMPT_TEMPLATE) > 0

    def test_prompt_template_placeholders(self, config):
        """프롬프트 템플릿 플레이스홀더 확인"""
        assert "{context}" in config.QA_PROMPT_TEMPLATE
        assert "{question}" in config.QA_PROMPT_TEMPLATE
