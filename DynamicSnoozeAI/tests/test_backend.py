def test_adjust_difficulty():
    from backend.services.snooze_ai import adjust_difficulty
    assert adjust_difficulty(0, 5) == "easy"
    assert adjust_difficulty(2, 8) == "medium"
    assert adjust_difficulty(4, 12) == "hard"
