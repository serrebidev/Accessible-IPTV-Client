"""Tests for the release/changelog workflow."""
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))

import release


def test_update_changelog_prepends_readable_release_notes(tmp_path):
    path = tmp_path / "CHANGELOG.md"
    path.write_text(
        "# Changelog\n\nExisting release history.\n",
        encoding="utf-8",
    )

    release.update_changelog(
        "1.2.3",
        "## Fixes\n- fix(accessibility): prevent stale focus\n\n## Other\n- docs: update help\n",
        release_date="2026-07-10",
        path=path,
    )

    content = path.read_text(encoding="utf-8")
    assert content.startswith("# Changelog\n\n")
    assert ("## v1.2.3 - 2026-07-10\n\n"
            "### Bug fixes\n\n- Prevent stale focus\n\n"
            "### Other changes\n\n- Update help\n\n") in content
    assert content.index("## v1.2.3") < content.index("Existing release history.")


def test_update_changelog_without_sections_or_notes(tmp_path):
    path = tmp_path / "CHANGELOG.md"
    path.write_text("# Changelog\n\nOld.\n", encoding="utf-8")
    release.update_changelog("1.0.1", "- fix: a\n- fix: a\n", release_date="2026-01-01", path=path)
    release.update_changelog("1.0.2", "", release_date="2026-01-02", path=path)
    content = path.read_text(encoding="utf-8")
    assert "## v1.0.1 - 2026-01-01\n\n- A\n\n" in content
    assert "## v1.0.2 - 2026-01-02\n\n- No notable changes.\n\n" in content


def test_release_notes_group_commits_under_labels():
    commits = [
        {"subject": "feat: record from the player", "body": ""},
        {"subject": "fix(accessibility): announce focus", "body": ""},
        {"subject": "fix: stop crash", "body": ""},
        {"subject": "fix: stop crash", "body": ""},
        {"subject": "docs(i18n): fix Hungarian guide", "body": ""},
        {"subject": "Merge pull request #1", "body": ""},
        {"subject": "Tidy things", "body": ""},
    ]
    assert release.build_release_notes(commits) == (
        "## Features\n- Record from the player\n\n"
        "## Accessibility\n- Announce focus\n\n"
        "## Bug fixes\n- Stop crash\n\n"
        "## Documentation\n- Fix Hungarian guide\n\n"
        "## Other changes\n- Tidy things"
    )
    assert release.determine_bump(commits) == "minor"
    assert release.build_release_notes([]) == "## Other changes\n- No notable changes."


def test_update_changelog_refuses_duplicate_version(tmp_path):
    path = tmp_path / "CHANGELOG.md"
    path.write_text("# Changelog\n\n## v1.2.3 - 2026-07-10\n", encoding="utf-8")

    with pytest.raises(RuntimeError, match=r"already contains v1\.2\.3"):
        release.update_changelog("1.2.3", "- fix: duplicate", path=path)


def test_build_without_the_user_guide_is_refused(tmp_path):
    with pytest.raises(RuntimeError, match=r"help_datas"):
        release.validate_bundled_user_guide(str(tmp_path))
    guide = tmp_path / "_internal" / "docs" / "help" / "en.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("# User Guide {#user-guide}\n", encoding="utf-8")
    release.validate_bundled_user_guide(str(tmp_path))


def test_build_without_the_changelog_is_refused(tmp_path):
    with pytest.raises(RuntimeError, match=r"main\.spec datas"):
        release.validate_bundled_changelog(str(tmp_path))
    changelog = tmp_path / "_internal" / "CHANGELOG.md"
    changelog.parent.mkdir(parents=True)
    changelog.write_text("# Changelog\n", encoding="utf-8")
    release.validate_bundled_changelog(str(tmp_path))


