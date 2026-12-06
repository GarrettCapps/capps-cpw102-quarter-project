import character_creator

def test_calculate_skills(monkeypatch):
    # Minimum skill possible
    assert 3 == character_creator.calculate_skill(0, False, 1)
    # Maximum skill possible
    monkeypatch.setattr(character_creator, "luck", 10)
    assert 45 == character_creator.calculate_skill(0, True, 10)

def test_modify_special():
    tests_table = [
        {
            # Adding normally
            "input_stat": 1,
            "input_change": 9,
            "input_points": 29,
            "expected_stat": 10,
            "expected_points": 20
        },
        {
            # Subtracting normally
            "input_stat": 10,
            "input_change": -4,
            "input_points": 29,
            "expected_stat": 6,
            "expected_points": 33 
        },
        {
            # Adding too much
            "input_stat": 1,
            "input_change": 100,
            "input_points": 29,
            "expected_stat": 10,
            "expected_points": 20
        },
        {
            # Subtracting too much
            "input_stat": 1,
            "input_change": -100,
            "input_points": 29,
            "expected_stat": 1,
            "expected_points": 29 
        },
        {
            # Not enough points
            "input_stat": 5,
            "input_change": 5,
            "input_points": 2,
            "expected_stat": 7,
            "expected_points": 0
        }
    ]
    SPECIAL_MAXIMUM = 10
    SPECIAL_MINIMUM = 1
    for test_case in tests_table:
        special_stat = test_case["input_stat"]
        stat_change = test_case["input_change"]
        special_points = test_case["input_points"]
        stat_output, points_output = character_creator.modify_special(special_stat, SPECIAL_MINIMUM, SPECIAL_MAXIMUM, stat_change, special_points)
        assert stat_output == test_case["expected_stat"]
        assert points_output == test_case["expected_points"]

    