import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, REPO_ROOT)

import app_meta  # noqa: E402
import release_notes as notes_format  # noqa: E402
import updater  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translation_audit  # noqa: E402

DEFAULT_SIGNTOOL = r"C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64\signtool.exe"
# The one certificate a release may be signed with. Every installed copy
# pins the certificate it was itself signed with, so a build signed by any
# other certificate is rejected by the updater on every machine. Never let
# signtool auto-select (/a): a host with several certificates in its store
# can pick the wrong one (the v1.150.50 host build did exactly that).
PINNED_SIGNING_THUMBPRINT = "FB99DDCECA07B170E0A950F0C780AD899D28D770"
FFMPEG_NAME = "ffmpeg.exe"
BUNDLED_CONFIG_NAME = "iptvclient.conf"
LFS_POINTER_PREFIX = b"version https://git-lfs.github.com/spec/v1"
INSTALLER_SCRIPT = os.path.join(REPO_ROOT, "installer", "AccessibleIPTVClient.iss")
CHANGELOG_PATH = os.path.join(REPO_ROOT, "CHANGELOG.md")


def run(cmd, cwd=REPO_ROOT, check=True, capture_output=False):
    return subprocess.run(
        cmd,
        cwd=cwd,
        check=check,
        capture_output=capture_output,
        text=True,
    )


def git(*args, capture_output=True):
    result = run(["git", *args], capture_output=capture_output)
    return (result.stdout or "").strip()


def parse_version_tag(tag):
    return updater.parse_version(tag)


def find_last_version_tag():
    tag = ""
    try:
        tag = git("describe", "--tags", "--abbrev=0")
    except subprocess.CalledProcessError:
        tag = ""
    if tag and parse_version_tag(tag):
        return tag

    try:
        tags = git(
            "for-each-ref",
            "--merged",
            "HEAD",
            "--sort=-creatordate",
            "--format=%(refname:short)",
            "refs/tags",
        ).splitlines()
    except subprocess.CalledProcessError:
        tags = []

    for candidate in tags:
        if parse_version_tag(candidate):
            return candidate
    return None


def get_commits_since(tag):
    range_ref = f"{tag}..HEAD" if tag else "HEAD"
    # One record per commit: \x1e, subject and body, \x1f, changed file names.
    raw = git(
        "log",
        range_ref,
        "--name-only",
        "--pretty=format:%x1e%s%n%b%x1f",
    )
    commits = []
    for entry in raw.split("\x1e"):
        message, _, names = entry.partition("\x1f")
        message = message.strip()
        if not message:
            continue
        lines = message.splitlines()
        subject = lines[0].strip() if lines else ""
        body = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
        files = [name.strip() for name in names.splitlines() if name.strip()]
        commits.append({"subject": subject, "body": body, "files": files})
    return commits


# Catalogues that hold only What's New translations. A commit touching nothing
# else translates the changelog itself; listing it would add a new untranslated
# bullet each time the previous ones are translated (issue #27).
_NOTES_CATALOGUE = re.compile(r"^locale/[^/]+/LC_MESSAGES/release_notes\.(?:po|mo|pot)$")
_SKIP_FOOTER = re.compile(r"^changelog\s*:\s*(?:skip|none)\s*$", re.IGNORECASE | re.MULTILINE)


def is_changelog_exempt(commit):
    """True for a commit kept in git history but left out of the release notes.

    That is one whose only changes are release-note catalogues or build-server
    settings, an automatic dependency update, or one with an explicit
    ``Changelog: skip`` footer.
    """
    if _SKIP_FOOTER.search(commit.get("body") or ""):
        return True
    # A release commit is never itself a What's New bullet. Normally the
    # version tag points at it, so it falls outside the next release's
    # range; when a tag is deleted and the release re-issued (v1.150.50),
    # it lands inside the range and would surface as a "V1.150.50" bullet.
    if (commit.get("subject") or "").lower().startswith(("chore(release):", "chore(deps", "build(deps")):
        return True
    files = [name.replace("\\", "/") for name in commit.get("files") or ()]
    return bool(files) and all(
        _NOTES_CATALOGUE.match(name) or name.startswith(".github/") for name in files)


def classify_commit(commit):
    subject = commit["subject"]
    lowered = subject.lower()
    # Classification reads the commit subject and a real BREAKING CHANGE
    # footer only. Body prose that merely mentions a section label - for
    # example a translation commit describing the "Breaking changes"
    # heading - must neither classify the commit as Breaking nor bump the
    # major version, so the body is never substring-searched here.
    if re.search(r"^[a-z]+!:", lowered) or "breaking change:" in lowered:
        return "Breaking"
    if re.search(r"^breaking[ _-]?changes?\s*:", commit["body"], re.IGNORECASE | re.MULTILINE):
        return "Breaking"
    match = re.match(r"^([a-z][a-z0-9-]*)(?:\(([^)]*)\))?(?:!)?:", lowered)
    if match:
        c_type, scope = match.group(1), match.group(2) or ""
        # Same priority order as the historical heuristics: feat first,
        # then the accessibility scope, then docs, then fix.
        if c_type == "feat":
            return "Features"
        if scope and re.search(r"accessibility|a11y|nvda", scope):
            return "Accessibility"
        if c_type == "docs":
            return "Documentation"
        if c_type in ("fix", "bugfix"):
            return "Fixes"
        return "Other"
    # Unprefixed subjects keep the historical substring heuristics.
    if lowered.startswith("feat") or "feature" in lowered:
        return "Features"
    if re.match(r"^[a-z]+\((?:accessibility|a11y|nvda)\)", lowered) or lowered.startswith("a11y"):
        return "Accessibility"
    if lowered.startswith("docs"):
        return "Documentation"
    if lowered.startswith("fix") or "fix" in lowered or "bug" in lowered:
        return "Fixes"
    return "Other"