def test_release_commit_stages_changelog(monkeypatch):
    commands = []
    monkeypatch.setattr(release, "run", lambda command, **_kwargs: commands.append(command))

    release.git_commit_and_tag("1.2.3")

    assert commands[0] == ["git", "add", "app_meta.py", "CHANGELOG.md", "locale"]
    assert commands[1] == ["git", "commit", "-m", "chore(release): v1.2.3"]
    assert commands[2] == ["git", "tag", "v1.2.3"]


def test_body_prose_mentioning_a_section_label_is_not_breaking():
    """v2.0.0 regression: a translation commit whose body mentions the
    "Breaking changes" section label was substring-matched and bumped major.
    Classification must read the subject (and a real footer), not body prose.
    """
    commit = {
        "subject": "i18n(hu): finalize v1.136.0 release-note localization",
        "body": (
            "- two recurring-label corrections (Breaking changes, No notable "
            "changes.)\n- refresh What's New introduction\n"
        ),
    }
    assert release.classify_commit(commit) == "Other"
    assert release.determine_bump([commit]) == "patch"


def test_explicit_breaking_markers_still_classify_as_breaking():
    assert release.classify_commit({"subject": "feat!: drop old config", "body": ""}) == "Breaking"
    assert release.classify_commit({"subject": "chore: x", "body": "BREAKING CHANGE: removed key"}) == "Breaking"
    assert release.classify_commit({"subject": "docs: x", "body": "Breaking changes:\n- removed key"}) == "Breaking"
    assert release.determine_bump([{"subject": "fix!: y", "body": ""}]) == "major"


def test_classification_does_not_read_body_prose_for_other_sections():
    docs = {"subject": "i18n(hu): fix catalogues", "body": "keeps the feature wording intact and bug notes out"}
    assert release.classify_commit(docs) == "Other"
    assert release.classify_commit({"subject": "refactor: tidy", "body": "no feature or bug here"}) == "Other"


def test_release_note_translation_commits_stay_out_of_the_changelog():
    """Issue #27: translating What's New must not create a new bullet."""
    commits = [
        {"subject": "i18n(hu): finish the remaining What's New translations (#26)", "body": "",
         "files": ["locale/hu/LC_MESSAGES/release_notes.po",
                   "locale/hu/LC_MESSAGES/release_notes.mo"]},
        {"subject": "i18n(hu): fix a menu label", "body": "",
         "files": ["locale/hu/LC_MESSAGES/iptvclient.po",
                   "locale/hu/LC_MESSAGES/release_notes.po"]},
        {"subject": "chore: tidy the build", "body": "Changelog: skip", "files": ["build.bat"]},
        {"subject": "chore(deps): update pytest requirement", "body": "", "files": ["requirements-dev.txt"]},
        {"subject": "ci: run on newer servers", "body": "", "files": [".github/dependabot.yml"]},
        {"subject": "fix: label the Cancel buttons", "body": "", "files": ["playlist.py"]},
        {"subject": "docs: no file list", "body": ""},
    ]
    notes = release.build_release_notes(commits)
    assert "What's New translations" not in notes
    assert "Tidy the build" not in notes
    assert "pytest" not in notes and "newer servers" not in notes
    assert "fix a menu label" in notes
    assert "- Label the Cancel buttons" in notes
    assert "- No file list" in notes


def test_release_note_only_commits_alone_give_no_notable_changes():
    commits = [{"subject": "i18n(hu): translate What's New", "body": "",
                "files": ["locale/hu/LC_MESSAGES/release_notes.po"]}]
    assert release.build_release_notes(commits).endswith("No notable changes.")
    assert release.determine_bump(commits) == "patch"


# --------------------------------------------------------------------------- #
# The signature check
# --------------------------------------------------------------------------- #
def test_an_artifact_signed_with_another_certificate_is_refused(monkeypatch):
    """The updater pins one certificate.

    A release that ships an installer signed with another one is refused by
    every installed client, and a published release cannot be taken back.
    """
    monkeypatch.setattr(release, "read_signature", lambda path: ("OTHER0000", "Valid"))
    with pytest.raises(RuntimeError, match="signed with"):
        release.verify_signature("installer.exe", "MYPIN0000")


