# -*- coding: utf-8 -*-
"""Tests for the config module."""

import pytest
import tempfile
import os
from pathlib import Path
from web_research.config import Config


class TestConfig:
    """Test config management."""

    def test_config_default_path(self):
        config = Config()
        assert config.config_path == Path.home() / ".web-research" / "config.yaml"

    def test_config_custom_path(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            f.write(b"{}")
            path = Path(f.name)
        try:
            config = Config(config_path=path)
            assert config.config_path == path
            assert config.data == {}
        finally:
            path.unlink()

    def test_config_set_and_get(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            f.write(b"{}")
            path = Path(f.name)
        try:
            config = Config(config_path=path)
            config.set("test_key", "test_value")
            assert config.get("test_key") == "test_value"
        finally:
            path.unlink()

    def test_config_get_env_override(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            f.write(b"{}")
            path = Path(f.name)
        try:
            config = Config(config_path=path)
            os.environ["TEST_ENV_KEY"] = "env_value"
            try:
                assert config.get("test_env_key") == "env_value"
            finally:
                del os.environ["TEST_ENV_KEY"]
        finally:
            path.unlink()

    def test_config_delete(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            f.write(b"{}")
            path = Path(f.name)
        try:
            config = Config(config_path=path)
            config.set("key1", "value1")
            config.delete("key1")
            assert config.get("key1") is None
        finally:
            path.unlink()

    def test_config_is_configured(self):
        # Use a fresh temp file to avoid env var pollution
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            f.write(b"{}")
            path = Path(f.name)
        try:
            config = Config(config_path=path)
            assert config.is_configured("exa_search") is False
            config.set("exa_api_key", "test_key")
            assert config.is_configured("exa_search") is True
        finally:
            path.unlink()

    def test_config_to_dict_masks_secrets(self):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            f.write(b"{}")
            path = Path(f.name)
        try:
            config = Config(config_path=path)
            config.set("api_key", "secret123")
            config.set("description", "normal_value")
            d = config.to_dict()
            assert "secret123" not in str(d["api_key"])
            assert d["description"] == "normal_value"
        finally:
            path.unlink()
