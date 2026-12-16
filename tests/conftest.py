from copy import deepcopy

import pytest

from gzw.model import load_project


@pytest.fixture(scope="session")
def original():
    return load_project()


@pytest.fixture
def project(original):
    return deepcopy(original)


@pytest.fixture
def objects(project):
    return {o["id"]: o for _, o in project.objects()}


@pytest.fixture
def legacy_story(project):
    """Unmodified SPEC camera and subtitle inputs for the original C→D experiment."""
    from gzw.schema import DATA, read_yaml

    root = DATA.parent / "tests/fixtures/t4_c"
    project.film = read_yaml(root / "shots_1932.yaml")
    project.subtitles = read_yaml(root / "subtitles_zh.yaml")
    return project
