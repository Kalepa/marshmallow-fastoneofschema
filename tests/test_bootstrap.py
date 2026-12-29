import warnings

import pytest

from marshmallow_fastoneofschema._bootstrap_common import warn_if_both_installed


@pytest.fixture
def site(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.path", [str(tmp_path)])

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
    for name in ["marshmallow-fastoneofschema", "unrelated"]:
        site(name)
    read = []
    monkeypatch.setattr(
        "importlib.metadata.PathDistribution.read_text",
        lambda self, filename: read.append(self._path.name),
    )
    warn_if_both_installed()
    assert not any("unrelated" in name for name in read)
