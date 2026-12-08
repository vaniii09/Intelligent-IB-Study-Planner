from types import SimpleNamespace
from validation import validate_subject_selection


def run_test(test_id, name, subjects, expected):
    wizard = SimpleNamespace(
        selected_subjects=subjects,
        selected_levels={
            subject: "HL" if i < 3 else "SL"
            for i, subject in enumerate(subjects)
        }
    )

    result, message = validate_subject_selection(wizard)

    passed = result == expected

    print(f"{test_id}: {name}")
    print(f"Expected: {expected}")
    print(f"Actual:   {result}")
    print(f"Result:   {'PASS' if passed else 'FAIL'}")

    if message:
        print(f"Message: {message}")

    print("-" * 45)


tests = [
    (
        "IB-01", "Standard IB",
        ["English A Language & Literature", "Portuguese B",
         "Economics", "Physics", "Mathematics AA", "Music"],
        True
    ),
    (
        "IB-02", "Extra Science",
        ["English A Language & Literature", "Portuguese B",
         "Economics", "Physics", "Chemistry", "Mathematics AA"],
        True
    ),
    (
        "IB-03", "Extra Humanities",
        ["English A Language & Literature", "Portuguese B",
         "Economics", "History", "Physics", "Mathematics AA"],
        True
    ),
    (
        "IB-04", "Three Sciences",
        ["English A Language & Literature", "Portuguese B",
         "Physics", "Chemistry", "Biology", "Mathematics AA"],
        True
    ),
    (
        "IB-05", "Two Group 1 languages",
        ["English A Language & Literature", "Portuguese A Language & Literature",
         "Portuguese B", "Physics", "Mathematics AA", "Music"],
        False
    ),
    (
        "IB-06", "Two Group 2 languages",
        ["English A Language & Literature", "Portuguese B",
         "French B", "Physics", "Mathematics AA", "Music"],
        False
    ),
    (
        "IB-07", "No Group 1 language",
        ["Portuguese B", "Economics", "History",
         "Physics", "Mathematics AA", "Music"],
        False
    ),
    (
        "IB-08", "No Group 2 language",
        ["English A Language & Literature", "Economics", "History",
         "Physics", "Mathematics AA", "Music"],
        False
    )
]


for test in tests:
    run_test(*test)