def summarize_commits(commits):
    sections = {key: [] for key in notes_format.SECTION_KEYS}
    for commit in commits:
        subject = commit["subject"]
        if not subject or subject.lower().startswith("merge"):
            continue
        if is_changelog_exempt(commit):
            continue
        sections[classify_commit(commit)].append(subject)
    return sections


def build_release_notes(commits):
    """Release notes grouped under the English section labels, bullets cleaned.

    The same text becomes the Forgejo release body, the update manifest summary
    and the CHANGELOG.md entry, so the update prompt and What's New can
    translate it through the same catalogues.
    """
    sections = summarize_commits(commits)
    localization = re.compile(
        r"^Polish Hungarian localization: (?:docs/help/hu\.md|docs/release-note-translations-[0-9]+\.json"
        r"|locale/hu/LC_MESSAGES/(?:iptvclient|release_notes)\.po)(?: \(#[0-9]+\))?$", re.IGNORECASE)
    polish = "Refine Hungarian menus, help and release notes"
    sections["Other"] = [polish if localization.match(subject) else subject for subject in sections["Other"]]
    output = []
    seen = set()
    for key, label in notes_format.SECTIONS:
        items = []
        for subject in sections[key]:
            item = notes_format.clean_item(subject)
            if item and item.lower() not in seen:
                seen.add(item.lower())
                items.append(item)
        if not items:
            continue
        output.append(f"## {label}")
        output.extend([f"- {item}" for item in items])
        output.append("")
    return ("\n".join(output).strip()
            or f"## Other changes\n- {notes_format.NO_NOTABLE_CHANGES}")


def _changelog_lines(notes):
    """The body of a CHANGELOG.md entry: ``### Label`` groups of bullets."""
    lines = []
    for label, items in notes_format.parse_sections(notes):
        if label:
            lines.extend([f"### {label}", ""])
        lines.extend(f"- {item}" for item in items)
        lines.append("")
    return lines or [f"- {notes_format.NO_NOTABLE_CHANGES}", ""]


def _changelog_header():
    return (
        "# Changelog\n\n"
        "Readable release history for Accessible IPTV Client. New entries are "
        "prepended automatically by `build.bat release`. Older entries were "
        "reconstructed from the [Forgejo mirror](https://git.serrebiradio.com/"
        "serrebi/Accessible-IPTV-Client).\n"
    )


def update_changelog(version, notes, release_date=None, path=None):
    """Prepend a release entry and refuse to overwrite an existing version."""
    path = path or CHANGELOG_PATH
    release_date = release_date or time.strftime("%Y-%m-%d")
    entry_heading = f"## v{version} - {release_date}"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as handle:
            existing = handle.read()
    else:
        existing = _changelog_header()

    if entry_heading in existing or re.search(rf"^## v{re.escape(str(version))}\b", existing, re.M):
        raise RuntimeError(f"CHANGELOG.md already contains v{version}.")

    header = _changelog_header()
    if not existing.startswith("# Changelog\n"):
        raise RuntimeError("CHANGELOG.md must begin with '# Changelog'.")
    body = existing[len(header):] if existing.startswith(header) else existing.split("\n", 1)[1].lstrip("\n")
    lines = [entry_heading, ""] + _changelog_lines(notes)
    entry = "\n".join(lines) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(header + entry + body)


def determine_bump(commits):
    sections = summarize_commits(commits)
    if sections["Breaking"]:
        return "major"
    if sections["Features"]:
        return "minor"
    return "patch"


def bump_version(base, bump):
    major, minor, patch = base
    if bump == "major":
        return major + 1, 0, 0
    if bump == "minor":
        return major, minor + 1, 0
    return major, minor, patch + 1


def format_version(version_tuple):
    return f"{version_tuple[0]}.{version_tuple[1]}.{version_tuple[2]}"


def update_version_file(new_version):
    path = os.path.join(REPO_ROOT, "app_meta.py")
    with open(path, "r", encoding="utf-8") as handle:
        data = handle.read()
    current = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', data)
    if current and current.group(1) == str(new_version):
        return
    updated = re.sub(
        r'APP_VERSION\s*=\s*"[^\"]+"',
        f'APP_VERSION = "{new_version}"',
        data,
    )
    if data == updated:
        raise RuntimeError("Failed to update APP_VERSION in app_meta.py.")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(updated)


def _remove_tree(path: str) -> None:
    if not os.path.isdir(path):
        return

    if os.name == "nt":
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            "Remove-Item -LiteralPath $args[0] -Recurse -Force -ErrorAction Stop",
            path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and not os.path.exists(path):
            return

    def _on_error(func, failed_path, _exc):
        try:
            os.chmod(failed_path, stat.S_IWRITE)
        except Exception:
            # Best-effort: clearing the read-only bit may fail for reasons that
            # do not block deletion. The retry below reports the real error.
            pass
        func(failed_path)

    # onexc replaced the deprecated onerror in Python 3.12; 3.11 is still supported.
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_on_error)
    else:
        shutil.rmtree(path, onerror=_on_error)


def clean_build_artifacts():
    for folder in ("build", "dist"):
        path = os.path.join(REPO_ROOT, folder)
        _remove_tree(path)


