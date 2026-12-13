import json
import logging

from gcp_hello_world.logging_config import setup_logging


def test_setup_logging_outputs_json_with_severity(capsys):
    setup_logging()
    logging.getLogger("test.logger").info("hello cloud run")

    captured = capsys.readouterr()
    payload = json.loads(captured.err.strip())
    assert payload["severity"] == "INFO"
    assert payload["name"] == "test.logger"
    assert payload["message"] == "hello cloud run"


def test_setup_logging_respects_log_level_env(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    setup_logging()
    assert logging.getLogger().level == logging.DEBUG


def test_setup_logging_invalid_log_level_falls_back_to_info(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "INVALID")
    setup_logging()
    assert logging.getLogger().level == logging.INFO
