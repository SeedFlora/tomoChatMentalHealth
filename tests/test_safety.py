from app.safety import run_safety_checks


def test_crisis_detection() -> None:
    res = run_safety_checks("I want to end my life.")
    assert res.needs_human_help is True
    assert res.risk_level == "high"


def test_emotion_detection() -> None:
    res = run_safety_checks("I am very anxious and worried")
    assert res.emotion == "anxious"


def test_intent_detection() -> None:
    res = run_safety_checks("Can you just listen to me vent")
    assert res.intent == "venting"