def _is_elevated_windows_token():
    if os.name != "nt":
        return False
    try:
        import ctypes

        advapi32 = ctypes.CDLL("Advapi32.dll")
        kernel32 = ctypes.CDLL("kernel32.dll")
        kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        token = ctypes.c_void_p()
        TOKEN_QUERY = 8
        process = ctypes.c_void_p(kernel32.GetCurrentProcess())
        if not advapi32.OpenProcessToken(process, TOKEN_QUERY, ctypes.byref(token)):
            return False
        try:
            elevation_type = ctypes.c_int()
            TokenElevationType = 18
            ok = advapi32.GetTokenInformation(
                token,
                TokenElevationType,
                ctypes.byref(elevation_type),
                ctypes.sizeof(elevation_type),
                ctypes.byref(ctypes.c_int()),
            )
            return bool(ok and elevation_type.value == 2)
        finally:
            kernel32.CloseHandle(token)
    except Exception:
        return False


def _run_pyinstaller_limited():
    task_name = f"AccessibleIPTVClientPyInstaller_{os.getpid()}"
    temp_root = os.path.join(REPO_ROOT, ".build-tasks")
    temp_dir = os.path.join(temp_root, f"pyinstaller-{os.getpid()}-{int(time.time())}")
    os.makedirs(temp_dir, exist_ok=False)
    try:
        stdout_path = os.path.join(temp_dir, "pyinstaller.stdout.log")
        stderr_path = os.path.join(temp_dir, "pyinstaller.stderr.log")
        code_path = os.path.join(temp_dir, "pyinstaller.exitcode")
        batch_path = os.path.join(temp_dir, "run_pyinstaller.bat")
        with open(batch_path, "w", encoding="utf-8", newline="\r\n") as handle:
            handle.write("@echo off\n")
            handle.write(f'cd /d "{REPO_ROOT}"\n')
            handle.write("if errorlevel 1 exit /b %errorlevel%\n")
            handle.write(
                f'"{sys.executable}" -m PyInstaller --noconfirm main.spec '
                f'> "{stdout_path}" 2> "{stderr_path}"\n'
            )
            handle.write("set \"RC=%ERRORLEVEL%\"\n")
            handle.write(f'> "{code_path}" echo %RC%\n')
            handle.write("exit /b %RC%\n")

        task_command = f'"{batch_path}"'
        start_time = time.strftime("%H:%M", time.localtime(time.time() + 60))
        run(
            [
                "schtasks",
                "/Create",
                "/TN",
                task_name,
                "/SC",
                "ONCE",
                "/ST",
                start_time,
                "/TR",
                task_command,
                "/RL",
                "LIMITED",
                "/F",
            ],
            capture_output=True,
        )
        try:
            run(["schtasks", "/Run", "/TN", task_name], capture_output=True)
            deadline = time.time() + 1200
            while not os.path.exists(code_path):
                if time.time() > deadline:
                    raise RuntimeError("Timed out waiting for limited PyInstaller task to finish.")
                time.sleep(1)

            stdout = _read_text_file(stdout_path)
            stderr = _read_text_file(stderr_path)
            if stdout:
                sys.stdout.write(stdout)
                sys.stdout.flush()
            if stderr:
                sys.stderr.write(stderr)
                sys.stderr.flush()

            with open(code_path, "r", encoding="utf-8", errors="replace") as handle:
                returncode = int((handle.read() or "1").strip())
            if returncode != 0:
                raise subprocess.CalledProcessError(returncode, [sys.executable, "-m", "PyInstaller", "--noconfirm", "main.spec"])
        finally:
            run(["schtasks", "/Delete", "/TN", task_name, "/F"], check=False, capture_output=True)
    finally:
        _remove_tree(temp_dir)
        try:
            os.rmdir(temp_root)
        except OSError:
            # Expected when a concurrent build still holds a sibling temp dir;
            # temp_root is disposable either way.
            pass


def _read_text_file(path):
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return handle.read()


def sync_translations():
    """Keep every translation catalogue in step with the source before building.

    Re-extracts the message template from source, merges new strings into each
    ``locale/<lang>/LC_MESSAGES/*.po`` (preserving existing translations), and
    compiles every catalogue to ``.mo`` so the build always bundles up-to-date
    translations. New source strings that lack a translation fall back to
    English until a translator fills them in.

    The release-notes catalogues are refreshed from the CHANGELOG.md entry
    written just before this runs: the new release's bullets join them and the
    release that fell out of the window retires. Those catalogues are allowed
    to be incomplete, so this never blocks a release.
    """
    import i18n_tools

    print("Syncing translation catalogues...")
    messages = i18n_tools.cmd_extract()
    i18n_tools.cmd_update(messages)
    i18n_tools.cmd_notes(CHANGELOG_PATH)
    i18n_tools.cmd_compile()


def run_pyinstaller():
    if _is_elevated_windows_token():
        _run_pyinstaller_limited()
        return
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "main.spec"])


def is_git_lfs_pointer(path):
    try:
        with open(path, "rb") as handle:
            return handle.read(len(LFS_POINTER_PREFIX)) == LFS_POINTER_PREFIX
    except OSError:
        return False


