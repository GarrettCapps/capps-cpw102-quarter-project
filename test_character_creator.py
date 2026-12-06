import character_creator

def test_calculate_skills(monkeypatch):
    # Minimum skill possible
    assert 3 == character_creator.calculate_skill(0, False, 1)
    # Maximum skill possible
    monkeypatch.setattr(character_creator, "luck", 10)
    assert 45 == character_creator.calculate_skill(0, True, 10)

def test_modify_special():
    # Properly adding points
    assert 10, 20 == character_creator.modify_special(1, 1, 10, 9, 29)
    # Properly removing points
    assert 6, 35 == character_creator.modify_special(10, 1, 10, -4, 29)
    # Adding too many points
    assert 10, 20 == character_creator.modify_special(1, 1, 10, 100, 29)
    # removing too many points
    assert 1, 29 == character_creator.modify_special(1, 1, 10, -10, 29)
    # 