"""验证批量入口在不同平台使用项目虚拟环境，不需要真实 NSZ 或密钥。"""
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import batch_convert


def _convert_with_mock(tmp_path, platform, venv_path=None):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    (input_dir / "mini.nsz").touch()
    if venv_path is not None:
        venv_python = tmp_path / venv_path
        venv_python.parent.mkdir(parents=True)
        venv_python.touch()

    global_python = str(tmp_path / "global-python")
    with patch.object(batch_convert, "__file__", str(tmp_path / "batch_convert.py")), \
            patch.object(batch_convert.sys, "platform", platform), \
            patch.object(batch_convert.sys, "executable", global_python), \
            patch.object(batch_convert.sys, "argv", ["batch_convert.py", "--auto"]), \
            patch.object(batch_convert.subprocess, "run",
                         return_value=CompletedProcess([], 0, "", "")) as converter:
        batch_convert.main()

    converter.assert_called_once()
    return converter.call_args[0][0], global_python


def test_windows_batch_uses_project_venv_when_started_with_global_python(tmp_path):
    venv_path = Path("venv") / "Scripts" / "python.exe"
    command, _ = _convert_with_mock(tmp_path, "win32", venv_path)
    assert command[0] == str(tmp_path / venv_path)
    assert command[1] == str(tmp_path / "nsz.py")


def test_posix_batch_uses_project_venv(tmp_path):
    venv_path = Path("venv") / "bin" / "python"
    command, _ = _convert_with_mock(tmp_path, "linux", venv_path)
    assert command[0] == str(tmp_path / venv_path)


def test_batch_without_project_venv_uses_running_interpreter(tmp_path):
    command, global_python = _convert_with_mock(tmp_path, "win32")
    assert command[0] == global_python