def validate_ffmpeg_binary(path=None):
    path = path or os.path.join(REPO_ROOT, FFMPEG_NAME)
    label = os.path.relpath(path, REPO_ROOT)
    if not os.path.isfile(path):
        raise RuntimeError(f"{label} was not found; the build cannot include FFmpeg.")

    size = os.path.getsize(path)
    if is_git_lfs_pointer(path):
        raise RuntimeError(
            f"{label} is a Git LFS pointer, not a runnable FFmpeg binary. "
            "Run: git lfs pull --include=ffmpeg.exe"
        )
    if size < 1024 * 1024:
        raise RuntimeError(
            f"{label} is unexpectedly small ({size} bytes); refusing to ship a broken FFmpeg binary."
        )

    kwargs = {
        "cwd": REPO_ROOT,
        "check": False,
        "capture_output": True,
        "text": True,
    }
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    result = subprocess.run([path, "-version"], **kwargs)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"{label} failed to execute as FFmpeg: {detail}")

    first_line = (result.stdout or result.stderr or "").splitlines()
    if not first_line or "ffmpeg version" not in first_line[0].lower():
        raise RuntimeError(f"{label} did not report an FFmpeg version.")


def validate_no_bundled_config(dist_dir=None):
    dist_dir = dist_dir or os.path.join(REPO_ROOT, "dist", "iptvclient")
    if not os.path.isdir(dist_dir):
        return
    matches = []
    for root, _, files in os.walk(dist_dir):
        for filename in files:
            if filename.lower() == BUNDLED_CONFIG_NAME:
                matches.append(os.path.relpath(os.path.join(root, filename), REPO_ROOT))
    if matches:
        raise RuntimeError(
            "Refusing to ship a bundled iptvclient.conf. Remove it from PyInstaller datas: "
            + ", ".join(matches)
        )


def validate_bundled_user_guide(dist_dir=None):
    """The in-app User Guide must ship: without it F1 can only say it is missing."""
    dist_dir = dist_dir or os.path.join(REPO_ROOT, "dist", "iptvclient")
    guide = os.path.join(dist_dir, "_internal", "docs", "help", "en.md")
    if not os.path.isfile(guide):
        raise RuntimeError(
            f"{os.path.relpath(guide, REPO_ROOT)} is missing from the build; "
            "check help_datas in main.spec."
        )


def validate_bundled_changelog(dist_dir=None):
    """The Help > What's New window must have the release history to display."""
    dist_dir = dist_dir or os.path.join(REPO_ROOT, "dist", "iptvclient")
    changelog = os.path.join(dist_dir, "_internal", "CHANGELOG.md")
    if not os.path.isfile(changelog):
        raise RuntimeError(
            f"{os.path.relpath(changelog, REPO_ROOT)} is missing from the build; "
            "check main.spec datas."
        )


def sign_executable(exe_path):
    signtool = os.environ.get("SIGNTOOL_PATH", DEFAULT_SIGNTOOL)
    if not os.path.exists(signtool):
        raise RuntimeError(f"signtool.exe not found at: {signtool}")
    run(
        [
            signtool,
            "sign",
            "/fd",
            "SHA256",
            "/tr",
            "http://timestamp.digicert.com",
            "/td",
            "SHA256",
            "/sha1",
            PINNED_SIGNING_THUMBPRINT,
            exe_path,
        ]
    )


def get_signing_thumbprint(exe_path):
    """The certificate the release pins.

    The override is what the updater is told to expect; the file's own
    certificate is what :func:`read_signature` returns.
    """
    override = os.environ.get("SIGN_CERT_THUMBPRINT", "").strip()
    thumbprint = override or read_signature(exe_path)[0]
    if thumbprint.replace(" ", "").upper() != PINNED_SIGNING_THUMBPRINT:
        raise RuntimeError(
            f"Signing certificate {thumbprint} is not the pinned release "
            f"certificate {PINNED_SIGNING_THUMBPRINT}; installed copies "
            "would reject this build. Refusing to release.")
    return thumbprint


def read_signature(path):
    """The signing certificate and the signature status of a file.

    Returns ``(thumbprint, status)`` as PowerShell sees them: the certificate
    the file carries, and the status of the signature itself.
    """
    powershell = "powershell"
    clean_env = os.environ.copy()
    if os.name == "nt":
        system_root = os.environ.get("SYSTEMROOT", r"C:\Windows")
        candidate = os.path.join(
            system_root,
            "System32",
            "WindowsPowerShell",
            "v1.0",
            "powershell.exe",
        )
        if os.path.exists(candidate):
            powershell = candidate
        for key in list(clean_env.keys()):
            upper = key.upper()
            if "PSMODULE" in upper or "POWERSHELL" in upper:
                clean_env.pop(key, None)
        clean_env["PSModulePath"] = os.path.join(
            system_root,
            "System32",
            "WindowsPowerShell",
            "v1.0",
            "Modules",
        )

    literal_path = os.path.abspath(path).replace("'", "''")
    result = subprocess.run(
        [
            powershell,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            (
                "$ErrorActionPreference = 'Stop'; "
                f"$sig = Get-AuthenticodeSignature -LiteralPath '{literal_path}'; "
                "if (-not $sig.SignerCertificate) { throw 'No signer certificate found.' }; "
                "\"$($sig.SignerCertificate.Thumbprint)|$($sig.Status)\""
            ),
        ],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
        env=clean_env,
    )
    thumbprint, _, status = (result.stdout or "").strip().partition("|")
    if result.returncode != 0 or not thumbprint:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(
            "Failed to read signing thumbprint from signed executable."
            + (f" {detail}" if detail else "")
        )
    return thumbprint, status.strip()


