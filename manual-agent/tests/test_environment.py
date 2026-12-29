from agent.environment import DIAGRAMS, NOT_FOUND, lookup_uml_diagram


def test_existing_diagram():
    assert lookup_uml_diagram("class").startswith("class:")


def test_name_is_normalized():
    assert lookup_uml_diagram(" Use_Case Diagram ").startswith("use-case:")


def test_unknown_diagram():
    assert lookup_uml_diagram("timing").startswith(NOT_FOUND)


def test_environment_size():
    assert 5 <= len(DIAGRAMS) <= 10
