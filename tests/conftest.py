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
