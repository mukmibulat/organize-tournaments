import pytest

from app.validators import validate_registration, validate_tournament, validate_team


def test_validate_registration():
    assert validate_registration('bobchik', '123456', 'guest') is None
    assert validate_registration('      bobchik       ', '545454', 'guest') is None
    assert validate_registration('ab', '553212', 'guest') is not None
    assert validate_registration('albertik', '1234', 'guest') is not None
    assert validate_registration('marina', '43439843', 'organizer') is not None

def test_validate_tournament():
    assert validate_tournament('Major', 'Counter-Strike 2', '2099-09-09', 'open') is None
    assert validate_tournament('Major', 'Counter-Strike 2', '2020-09-09', 'finished') is None
    assert validate_tournament(' ', 'Dota 2', '2020-02-02', 'finished') is not None
    assert validate_tournament('Blast', 'Counter-Strike 2', 'abc', 'finished') is not None
    assert validate_tournament('Blast', 'Counter-Strike 2', '2020-01-01', 'qwe') is not None

def test_validate_team():
    assert validate_team('NIP', 'NIP') is None
    assert validate_team('', 'NIP') is not None
    assert validate_team('Astralis', 'A') is not None
    assert validate_team('Astralis', 'Astralis') is not None

@pytest.mark.parametrize(
    "username, password, role",
    [
        ('bobchik', '123456', 'guest'),
        ('      bobchik       ', '545454', 'guest'),
    ]
)
def test_for_example_validate_registration(username, password, role):
    assert validate_registration(username, password, role) is None