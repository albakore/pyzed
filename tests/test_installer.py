"""The installers of Pyzed Design: the Linux install.sh, the Windows setup script and the update hand-off."""

import hashlib
import os
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from pyzed import updater

ROOT = Path(__file__).resolve().parent.parent
INSTALL_SH = ROOT / "docs" / "public" / "install.sh"
ISS = ROOT / "installer" / "windows" / "pyzed-design.iss"

linux_only = pytest.mark.skipif(not sys.platform.startswith("linux") or not shutil.which("sh"),
                                reason="install.sh is for Linux")


def _release(folder: Path, arch: str, checksum: bool = True) -> Path:
    """A fake release folder: the app zip (as build_designer.py makes it) and its SHA256SUMS."""
    folder.mkdir()
    archive = folder / f"pyzed-design-linux-{arch}.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        for name, mode in (("Pyzed Design/Pyzed Design", 0o755), ("Pyzed Design/uv", 0o755),
                           ("Pyzed Design/_internal/base_library.zip", 0o644)):
            info = zipfile.ZipInfo(name)
            info.external_attr = (stat.S_IFREG | mode) << 16
            zf.writestr(info, "#!/bin/sh\necho pyzed\n")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest() if checksum else "0" * 64
    (folder / "SHA256SUMS").write_text(f"{digest}  {archive.name}\n")
    return folder


def _run(tmp_path: Path, release: Path, *args: str) -> subprocess.CompletedProcess:
    home = tmp_path / "home"
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "XDG_DATA_HOME": str(home / ".local" / "share"),
           "PYZED_DOWNLOAD_URL": release.as_uri()}
    return subprocess.run(["sh", str(INSTALL_SH), *args], env=env, capture_output=True, text=True, timeout=60)


def _arch() -> str:
    return "aarch64" if os.uname().machine in ("aarch64", "arm64") else "x86_64"


@linux_only
def test_install_sh_installs_links_and_uninstalls(tmp_path):
    if not shutil.which("curl") and not shutil.which("wget"):
        pytest.skip("needs curl or wget")
    release = _release(tmp_path / "release", _arch())
    done = _run(tmp_path, release)
    assert done.returncode == 0, done.stderr
    share = tmp_path / "home" / ".local" / "share"
    app = share / "pyzed-design" / "Pyzed Design"
    exe = app / "Pyzed Design"
    assert exe.is_file() and os.access(exe, os.X_OK) and os.access(app / "uv", os.X_OK)
    link = tmp_path / "home" / ".local" / "bin" / "pyzed-design"
    assert link.is_symlink() and link.resolve() == exe.resolve()
    desktop = (share / "applications" / "dev.pyzed.design.desktop").read_text()
    assert f'Exec="{exe}" %f' in desktop and "application/x-pyzed-form" in desktop
    assert "*.pzform" in (share / "mime" / "packages" / "dev.pyzed.design.xml").read_text()
    # the folder the app updates itself in is the user's
    assert os.access(app.parent, os.W_OK)

    again = _run(tmp_path, release)  # reinstalling replaces the app
    assert again.returncode == 0 and not (app.parent / "Pyzed Design.old").exists()

    (app.parent / "Another app").mkdir()  # PYZED_INSTALL_DIR may be a folder with more apps
    gone = _run(tmp_path, release, "--uninstall")
    assert gone.returncode == 0 and not app.exists() and not link.exists()
    assert (app.parent / "Another app").is_dir()
    (app.parent / "Another app").rmdir()
    assert _run(tmp_path, release, "--uninstall").returncode == 0 and not app.parent.exists()


@linux_only
def test_install_sh_refuses_a_corrupt_download(tmp_path):
    if not shutil.which("curl") and not shutil.which("wget"):
        pytest.skip("needs curl or wget")
    release = _release(tmp_path / "release", _arch(), checksum=False)
    done = _run(tmp_path, release)
    assert done.returncode != 0 and "corrupt" in done.stderr
    assert not (tmp_path / "home" / ".local" / "share" / "pyzed-design" / "Pyzed Design").exists()


def test_install_sh_is_valid_posix_shell():
    if not shutil.which("sh"):
        pytest.skip("needs sh")
    assert subprocess.run(["sh", "-n", str(INSTALL_SH)]).returncode == 0


