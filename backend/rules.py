
def classify_room(temperature, humidity, co2):
    """
    Classify room environmental conditions.
    Returns NORMAL, ATTENTION or CRITICAL.
    """

    # Critical conditions
    if (
        temperature < 18 or temperature > 32
        or humidity < 25 or humidity > 75
        or co2 > 1500
    ):
        return "CRITICAL"

    # Attention conditions
    if (
        temperature < 20 or temperature > 28
        or humidity < 30 or humidity > 60
        or co2 >= 1000
    ):
        return "ATTENTION"

    return "NORMAL"
