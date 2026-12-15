import validation


class MockWizard:
    def __init__(self, subjects, levels):
        self.selected_subjects = subjects
        self.selected_levels = levels


def run_validation(subjects, levels):
    wizard = MockWizard(subjects, levels)
    return validation.validate_subject_selection(wizard)


# 1. Valid standard IB combination
def test_valid_standard_ib_combination():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Physics",
        "Mathematics AA",
        "Visual Arts"
    ]

    levels = {
        "English A Language & Literature": "HL",
        "Portuguese B": "HL",
        "Economics": "HL",
        "Physics": "SL",
        "Mathematics AA": "SL",
        "Visual Arts": "SL"
    }

    valid, message = run_validation(subjects, levels)

    assert valid is True
    assert message == ""


# 2. Rejects fewer than six subjects
def test_rejects_fewer_than_six_subjects():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Physics",
        "Mathematics AA"
    ]

    levels = {subject: "HL" for subject in subjects}

    valid, message = run_validation(subjects, levels)

    assert valid is False
    assert "exactly 6 subjects" in message


# 3. Rejects fewer than three HL subjects
def test_rejects_fewer_than_three_hl_subjects():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Physics",
        "Mathematics AA",
        "Visual Arts"
    ]

    levels = {
        "English A Language & Literature": "HL",
        "Portuguese B": "HL",
        "Economics": "SL",
        "Physics": "SL",
        "Mathematics AA": "SL",
        "Visual Arts": "SL"
    }

    valid, message = run_validation(subjects, levels)

    assert valid is False
    assert "at least 3" in message


# 4. Rejects more than four HL subjects
def test_rejects_more_than_four_hl_subjects():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Physics",
        "Mathematics AA",
        "Visual Arts"
    ]

    levels = {subject: "HL" for subject in subjects}

    valid, message = run_validation(subjects, levels)

    assert valid is False
    assert "at most 4" in message


# 5. Rejects a missing required group
def test_rejects_missing_required_group():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Physics",
        "Chemistry",
        "Biology"
    ]

    levels = {
        subject: "HL" if i < 3 else "SL"
        for i, subject in enumerate(subjects)
    }

    valid, message = run_validation(subjects, levels)

    assert valid is False
    assert "Group 5" in message


# 6. Rejects an invalid group combination
def test_rejects_invalid_group_combination():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Physics",
        "Chemistry",
        "Mathematics AA",
        "Visual Arts"
    ]

    levels = {
        subject: "HL" if i < 3 else "SL"
        for i, subject in enumerate(subjects)
    }

    valid, message = run_validation(subjects, levels)

    assert valid is False
    assert "Invalid IB subject combination" in message
    # 7. Accepts an extra science combination
def test_valid_extra_science_combination():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Physics",
        "Chemistry",
        "Mathematics AA"
    ]

    levels = {
        subject: "HL" if i < 3 else "SL"
        for i, subject in enumerate(subjects)
    }

    valid, message = run_validation(subjects, levels)

    assert valid is True
    assert message == ""


# 8. Accepts an extra humanities combination
def test_valid_extra_humanities_combination():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Economics",
        "Geography",
        "Physics",
        "Mathematics AA"
    ]

    levels = {
        subject: "HL" if i < 3 else "SL"
        for i, subject in enumerate(subjects)
    }

    valid, message = run_validation(subjects, levels)

    assert valid is True
    assert message == ""


# 9. Accepts a three sciences combination
def test_valid_three_sciences_combination():
    subjects = [
        "English A Language & Literature",
        "Portuguese B",
        "Biology",
        "Chemistry",
        "Physics",
        "Mathematics AA"
    ]

    levels = {
        subject: "HL" if i < 3 else "SL"
        for i, subject in enumerate(subjects)
    }

    valid, message = run_validation(subjects, levels)

    assert valid is True
    assert message == ""