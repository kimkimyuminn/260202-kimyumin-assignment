from core.models import validate_creation
from core.security import hash_pin, verify_pin


def creation():
    return {
        "schema_version": 1, "room": "sample_room", "title": "내 원",
        "payload": {"whole": {"shape": "circle", "parts": 4}, "filled": [0, 2]},
        "author_student_id": "student-1", "class_code": "ABC234",
    }


def test_creation_accepts_valid_sample():
    assert validate_creation(creation(), "student-1", "ABC234")[0]


def test_creation_rejects_bad_piece_index():
    data = creation()
    data["payload"]["filled"] = [4]
    assert not validate_creation(data, "student-1", "ABC234")[0]


def test_creation_rejects_wrong_author():
    assert not validate_creation(creation(), "other", "ABC234")[0]


def test_pin_hash_is_salted_and_verifiable():
    first, salt = hash_pin("0427")
    other, other_salt = hash_pin("0427")
    assert first != other
    assert salt != other_salt
    assert verify_pin("0427", first, salt)
    assert not verify_pin("1234", first, salt)


def test_fraction_workshop_creation_payload():
    data = {
        "schema_version": 1, "room": "fraction_workshop", "title": "내 피자",
        "payload": {"whole": {"shape": "circle", "parts": 4}, "filled": [0, 1, 2]},
        "author_student_id": "student-1", "class_code": "ABC234",
    }
    assert validate_creation(data, "student-1", "ABC234")[0]


def test_fraction_workshop_rejects_bad_payload_values():
    base = {
        "schema_version": 1, "room": "fraction_workshop", "title": "내 피자",
        "payload": {"whole": {"shape": "circle", "parts": 4}, "filled": [0]},
        "author_student_id": "student-1", "class_code": "ABC234",
    }
    bad = [
        {"whole": {"shape": "circle", "parts": 1}, "filled": [0]},
        {"whole": {"shape": "triangle", "parts": 4}, "filled": [0]},
        {"whole": {"shape": "circle", "parts": 4}, "filled": []},
        {"whole": {"shape": "circle", "parts": 4}, "filled": [0, 0]},
        {"whole": {"shape": "circle", "parts": 4}, "filled": [4]},
    ]
    for payload in bad:
        data = {**base, "payload": payload}
        assert not validate_creation(data, "student-1", "ABC234")[0]


def test_unit_fraction_shop_creation_payload():
    data = {
        "schema_version": 1, "room": "unit_fraction_shop", "title": "내 레시피",
        "payload": {"n": 8, "k": 5},
        "author_student_id": "student-1", "class_code": "ABC234",
    }
    assert validate_creation(data, "student-1", "ABC234")[0]


def test_unit_fraction_shop_rejects_bad_payload_values():
    base = {
        "schema_version": 1, "room": "unit_fraction_shop", "title": "내 레시피",
        "payload": {"n": 8, "k": 5},
        "author_student_id": "student-1", "class_code": "ABC234",
    }
    for payload in ({"n": 1, "k": 1}, {"n": 11, "k": 5}, {"n": 8, "k": 0}, {"n": 8, "k": 9}):
        data = {**base, "payload": payload}
        assert not validate_creation(data, "student-1", "ABC234")[0]
