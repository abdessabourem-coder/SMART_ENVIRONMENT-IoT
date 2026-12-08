
from backend.rules import classify_room


def test_normal_conditions():
    result = classify_room(
        temperature=24,
        humidity=45,
        co2=600
    )
    assert result == "NORMAL"


def test_attention_temperature():
    result = classify_room(
        temperature=29,
        humidity=45,
        co2=600
    )
    assert result == "ATTENTION"


def test_critical_temperature():
    result = classify_room(
        temperature=35,
        humidity=45,
        co2=600
    )
    assert result == "CRITICAL"


def test_attention_co2():
    result = classify_room(
        temperature=24,
        humidity=45,
        co2=1200
    )
    assert result == "ATTENTION"


def test_critical_co2():
    result = classify_room(
        temperature=24,
        humidity=45,
        co2=1600
    )
    assert result == "CRITICAL"
