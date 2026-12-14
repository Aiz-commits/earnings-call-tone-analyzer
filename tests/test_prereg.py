import subprocess

import pytest

from tone.prereg import check_preregistration

TEXT = 'Rules.\nWINDOW_MODE = "session"\n'


def _git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "preregistration.md").write_text(TEXT, encoding="utf-8")
    return tmp_path


def test_not_committed_refuses(repo):
    with pytest.raises(SystemExit, match="not committed"):
        check_preregistration(repo, "session")


def test_committed_and_clean_passes(repo):
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "prereg")
    check_preregistration(repo, "session")


def test_uncommitted_edit_refuses(repo):
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "prereg")
    (repo / "config" / "preregistration.md").write_text(TEXT + "changed after the fact\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="uncommitted"):
        check_preregistration(repo, "session")


def test_window_mode_mismatch_refuses(repo):
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "prereg")
    with pytest.raises(SystemExit, match="WINDOW_MODE"):
        check_preregistration(repo, "two_day")