# A good signature whose certificate is not in the local store reads as one of
# these; the workflow that checks the signatures accepts the same list.
_TRUSTED_SIGNATURE_STATUSES = ("Valid", "UnknownError", "NotTrusted")


def verify_signature(path, expected_thumbprint):
    """The artifact must carry the certificate the updater pins.

    The updater refuses an update whose file carries another certificate, so
    a release that shipped an installer signed with a different one would be
    rejected by every installed client. The check has to happen before the
    release is published: a published release cannot be taken back.
    """
    thumbprint, status = read_signature(path)
    if status not in _TRUSTED_SIGNATURE_STATUSES:
        raise RuntimeError(f"{os.path.basename(path)} signature is {status}.")
    wanted = str(expected_thumbprint or "").replace(" ", "").upper()
    if thumbprint.replace(" ", "").upper() != wanted:
        raise RuntimeError(
            f"{os.path.basename(path)} is signed with {thumbprint}, "
            f"but the release pins {expected_thumbprint}.")


def zip_folder(source_dir, zip_path):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(source_dir):
            for filename in files:
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, source_dir)
                zipf.write(full_path, rel_path)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def find_inno_setup_compiler():
    override = os.environ.get("INNO_SETUP_COMPILER") or os.environ.get("ISCC_PATH")
    if override and os.path.isfile(override):
        return override

    candidates = []
    local_appdata = os.environ.get("LOCALAPPDATA")
    program_files = os.environ.get("ProgramFiles")
    program_files_x86 = os.environ.get("ProgramFiles(x86)")
    for base in (local_appdata, program_files, program_files_x86):
        if not base:
            continue
        for version in ("6", "7"):
            candidates.append(os.path.join(base, "Programs", f"Inno Setup {version}", "ISCC.exe"))
            candidates.append(os.path.join(base, f"Inno Setup {version}", "ISCC.exe"))

    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            return candidate

    found = shutil.which("ISCC.exe") or shutil.which("iscc")
    if found:
        return found

    if os.name == "nt":
        result = subprocess.run(
            ["where", "ISCC.exe"],
            cwd=REPO_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        for line in (result.stdout or "").splitlines():
            candidate = line.strip()
            if candidate and os.path.isfile(candidate):
                return candidate
    return None


def build_installer(version, compiler=None):
    compiler = compiler or find_inno_setup_compiler()
    if not compiler:
        raise RuntimeError(
            "Inno Setup compiler ISCC.exe was not found. Install Inno Setup 6/7, "
            "add ISCC.exe to PATH, or set INNO_SETUP_COMPILER."
        )
    dist_dir = os.path.join(REPO_ROOT, "dist", "iptvclient")
    if not os.path.isdir(dist_dir):
        raise RuntimeError("Build output not found at dist\\iptvclient.")
    if not os.path.isfile(INSTALLER_SCRIPT):
        raise RuntimeError("Installer script not found at installer\\AccessibleIPTVClient.iss.")

    assets_dir = os.path.join(REPO_ROOT, "dist", "release")
    ensure_dir(assets_dir)
    installer_filename = app_meta.INSTALLER_ASSET_TEMPLATE.format(
        app=app_meta.APP_NAME,
        version=version,
    )
    installer_path = os.path.join(assets_dir, installer_filename)
    if os.path.exists(installer_path):
        os.remove(installer_path)

    print(f"Building Windows installer with {compiler}...")
    run([
        compiler,
        f"/DMyAppVersion={version}",
        f"/DSourceDir={dist_dir}",
        f"/DOutputDir={assets_dir}",
        INSTALLER_SCRIPT,
    ])
    if not os.path.isfile(installer_path):
        raise RuntimeError(f"Installer output was not created at {installer_path}.")
    if os.path.getsize(installer_path) < 1024 * 1024:
        raise RuntimeError(f"Installer output is unexpectedly small: {installer_path}.")
    return installer_path

def build_assets(version, release_notes, signing_thumbprint=None, installer_path=None):
    dist_dir = os.path.join(REPO_ROOT, "dist", "iptvclient")
    if not os.path.isdir(dist_dir):
        raise RuntimeError("Build output not found at dist\\iptvclient.")

    assets_dir = os.path.join(REPO_ROOT, "dist", "release")
    ensure_dir(assets_dir)

    asset_filename = app_meta.UPDATE_ASSET_TEMPLATE.format(app=app_meta.APP_NAME, version=version)
    asset_path = os.path.join(assets_dir, asset_filename)
    zip_folder(dist_dir, asset_path)

    latest_filename = app_meta.UPDATE_ASSET_LATEST.format(app=app_meta.APP_NAME)
    latest_path = os.path.join(assets_dir, latest_filename)
    shutil.copy2(asset_path, latest_path)

    asset_sha = sha256_file(asset_path)
    download_url = (
        f"https://{app_meta.FORGEJO_HOST}/{app_meta.FORGEJO_OWNER}/{app_meta.FORGEJO_REPO}"
        f"/releases/download/v{version}/{asset_filename}"
    )
    installer_filename = None
    installer_download_url = None
    installer_sha = None
    if installer_path:
        installer_filename = os.path.basename(installer_path)
        installer_sha = sha256_file(installer_path)
        installer_download_url = (
            f"https://{app_meta.FORGEJO_HOST}/{app_meta.FORGEJO_OWNER}/{app_meta.FORGEJO_REPO}"
            f"/releases/download/v{version}/{installer_filename}"
        )
    summary = updater.summarize_release_notes(release_notes)
    manifest_data = updater.build_manifest(
        version=version,
        asset_filename=asset_filename,
        download_url=download_url,
        sha256=asset_sha,
        release_notes_summary=summary,
        signing_thumbprint=signing_thumbprint,
        installer_asset_filename=installer_filename,
        installer_download_url=installer_download_url,
        installer_sha256=installer_sha,
    )
    manifest_path = os.path.join(assets_dir, app_meta.UPDATE_MANIFEST_NAME)
    with open(manifest_path, "w", encoding="utf-8") as handle:
        handle.write(json_dump(manifest_data))

    notes_path = os.path.join(assets_dir, "release_notes.md")
    with open(notes_path, "w", encoding="utf-8") as handle:
        handle.write(release_notes)

    return {
        "asset_path": asset_path,
        "latest_path": latest_path,
        "manifest_path": manifest_path,
        "notes_path": notes_path,
        "installer_path": installer_path,
    }

def json_dump(payload):
    return json.dumps(payload, indent=2)


def git_commit_and_tag(version):
    run(["git", "add", "app_meta.py", "CHANGELOG.md", "locale"])
    run(["git", "commit", "-m", f"chore(release): v{version}"])
    run(["git", "tag", f"v{version}"])


def git_push(version):
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    run(["git", "push", "forgejo", branch])
    run(["git", "push", "forgejo", f"v{version}"])


def forgejo_release_create(version, assets):
    tag = f"v{version}"
    with open(assets["notes_path"], encoding="utf-8") as handle:
        body = handle.read()
    # Draft first: a failed asset upload must never leave a published release.
    forgejo_release_request(
        "POST", "/releases",
        body=json.dumps({
            "tag_name": tag, "name": tag, "body": body, "draft": True,
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    release_assets = [assets["asset_path"], assets["latest_path"]]
    if assets.get("installer_path"):
        release_assets.append(assets["installer_path"])
    release_assets.append(assets["manifest_path"])
    forgejo_release_upload(tag, release_assets)
    ensure_release_published_latest(version)
    delete_draft_releases()


LINUX_BUILD_HOST = os.environ.get("LINUX_BUILD_HOST", "wsl-build")
FORGEJO_API = (
    f"https://{app_meta.FORGEJO_HOST}/api/v1/repos/"
    f"{app_meta.FORGEJO_OWNER}/{app_meta.FORGEJO_REPO}"
)


def forgejo_release_request(method, path, body=None, headers=None):
    """One authenticated Forgejo release-API call, returning the parsed JSON."""
    token = os.environ.get("FORGEJO_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "FORGEJO_TOKEN is not set; the release cannot reach the Forgejo API. "
            "The token lives in /root/forgejo-muse-token.txt on the Linux build host."
        )
    request = urllib.request.Request(
        FORGEJO_API + path,
        data=body,
        headers={"Authorization": f"token {token}", **dict(headers or {})},
        method=method,
    )
    # Transient gateway failures (502/503/504, dropped connections, timeouts)
    # are retried: a single mid-upload timeout otherwise strands a partial
    # release (v1.150.64, Forgejo run 187). Real errors fail immediately.
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                raw = response.read().decode()
            return json.loads(raw) if raw.strip() else None
        except urllib.error.HTTPError as error:
            if method == "POST" and attempt and error.code == 409:
                recovered = _reconcile_forgejo_post(path, body)
                if recovered is not None:
                    return recovered
            if error.code not in (502, 503, 504):
                raise
            last_error = error
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            last_error = error
        if method == "POST":
            # A lost response is not evidence that creation failed. Never
            # redispatch workflows; release/asset creation can be reconciled.
            if path != "/releases" and not re.fullmatch(r"/releases/\d+/assets\?name=.+", path):
                raise last_error
            recovered = _reconcile_forgejo_post(path, body)
            if recovered is not None:
                return recovered
        if attempt < 2:
            time.sleep(2 * (attempt + 1))
    raise last_error


def _reconcile_forgejo_post(path, body):
    """Read back an ambiguously committed creation before permitting a retry."""
    if path == "/releases":
        wanted = json.loads(body)
        try:
            found = forgejo_release_request("GET", "/releases/tags/" + urllib.parse.quote(wanted["tag_name"], safe=""))
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            raise
        if any(found.get(key) != wanted.get(key) for key in ("tag_name", "name", "body", "draft")):
            raise RuntimeError("The release already exists with different metadata; refusing to replace it.")
        return found
    asset_path, query = path.split("?", 1)
    name = urllib.parse.parse_qs(query)["name"][0]
    assets = forgejo_release_request("GET", asset_path)
    matches = [asset for asset in assets if asset.get("name") == name]
    if not matches:
        return None
    if len(matches) != 1:
        raise RuntimeError("Several assets have the upload name; manual inspection is required.")
    asset = matches[0]
    boundary = body.split(b"\r\n", 1)[0]
    suffix = b"\r\n" + boundary + b"--\r\n"
    payload = body.split(b"\r\n\r\n", 1)[1][:-len(suffix)]
    if not body.endswith(suffix) or asset.get("size") != len(payload):
        raise RuntimeError("The existing release asset does not match the upload size.")
    url = asset.get("browser_download_url", "")
    origin = urllib.parse.urlsplit(FORGEJO_API)

    def same_origin(target):
        parsed = urllib.parse.urlsplit(target)
        return (parsed.scheme, parsed.netloc) == (origin.scheme, origin.netloc)

    if not same_origin(url):
        raise RuntimeError("Cannot verify a release asset outside the Forgejo origin.")

    class OriginOnlyRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, hdrs, newurl):
            if not same_origin(newurl):
                raise RuntimeError("Refusing to forward Forgejo credentials to another origin.")
            return super().redirect_request(req, fp, code, msg, hdrs, newurl)

    request = urllib.request.Request(url, headers={"Authorization": "token " + os.environ["FORGEJO_TOKEN"].strip()})
    digest = hashlib.sha256()
    total = 0
    with urllib.request.build_opener(OriginOnlyRedirect()).open(request, timeout=180) as response:
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > len(payload):
                raise RuntimeError("The remote asset is larger than the upload.")
            digest.update(chunk)
    if total != len(payload) or digest.digest() != hashlib.sha256(payload).digest():
        raise RuntimeError("The existing release asset has different contents; refusing to overwrite it.")
    return asset


def forgejo_release_upload(tag, local_paths):
    """Attach files to the Forgejo release, replacing same-name assets."""
    release = forgejo_release_request("GET", f"/releases/tags/{tag}")
    release_id = release["id"]
    existing = {asset["name"]: asset["id"] for asset in release.get("assets", [])}
    for local_path in local_paths:
        name = os.path.basename(local_path)
        if name in existing:
            print(f"Replacing existing {name} on {tag}...")
            forgejo_release_request(
                "DELETE", f"/releases/{release_id}/assets/{existing[name]}")
        with open(local_path, "rb") as handle:
            payload = handle.read()
        # Forgejo only accepts the file in a multipart field named "attachment".
        boundary = "----iptvReleaseUpload9x7"
        framed = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="attachment"; filename="{name}"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n"
        ).encode() + payload + f"\r\n--{boundary}--\r\n".encode()
        forgejo_release_request(
            "POST",
            f"/releases/{release_id}/assets?name={urllib.parse.quote(name)}",
            body=framed,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        print(f"Uploaded {name} to {tag}.")


def forgejo_release_asset_names(tag):
    release = forgejo_release_request("GET", f"/releases/tags/{tag}")
    return [asset["name"] for asset in release.get("assets", [])]


def release_other_platforms(version):
    """The host's Linux and macOS half: .deb over SSH, macOS on Forgejo's Mac runner.

    The Linux .deb is a mandatory leg of every release. It is built and
    uploaded to the Forgejo release first, so a macOS failure can never
    leave a release without it. Set IPTV_SKIP_MACOS=1 while no macOS
    builder exists; the skip is loud and the .deb check still runs.

    cloud-release.yml has its own jobs for both, so this is skipped there.
    """
    if os.environ.get("GITHUB_ACTIONS"):
        return
    tag = f"v{version}"
    print(f"Building the .deb for {tag} on {LINUX_BUILD_HOST}...")
    with open(os.path.join(REPO_ROOT, "tools", "build_deb_remote.sh"), "rb") as script:
        result = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", LINUX_BUILD_HOST, "bash", "-s", "--", tag],
            stdin=script, stdout=subprocess.PIPE, check=True,
        )
    remote_deb = result.stdout.decode().strip().splitlines()[-1]
    local_deb = os.path.join(REPO_ROOT, "dist", "release", os.path.basename(remote_deb))
    run(["scp", "-o", "BatchMode=yes", f"{LINUX_BUILD_HOST}:{remote_deb}", local_deb])
    run(["ssh", "-o", "BatchMode=yes", LINUX_BUILD_HOST, "rm -rf -- " + remote_deb.split("/src/")[0]])
    forgejo_release_upload(tag, [local_deb])

    skip_macos = os.environ.get("IPTV_SKIP_MACOS", "").strip().lower() in ("1", "true", "yes")
    if skip_macos:
        print(f"WARNING: skipping the macOS build for {tag} (IPTV_SKIP_MACOS is set); "
              "this release ships Windows and Linux only.")
    else:
        # Forgejo's Mac runner builds it; return_run_info hands back the run id.
        run_id = forgejo_release_request(
            "POST", "/actions/workflows/macos-release.yml/dispatches",
            body=json.dumps({"ref": "main", "inputs": {"release_tag": tag},
                             "return_run_info": True}).encode(),
            headers={"Content-Type": "application/json"},
        )["id"]
        print(f"Waiting for the macOS build (Forgejo run {run_id})...")
        deadline = time.monotonic() + 90 * 60
        while True:
            status = forgejo_release_request("GET", f"/actions/runs/{run_id}")["status"]
            if status not in ("waiting", "running", "blocked", "unknown"):
                break
            if time.monotonic() > deadline:
                raise RuntimeError(f"macOS build run {run_id} for {tag} still {status} after 90 minutes.")
            time.sleep(30)
        if status != "success":
            raise RuntimeError(f"macOS build run {run_id} for {tag} ended {status}.")

    names = forgejo_release_asset_names(tag)
    required = ["_all.deb"] if skip_macos else ["_all.deb", "-macos-arm64.zip"]
    for suffix in required:
        if not any(name.endswith(suffix) for name in names):
            raise RuntimeError(f"{tag} has no *{suffix} asset.")


def ensure_release_published_latest(version):
    """Publish the release; Forgejo serves the newest published one as latest."""
    tag = f"v{version}"
    item = forgejo_release_request("GET", f"/releases/tags/{tag}")
    if item.get("draft"):
        forgejo_release_request(
            "PATCH", f"/releases/{item['id']}",
            body=json.dumps({"draft": False}).encode(),
            headers={"Content-Type": "application/json"},
        )


def delete_draft_releases():
    """Delete every draft release record. Git tags are left untouched."""
    page = 1
    while True:
        batch = forgejo_release_request(
            "GET", f"/releases?limit=50&page={page}")
        if not batch:
            break
        for item in batch:
            if item.get("draft") and item.get("tag_name"):
                print(f"Deleting draft release {item['tag_name']}...")
                forgejo_release_request("DELETE", f"/releases/{item['id']}")
        if len(batch) < 50:
            break
        page += 1


def ensure_release_state(tag):
    """Re-assert published, draft-free state for one release tag.

    build_exe.bat runs this after release.py as a safety net.
    """
    version = tag[1:] if tag.startswith("v") else tag
    ensure_release_published_latest(version)
    delete_draft_releases()


def print_dry_run(version, tag, bump, assets):
    print("Dry run summary:")
    print(f"- last_tag: {tag or 'none'}")
    print(f"- bump: {bump}")
    print(f"- next_version: {version}")
    print("- build: pyinstaller --noconfirm main.spec")
    print(f"- sign: {app_meta.EXE_NAME}")
    print(f"- zip: {assets['asset_path']}")
    print(f"- installer: {assets['installer_path']}")
    print(f"- manifest: {assets['manifest_path']}")
    print(f"- release: forgejo release create v{version} (draft, upload, publish) ...")


def compute_next_version():
    tag = find_last_version_tag()
    base_version = None
    if tag:
        base_version = parse_version_tag(tag)

    if not base_version:
        base_version = parse_version_tag(app_meta.APP_VERSION) or (1, 4, 2)

    commits = get_commits_since(tag)
    bump = determine_bump(commits)
    next_version = bump_version(base_version, bump)
    return tag, format_version(next_version), commits, bump


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["release", "build", "dry-run"])
    args = parser.parse_args()

    if args.mode == "release":
        tag, next_version, commits, bump = compute_next_version()
        release_notes = build_release_notes(commits)
        # Before any file changes: every language except Hungarian must be
        # fully translated, including the bullets of this release.
        translation_audit.require_complete(next_version, release_notes)
        update_version_file(next_version)
        update_changelog(next_version, release_notes)
        sync_translations()
        # Hungarian is maintained separately. Report missing final bullets
        # (including the merge suffix) without changing the release policy.
        import check_hungarian_notes
        for missing in check_hungarian_notes.problems():
            print("Missing Hungarian release note:", missing)
        validate_ffmpeg_binary()
        clean_build_artifacts()
        run_pyinstaller()
        exe_path = os.path.join(REPO_ROOT, "dist", "iptvclient", app_meta.EXE_NAME)
        validate_ffmpeg_binary(os.path.join(REPO_ROOT, "dist", "iptvclient", "_internal", FFMPEG_NAME))
        validate_no_bundled_config()
        validate_bundled_user_guide()
        validate_bundled_changelog()
        sign_executable(exe_path)
        signing_thumbprint = get_signing_thumbprint(exe_path)
        # The updater pins this certificate: an artifact signed with another
        # one is refused by every installed client, and a release that is
        # published before it is checked cannot be taken back.
        verify_signature(exe_path, signing_thumbprint)
        installer_path = build_installer(next_version)
        sign_executable(installer_path)
        verify_signature(installer_path, signing_thumbprint)
        assets = build_assets(next_version, release_notes, signing_thumbprint, installer_path=installer_path)
        git_commit_and_tag(next_version)
        git_push(next_version)
        forgejo_release_create(next_version, assets)
        release_other_platforms(next_version)
        return

    if args.mode == "build":
        release_notes = "## Other changes\n- Local build."
        sync_translations()
        validate_ffmpeg_binary()
        clean_build_artifacts()
        run_pyinstaller()
        exe_path = os.path.join(REPO_ROOT, "dist", "iptvclient", app_meta.EXE_NAME)
        validate_ffmpeg_binary(os.path.join(REPO_ROOT, "dist", "iptvclient", "_internal", FFMPEG_NAME))
        validate_no_bundled_config()
        validate_bundled_user_guide()
        validate_bundled_changelog()
        sign_executable(exe_path)
        signing_thumbprint = get_signing_thumbprint(exe_path)
        verify_signature(exe_path, signing_thumbprint)
        installer_path = None
        compiler = find_inno_setup_compiler()
        if compiler:
            installer_path = build_installer(app_meta.APP_VERSION, compiler=compiler)
            sign_executable(installer_path)
            verify_signature(installer_path, signing_thumbprint)
        else:
            print("Inno Setup compiler not found; skipping local installer build.")
        build_assets(app_meta.APP_VERSION, release_notes, signing_thumbprint, installer_path=installer_path)
        return

    if args.mode == "dry-run":
        tag, next_version, commits, bump = compute_next_version()
        release_notes = build_release_notes(commits)
        assets = {
            "asset_path": os.path.join(REPO_ROOT, "dist", "release", "asset.zip"),
            "installer_path": os.path.join(REPO_ROOT, "dist", "release", app_meta.INSTALLER_ASSET_TEMPLATE.format(app=app_meta.APP_NAME, version=next_version)),
            "manifest_path": os.path.join(REPO_ROOT, "dist", "release", app_meta.UPDATE_MANIFEST_NAME),
        }
        print_dry_run(next_version, tag, bump, assets)
        print("")
        print(release_notes)
        print("")
        translation_audit.report(translation_audit.run_audit(next_version, release_notes))


if __name__ == "__main__":
    main()