def test_an_artifact_with_a_broken_signature_is_refused(monkeypatch):
    """A signature that does not match its file (HashMismatch) is not good."""
    monkeypatch.setattr(release, "read_signature", lambda path: ("MYPIN0000", "HashMismatch"))
    with pytest.raises(RuntimeError, match="signature is"):
        release.verify_signature("installer.exe", "MYPIN0000")


def test_the_release_does_not_publish_what_it_has_not_verified(monkeypatch):
    """Nothing is committed, pushed or published before the check."""
    published = []
    calls = []

    monkeypatch.setattr(sys, "argv", ["release.py", "release"])
    monkeypatch.setattr(release, "compute_next_version",
                        lambda: ("v1.2.3", "1.2.3", [], "patch"))
    monkeypatch.setattr(release, "build_release_notes", lambda commits: "## Bug fixes\n- x\n")
    monkeypatch.setattr(release.translation_audit, "require_complete", lambda *a, **k: None)
    monkeypatch.setattr(release, "update_version_file", lambda version: None)
    monkeypatch.setattr(release, "update_changelog", lambda version, notes, **k: None)
    monkeypatch.setattr(release, "sync_translations", lambda: None)
    monkeypatch.setattr(release, "validate_ffmpeg_binary", lambda *a, **k: None)
    monkeypatch.setattr(release, "clean_build_artifacts", lambda: None)
    monkeypatch.setattr(release, "run_pyinstaller", lambda: None)
    monkeypatch.setattr(release, "validate_no_bundled_config", lambda: None)
    monkeypatch.setattr(release, "validate_bundled_user_guide", lambda *a, **k: None)
    monkeypatch.setattr(release, "validate_bundled_changelog", lambda *a, **k: None)
    monkeypatch.setattr(release, "sign_executable", lambda path: None)
    monkeypatch.setattr(release, "get_signing_thumbprint", lambda path: "MYPIN0000")
    monkeypatch.setattr(release, "build_installer", lambda version, **k: "installer.exe")
    monkeypatch.setattr(release, "build_assets", lambda *a, **k: {})
    monkeypatch.setattr(release, "git_commit_and_tag", lambda version: calls.append("commit"))
    monkeypatch.setattr(release, "git_push", lambda version: calls.append("push"))
    monkeypatch.setattr(release, "forgejo_release_create",
                        lambda version, assets: published.append(version))
    monkeypatch.setattr(release, "release_other_platforms", lambda version: None)
    # The installer was signed with another certificate than the app.
    monkeypatch.setattr(
        release, "read_signature",
        lambda path: ("OTHER0000", "Valid") if "installer" in path else ("MYPIN0000", "Valid"),
    )

    with pytest.raises(RuntimeError, match="signed with"):
        release.main()

    assert published == [], "the release was published without a verified signature"
    assert calls == [], "the release was committed or pushed before it was verified"


DEB_NAME = "accessible-iptv-client_1.2.3-1_all.deb"


def _mock_deb_leg(monkeypatch, tmp_path, asset_names):
    """Fake the SSH build, the file transfer and the Forgejo API."""
    monkeypatch.setenv("IPTV_SKIP_MACOS", "1")
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "build_deb_remote.sh").write_text("#!/bin/sh\n")
    monkeypatch.setattr(release, "REPO_ROOT", str(tmp_path))

    class _SshResult:
        stdout = (
            "/tmp/iptv-deb-xxxx/src/dist/release/" + DEB_NAME + "\n"
        ).encode()

    commands = []
    uploads = []
    monkeypatch.setattr(release.subprocess, "run", lambda *a, **k: _SshResult())

    def _fake_run(cmd, **kwargs):
        commands.append(cmd)

        class _Result:
            stdout = ""

        return _Result()

    monkeypatch.setattr(release, "run", _fake_run)
    monkeypatch.setattr(release, "forgejo_release_upload",
                        lambda tag, paths: uploads.append((tag, list(paths))))
    monkeypatch.setattr(release, "forgejo_release_asset_names",
                        lambda tag: list(asset_names))
    return commands, uploads


