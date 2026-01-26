"""Tests for CLI utilities."""

import sys
from io import StringIO

import pytest

from alnor_sdk.cli.utils import error, get_console, info, is_terminal, success


def test_is_terminal_tty(monkeypatch):
    """Test is_terminal when stdout is a TTY."""
    # Mock isatty to return True
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    assert is_terminal() is True


def test_is_terminal_pipe(monkeypatch):
    """Test is_terminal when stdout is piped."""
    # Mock isatty to return False
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    assert is_terminal() is False


def test_get_console_terminal(monkeypatch):
    """Test get_console returns Console in terminal."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    console = get_console()
    assert console is not None
    assert hasattr(console, "print")


def test_get_console_pipe(monkeypatch):
    """Test get_console returns None when piped."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    console = get_console()
    assert console is None


def test_error_terminal(monkeypatch, capsys):
    """Test error message in terminal."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    error("Test error message")
    captured = capsys.readouterr()
    assert "Test error message" in captured.out


def test_error_pipe(monkeypatch, capsys):
    """Test error message when piped."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    error("Test error message")
    captured = capsys.readouterr()
    assert "Error: Test error message" in captured.err


def test_success_terminal(monkeypatch, capsys):
    """Test success message in terminal."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    success("Test success message")
    captured = capsys.readouterr()
    assert "Test success message" in captured.out


def test_success_pipe(monkeypatch, capsys):
    """Test success message when piped."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    success("Test success message")
    captured = capsys.readouterr()
    assert "Test success message" in captured.out


def test_info_terminal(monkeypatch, capsys):
    """Test info message in terminal."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    info("Test info message")
    captured = capsys.readouterr()
    assert "Test info message" in captured.out


def test_info_pipe(monkeypatch, capsys):
    """Test info message when piped."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    info("Test info message")
    captured = capsys.readouterr()
    assert "Test info message" in captured.out