def test_windows_setup_matches_the_designer():
    from pyzed.designer import updates

    text = ISS.read_text(encoding="utf-8")
    # per user, no admin rights: the app can replace its own folder when it updates
    assert "PrivilegesRequired=lowest" in text and r"DefaultDirName={autopf}\{#AppName}" in text
    # the uninstall entry the designer refreshes after a self-update is this AppId's
    app_id = text.split("AppId={{", 1)[1].split("}", 1)[0]
    assert f"{{{app_id}}}_is1" in updates.WINDOWS_UNINSTALL_KEY
    assert "unins*" in updates.INSTALLER_FILES and ".pzform" in text


@pytest.mark.skipif(os.name == "nt", reason="POSIX swap script")
def test_swap_script_keeps_the_uninstaller(tmp_path, monkeypatch):
    monkeypatch.setattr(updater.subprocess, "Popen", lambda *a, **kw: None)
    old, new = tmp_path / "app", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    (old / "unins000.exe").write_text("uninstaller")
    script = updater.replace_on_exit(new, old, relaunch=False, keep=("unins*",))
    monkeypatch.undo()
    text = script.read_text().replace(f"kill -0 {os.getpid()}", "false")
    script.write_text(text)
    subprocess.run(["/bin/sh", str(script)], check=True, timeout=30)
    assert (old / "unins000.exe").read_text() == "uninstaller" and not new.exists()
    assert not (tmp_path / "app.old").exists()


def _windows_swap(tmp_path, monkeypatch, **kw):
    """Writes the Windows swap script for ``tmp_path/new`` -> ``tmp_path/app`` and runs it (without waiting for
    this process to exit); returns the finished process, with its output."""
    monkeypatch.setattr(updater.subprocess, "Popen", lambda *a, **kw: None)
    script = updater.replace_on_exit(tmp_path / "new", tmp_path / "app", relaunch=False, **kw)
    monkeypatch.undo()
    lines = [line for line in script.read_text().splitlines() if not line.startswith("tasklist ")]
    script.write_text("\r\n".join(lines) + "\r\n")
    done = subprocess.run(["cmd", "/c", str(script)], timeout=60, capture_output=True, text=True, errors="replace",
                          check=False)
    script.unlink(missing_ok=True)
    script.with_suffix(".log").unlink(missing_ok=True)
    return done


@pytest.mark.skipif(os.name != "nt", reason="Windows swap script")
def test_windows_swap_script_swaps_and_keeps_the_uninstaller(tmp_path, monkeypatch):
    old, new = tmp_path / "app", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    (old / "unins000.exe").write_text("uninstaller")
    (new / "pyzed-design.exe").write_text("new")
    done = _windows_swap(tmp_path, monkeypatch, keep=("unins*",))
    assert "cannot be found" not in done.stderr, done.stderr  # it deleted itself cleanly
    assert (old / "pyzed-design.exe").read_text() == "new" and (old / "unins000.exe").read_text() == "uninstaller"
    assert not new.exists() and not (tmp_path / "app.old").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows swap script")
def test_windows_swap_script_gives_up_on_a_folder_in_use(tmp_path, monkeypatch):
    """A file of the app folder kept open keeps it from moving and its files too: the script retries, then
    leaves the old app as it was."""
    old, new = tmp_path / "app", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    (new / "pyzed-design.exe").write_text("new")
    monkeypatch.setattr(updater, "SWAP_TRIES", 2)
    with open(old / "pyzed-design.exe", "w") as busy:
        busy.write("old")
        busy.flush()
        done = _windows_swap(tmp_path, monkeypatch)
    assert done.returncode == 1 and "still in use" in done.stdout
    assert (old / "pyzed-design.exe").read_text() == "old" and (new / "pyzed-design.exe").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows swap script")
