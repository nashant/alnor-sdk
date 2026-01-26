"""Unit tests for AlnorCloudApi environment variable loading."""

import os
from unittest.mock import patch

import pytest

from alnor_sdk.communication.alnor_cloud_api import AlnorCloudApi


@pytest.mark.unit
class TestAlnorCloudApiEnvironmentVariables:
    """Tests for AlnorCloudApi credential loading from environment variables."""

    def test_init_with_explicit_credentials(self):
        """Test initialization with explicit credentials."""
        api = AlnorCloudApi(username="test@example.com", password="testpass")
        assert api.username == "test@example.com"
        assert api.password == "testpass"

    def test_init_with_env_vars(self, monkeypatch):
        """Test initialization loading credentials from environment variables."""
        monkeypatch.setenv("ALNOR_CLOUD_USERNAME", "env@example.com")
        monkeypatch.setenv("ALNOR_CLOUD_PASSWORD", "envpass")

        api = AlnorCloudApi()
        assert api.username == "env@example.com"
        assert api.password == "envpass"

    def test_init_partial_env_vars_username_missing(self, monkeypatch):
        """Test that missing username raises ValueError."""
        monkeypatch.setenv("ALNOR_CLOUD_PASSWORD", "envpass")
        monkeypatch.delenv("ALNOR_CLOUD_USERNAME", raising=False)

        with pytest.raises(ValueError, match="Username not provided"):
            AlnorCloudApi()

    def test_init_partial_env_vars_password_missing(self, monkeypatch):
        """Test that missing password raises ValueError."""
        monkeypatch.setenv("ALNOR_CLOUD_USERNAME", "env@example.com")
        monkeypatch.delenv("ALNOR_CLOUD_PASSWORD", raising=False)

        with pytest.raises(ValueError, match="Password not provided"):
            AlnorCloudApi()

    def test_init_no_credentials(self, monkeypatch):
        """Test that missing both credentials raises ValueError."""
        monkeypatch.delenv("ALNOR_CLOUD_USERNAME", raising=False)
        monkeypatch.delenv("ALNOR_CLOUD_PASSWORD", raising=False)

        with pytest.raises(ValueError, match="Username not provided"):
            AlnorCloudApi()

    def test_explicit_credentials_override_env(self, monkeypatch):
        """Test that explicit credentials override environment variables."""
        monkeypatch.setenv("ALNOR_CLOUD_USERNAME", "env@example.com")
        monkeypatch.setenv("ALNOR_CLOUD_PASSWORD", "envpass")

        api = AlnorCloudApi(username="explicit@example.com", password="explicitpass")
        assert api.username == "explicit@example.com"
        assert api.password == "explicitpass"

    def test_partial_override_username_from_arg(self, monkeypatch):
        """Test providing username as argument but password from env."""
        monkeypatch.setenv("ALNOR_CLOUD_PASSWORD", "envpass")

        api = AlnorCloudApi(username="explicit@example.com")
        assert api.username == "explicit@example.com"
        assert api.password == "envpass"

    def test_partial_override_password_from_arg(self, monkeypatch):
        """Test providing password as argument but username from env."""
        monkeypatch.setenv("ALNOR_CLOUD_USERNAME", "env@example.com")

        api = AlnorCloudApi(password="explicitpass")
        assert api.username == "env@example.com"
        assert api.password == "explicitpass"

    def test_timeout_parameter(self):
        """Test that timeout parameter works correctly."""
        api = AlnorCloudApi(username="test@example.com", password="testpass", timeout=15.0)
        assert api.timeout == 15.0

    def test_default_timeout(self):
        """Test that default timeout is set correctly."""
        api = AlnorCloudApi(username="test@example.com", password="testpass")
        assert api.timeout == 10.0
