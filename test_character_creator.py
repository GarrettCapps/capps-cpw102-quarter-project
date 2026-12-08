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

def test_input_species_choice(monkeypatch):
    # List used for testing
    species_list = ["Ghoul", "Human", "Protectron" "Super Mutant", "Synth"]

    # Standard use
    species_choice = 0
    inputs = iter([species_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(species_list)
    assert result == 0
    # Random species use, verifying that the number generated
    # is always within the correct range
    for i in range(100):
        species_choice = -1
        inputs = iter([species_choice, "Y"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        result = character_creator.input_species_choice(species_list)
        assert result >= 0 and result <= len(species_list)
    # Incorrect confirmation input
    species_choice = 0
    inputs = iter([species_choice, "    y    "])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(species_list)
    assert result == 0
    # User changes mind
    species_choice = 0
    second_species_choice = 1
    inputs = iter([species_choice, "N", second_species_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(species_list)
    assert result == 1
    # Incorrect first choice
    species_choice = 22
    second_species_choice = 2
    inputs = iter([species_choice, "N", second_species_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(species_list)
    assert result == 2
    # Invalid first choice
    species_choice = "i"
    second_species_choice = 1
    inputs = iter([species_choice, second_species_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(species_list)
    assert result == 1
    # User manually chooses homebrew species
    species_choice = len(species_list)
    inputs = iter([species_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(species_list)
    assert result == len(species_list)

def test_input_background_choice(monkeypatch):
    # List used for testing
    backgrounds_list = ["Doctor", "Investigator", "Raider", "Settler", "Soldier"]
    # Standard use
    background_choice = 0
    inputs = iter([background_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(backgrounds_list)
    assert result == 0
    # Random background use, verifying that the number generated
    # is always within the correct range
    for i in range(100):
        background_choice = -1
        inputs = iter([background_choice, "Y"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        result = character_creator.input_species_choice(backgrounds_list)
        assert result >= 0 and result <= len(backgrounds_list)
    # Incorrect confirmation input
    background_choice = 0
    inputs = iter([background_choice, "    y    "])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(backgrounds_list)
    assert result == 0
    # User changes mind
    background_choice = 0
    second_background_choice = 1
    inputs = iter([background_choice, "N", second_background_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(backgrounds_list)
    assert result == 1
    # Incorrect first choice
    background_choice = 22
    second_background_choice = 2
    inputs = iter([background_choice, "N", second_background_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(backgrounds_list)
    assert result == 2
    # Invalid first choice
    background_choice = "i"
    second_background_choice = 1
    inputs = iter([background_choice, "N", second_background_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(backgrounds_list)
    assert result == 1
    # User manually chooses homebrew background
    background_choice = len(backgrounds_list)
    inputs = iter([background_choice, "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.input_species_choice(backgrounds_list)
    assert result == len(backgrounds_list)

def test_confirm(monkeypatch):
    # Confirm Positive
    inputs = iter(["Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.confirm()
    assert result == True
    # Confirm Negative
    inputs = iter(["N"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.confirm()
    assert result == False
    # Confirm integer input
    inputs = iter(["1", "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.confirm()
    assert result == True
    # Confirm character input
    inputs = iter(["()", "Y"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.confirm()
    assert result == True
    # Confirm improper input
    inputs = iter(["           y        "])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.confirm()
    assert result == True

    inputs = iter(["           n        "])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    result = character_creator.confirm()
    assert result == False