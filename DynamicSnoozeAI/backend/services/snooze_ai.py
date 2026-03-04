def adjust_difficulty(snooze_count, reaction_time):
    if snooze_count > 3 or reaction_time > 10:
        return "hard"
    elif snooze_count > 1:
        return "medium"
    else:
        return "easy"