def test_skipped_macos_still_builds_and_uploads_the_deb(monkeypatch, tmp_path):
    """The Linux .deb is a mandatory leg: skipping macOS must not skip it."""
    commands, uploads = _mock_deb_leg(monkeypatch, tmp_path, [DEB_NAME])

    release.release_other_platforms("1.2.3")

    assert [cmd for cmd in commands if cmd[0] == "gh"] == []
    assert uploads == [("v1.2.3", [os.path.join(
        str(tmp_path), "dist", "release", DEB_NAME)])]


def test_release_without_the_deb_asset_is_refused(monkeypatch, tmp_path):
    """The final check fails a release whose .deb never landed on Forgejo."""
    _mock_deb_leg(monkeypatch, tmp_path,
                  ["AccessibleIPTVClient-Setup-v1.2.3.exe"])

    with pytest.raises(RuntimeError, match=r"no \*_all\.deb asset"):
        release.release_other_platforms("1.2.3")


def test_git_push_targets_the_forgejo_remote(monkeypatch):
    pushes = []
    monkeypatch.setattr(release, "git", lambda *args, **kwargs: "main")
    monkeypatch.setattr(release, "run", lambda cmd, **kwargs: pushes.append(cmd))

    release.git_push("1.2.3")

    assert pushes == [["git", "push", "forgejo", "main"],
                      ["git", "push", "forgejo", "v1.2.3"]]


def test_forgejo_release_create_publishes_with_all_assets(monkeypatch, tmp_path):
    """Draft first, then assets, then publish; only drafts are cleaned."""
    notes = tmp_path / "notes.md"
    notes.write_text("## Bug fixes\n- x\n")
    payloads = {}
    for name in ("app.zip", "app-latest.zip", "setup.exe", "update.json"):
        path = tmp_path / name
        path.write_bytes(b"data")
        payloads[name] = str(path)

    sequence = []

    def _fake_request(method, path, body=None, headers=None):
        payload = json.loads(body) if body else None
        sequence.append((method, path, payload))
        if method == "GET" and path.startswith("/releases/tags/"):
            return {"id": 4140, "draft": True, "assets": []}
        if method == "POST":
            return {"id": 4140, "draft": True}
        return [{"id": 1, "tag_name": "v0.0.0-old", "draft": True},
                {"id": 2, "tag_name": "v1.2.2", "draft": False}]

    def _fake_upload(tag, paths):
        sequence.append(("UPLOAD", tag, list(paths)))

    monkeypatch.setattr(release, "forgejo_release_request", _fake_request)
    monkeypatch.setattr(release, "forgejo_release_upload", _fake_upload)

    release.forgejo_release_create("1.2.3", {
        "asset_path": payloads["app.zip"],
        "latest_path": payloads["app-latest.zip"],
        "installer_path": payloads["setup.exe"],
        "manifest_path": payloads["update.json"],
        "notes_path": str(notes),
    })

    assert sequence == [
        ("POST", "/releases", {"tag_name": "v1.2.3", "name": "v1.2.3",
                               "body": "## Bug fixes\n- x\n", "draft": True}),
        ("UPLOAD", "v1.2.3", [payloads["app.zip"], payloads["app-latest.zip"],
                              payloads["setup.exe"], payloads["update.json"]]),
        ("GET", "/releases/tags/v1.2.3", None),
        ("PATCH", "/releases/4140", {"draft": False}),
        ("GET", "/releases?limit=50&page=1", None),
        ("DELETE", "/releases/1", None),
    ]


