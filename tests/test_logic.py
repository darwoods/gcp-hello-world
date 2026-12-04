from gcp_hello_world.logic import generate_greeting


def test_generate_greeting_default():
    result = generate_greeting()
    assert result["message"] == "Hello, World from Cloud Run! Are you not entertained?"
    assert result["timestamp"].endswith("UTC")


def test_generate_greeting_custom_name():
    result = generate_greeting("Alice")
    assert result["message"] == "Hello, Alice from Cloud Run! Are you not entertained?"


def test_generate_greeting_strips_whitespace():
    result = generate_greeting("  Alice  ")
    assert result["message"] == "Hello, Alice from Cloud Run! Are you not entertained?"


def test_generate_greeting_blank_name_falls_back_to_world():
    result = generate_greeting("   ")
    assert result["message"] == "Hello, World from Cloud Run! Are you not entertained?"
