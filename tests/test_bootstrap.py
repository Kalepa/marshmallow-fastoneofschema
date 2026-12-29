import sys
import warnings
from importlib.metadata import PathDistribution

import pytest

from marshmallow_fastoneofschema._bootstrap_common import warn_if_both_installed


@pytest.fixture
def site(tmp_path, monkeypatch):
    # Ahead of the standard library, which importlib.metadata imports from, and without site-packages.
    stdlib = [entry for entry in sys.path if "site-packages" not in entry]
    monkeypatch.setattr("sys.path", [str(tmp_path), *stdlib])

    def install(name):
        dist_info = tmp_path / f"{name.replace('-', '_')}-1.0.dist-info"
        dist_info.mkdir()
        (dist_info / "METADATA").write_text(f"Name: {name}\nVersion: 1.0\n")

    return install


@pytest.mark.parametrize(
    "installed, warned",
    [
        pytest.param(
            ["marshmallow-oneofschema", "marshmallow-fastoneofschema"], 1, id="both"
        ),
        pytest.param(["marshmallow-fastoneofschema"], 0, id="fast-only"),
        pytest.param(["marshmallow-oneofschema"], 0, id="upstream-only"),
    ],
)
def test_warns_only_when_both_packages_are_installed(site, installed, warned):
    for name in installed:
        site(name)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        warn_if_both_installed()
    assert len(caught) == warned


def test_reads_no_other_package_metadata(site, monkeypatch):
    for name in ["marshmallow-oneofschema", "marshmallow-fastoneofschema", "unrelated"]:
        site(name)
    read = []
    read_text = PathDistribution.read_text

    def recorded(self, filename):
        read.append(self._path.name)
        return read_text(self, filename)

    monkeypatch.setattr(PathDistribution, "read_text", recorded)
    with pytest.warns(RuntimeWarning, match="Both"):
        warn_if_both_installed()
    assert "unrelated-1.0.dist-info" not in read
