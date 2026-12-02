from datetime import UTC, datetime


def generate_greeting(name: str = "World") -> dict:
    clean_name = name.strip() or "World"
    now = datetime.now(UTC).strftime("%H:%M:%S UTC")
    return {
        "message": f"Hello, {clean_name} from Cloud Run! Are you not entertained?",
        "timestamp": now,
    }
