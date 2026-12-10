import pytest

from app.auth import hash_password, verify_password
from app.dependencies import require_organizer
from app.exceptions import AccessDeniedError
from app.models.users import Users


def test_hash_and_verify_password():
    password_hash = hash_password("123456")
    assert verify_password('123456', password_hash) == True
    assert verify_password('wrong', password_hash) == False

def test_require_organizer_reject_captain():
    captain = Users(username='cap', password_hash='c', role='captain')
    with pytest.raises(AccessDeniedError):
        require_organizer(captain)

    organizer = Users(username='org', password_hash='o', role='organizer')
    assert require_organizer(organizer) == organizer