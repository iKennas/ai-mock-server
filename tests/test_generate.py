from aimock.generate import generate
from aimock.spec import list_operations, load_spec


SPEC = "tests/fixtures/pets.yaml"


def test_generate_is_deterministic():
    spec = load_spec(SPEC)
    schema = spec["components"]["schemas"]["Pet"]
    a = generate(schema, "pet-a", spec=spec)
    b = generate(schema, "pet-a", spec=spec)
    assert a == b
    assert a["status"] in {"available", "pending", "sold"}


def test_generate_user_email():
    spec = load_spec(SPEC)
    schema = spec["components"]["schemas"]["User"]
    user = generate(schema, "user-1", spec=spec)
    assert "@" in user["email"]
    assert user["name"]


def test_list_operations():
    spec = load_spec(SPEC)
    ops = list_operations(spec)
    methods = {(o.method, o.path) for o in ops}
    assert ("get", "/pets") in methods
    assert ("post", "/pets") in methods
    assert ("get", "/pets/{petId}") in methods