def test_windows_swap_script_replaces_a_folder_a_program_works_in(tmp_path, monkeypatch):
    """A process whose current folder is the app folder keeps it from moving ("Access is denied"): the script
    moves what is inside it instead, and the update goes in."""
    old, new = tmp_path / "app", tmp_path / "new"
    (old / "_internal").mkdir(parents=True)
    (old / "_internal" / "lib.pyd").write_text("old")
    (old / "pyzed-design.exe").write_text("old")
    (old / "unins000.exe").write_text("uninstaller")
    (new / "_internal").mkdir(parents=True)
    (new / "_internal" / "lib.pyd").write_text("new")
    (new / "pyzed-design.exe").write_text("new")
    ping = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "PING.EXE"
    busy = subprocess.Popen([str(ping), "-n", "120", "127.0.0.1"], cwd=old, stdout=subprocess.DEVNULL)
    try:
        done = _windows_swap(tmp_path, monkeypatch, keep=("unins*",))
    finally:
        busy.kill()
        busy.wait()
    assert done.returncode == 0, done.stdout + done.stderr
    assert (old / "pyzed-design.exe").read_text() == "new" and (old / "_internal" / "lib.pyd").read_text() == "new"
    assert (old / "unins000.exe").read_text() == "uninstaller" and not new.exists()


def test_windows_swap_script_frees_the_folder_and_names_what_holds_it():
    """When the folder is in use the script stops the helpers running from it (never another window of the app),
    and writes in its log what keeps it in use: another window, or the programs with a file of it open."""
    script = updater._WINDOWS_SCRIPT
    assert "{free}" in script and 'set "PYZED_APP={app}"' in script
    free = updater._FREE_FOLDER
    assert "Stop-Process" in free and "$env:PYZED_EXE" in free and "\\s-m\\s" in free  # helpers run with -m
    assert "RmGetList" in free and "Another " in free and "A file of the app folder is open in " in free
    assert 0 < updater.FREE_AFTER < updater.FREE_AGAIN < updater.SWAP_TRIES


@pytest.mark.skipif(os.name != "nt", reason="Windows swap script")
def test_windows_swap_script_stops_a_helper_left_running_from_the_app(tmp_path, monkeypatch):
    """A helper the app started from its own folder (the MCP server an agent keeps alive) outlives it and keeps a
    file open: the swap stops it and the update goes in."""
    old, new = tmp_path / "app", tmp_path / "new"
    old.mkdir()
    (new / "_internal").mkdir(parents=True)
    (new / "pyzed-design.exe").write_text("new")
    base = Path(sys.base_prefix)
    for name in (Path(sys._base_executable).name, *(p.name for p in base.glob("python3*.dll")),
                 *(p.name for p in base.glob("vcruntime140*.dll"))):
        shutil.copy2(base / name, old / name)
    helper = old / "helper.exe"
    (old / Path(sys._base_executable).name).rename(helper)
    (old / "data.bin").write_text("old")
    code = "import sys, time; f = open(sys.argv[1], 'rb'); print('ready', flush=True); time.sleep(120)"
    busy = subprocess.Popen([str(helper), "-c", code, str(old / "data.bin")], stdout=subprocess.PIPE,
                            env={**os.environ, "PYTHONHOME": sys.base_prefix}, text=True)
    try:
        assert busy.stdout.readline().strip() == "ready"
        done = _windows_swap(tmp_path, monkeypatch)
        log = done.stdout
    finally:
        busy.kill()
        busy.wait()
    assert done.returncode == 0, log + done.stderr
    assert "Stopped helper.exe" in log and "Could not ask Windows" not in log, log
    assert (old / "pyzed-design.exe").read_text() == "new" and not (old / "data.bin").exists()


def test_installer_removes_the_old_version_first():
    """Copying over an older install left its pyzed_ui-X.Y.Z.dist-info behind, which reported the old version."""
    text = ISS.read_text(encoding="utf-8")
    section = text.split("[InstallDelete]", 1)[1].split("\n[", 1)[0]
    entries = [line for line in section.splitlines() if line.startswith("Type:")]
    assert any('"{app}\\_internal"' in e for e in entries) and not any("unins" in e for e in entries)


def test_a_packaged_app_reports_its_newest_metadata(monkeypatch):
    import importlib.metadata
    import types

    import pyzed

    found = [types.SimpleNamespace(version=v) for v in ("1.7.0", "1.10.0", "1.8.1", "1.10.0rc1")]
    monkeypatch.setattr(importlib.metadata, "distributions", lambda name=None: list(found))
    monkeypatch.delitem(pyzed.__dict__, "__version__", raising=False)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert pyzed.__version__ == "1.10.0"
    monkeypatch.delitem(pyzed.__dict__, "__version__")
    monkeypatch.delattr(sys, "frozen")
    assert pyzed.__version__ == "1.7.0"  # from Python: the first on sys.path, the one imported
    monkeypatch.delitem(pyzed.__dict__, "__version__")