def test_forgejo_api_without_a_token_is_refused(monkeypatch):
    monkeypatch.delenv("FORGEJO_TOKEN", raising=False)

    with pytest.raises(RuntimeError, match="FORGEJO_TOKEN"):
        release.forgejo_release_request("GET", "/releases/tags/v1.2.3")


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self._payload


def _stub_urlopen(monkeypatch, outcomes):
    """urlopen replays outcomes: exceptions are raised, bytes are returned."""
    calls, sleeps = [], []
    outcomes = iter(outcomes)

    def urlopen(request, timeout=None):
        calls.append(request)
        outcome = next(outcomes)
        if isinstance(outcome, BaseException):
            raise outcome
        return _FakeResponse(outcome)

    monkeypatch.setenv("FORGEJO_TOKEN", "test-token")
    monkeypatch.setattr(release.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(release.time, "sleep", sleeps.append)
    return calls, sleeps


def test_forgejo_request_retries_url_errors_then_succeeds(monkeypatch):
    import urllib.error
    calls, sleeps = _stub_urlopen(monkeypatch, [
        urllib.error.URLError("timed out"),
        urllib.error.URLError("timed out"),
        b'{"ok": true}',
    ])

    assert release.forgejo_release_request("GET", "/releases/tags/v1.2.3") == {"ok": True}
    assert len(calls) == 3
    assert sleeps == [2, 4]


def test_forgejo_request_does_not_retry_real_http_errors(monkeypatch):
    import urllib.error
    calls, sleeps = _stub_urlopen(monkeypatch, [
        urllib.error.HTTPError("https://x", 404, "Not Found", None, None),
    ])

    with pytest.raises(urllib.error.HTTPError) as excinfo:
        release.forgejo_release_request("GET", "/releases/tags/v9.9.9")
    assert excinfo.value.code == 404
    assert len(calls) == 1
    assert sleeps == []


def test_forgejo_request_retries_a_gateway_error_then_succeeds(monkeypatch):
    import urllib.error
    calls, sleeps = _stub_urlopen(monkeypatch, [
        urllib.error.HTTPError("https://x", 503, "Service Unavailable", None, None),
        b'{"ok": true}',
    ])

    assert release.forgejo_release_request("GET", "/releases/tags/v1.2.3") == {"ok": True}
    assert len(calls) == 2
    assert sleeps == [2]


def test_macos_leg_dispatches_and_waits_on_forgejo(monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.delenv("IPTV_SKIP_MACOS", raising=False)
    deb = "/tmp/x/src/dist/accessible-iptv-client_1.2.3-1_all.deb"
    monkeypatch.setattr(release.subprocess, "run",
                        lambda *a, **k: type("R", (), {"stdout": deb.encode()})())
    monkeypatch.setattr(release, "run", lambda *a, **k: None)
    monkeypatch.setattr(release, "forgejo_release_upload", lambda *a: None)
    monkeypatch.setattr(release.time, "sleep", lambda s: None)
    monkeypatch.setattr(release, "forgejo_release_asset_names",
                        lambda tag: ["a_all.deb", "a-macos-arm64.zip"])
    calls, states = [], iter(["waiting", "running", "success"])

    def api(method, path, body=None, headers=None):
        calls.append((method, path, json.loads(body) if body else None))
        return {"id": 7} if method == "POST" else {"status": next(states)}

    monkeypatch.setattr(release, "forgejo_release_request", api)
    release.release_other_platforms("1.2.3")
    assert calls[0] == ("POST", "/actions/workflows/macos-release.yml/dispatches",
                        {"ref": "main", "inputs": {"release_tag": "v1.2.3"}, "return_run_info": True})
    assert [c[1] for c in calls[1:]] == ["/actions/runs/7"] * 3

    states = iter(["failure"])
    with pytest.raises(RuntimeError, match="ended failure"):
        release.release_other_platforms("1.2.3")
