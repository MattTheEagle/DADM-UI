import shutil

from bridge.cli_runner import CliRunner


class CodexRunner(CliRunner):
    """CliRunner variant that drives the Codex CLI instead of Claude."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pending_prompt: str = ""

    def start(self, project_path: str, message: str, continue_conversation: bool = False) -> None:
        if self.is_running:
            return
        if not shutil.which("codex"):
            self.output_line.emit(
                "Fehler: 'codex' nicht im PATH gefunden. "
                "Bitte Codex CLI installieren und sicherstellen, dass es im PATH ist."
            )
            self.finished.emit(-1)
            return
        from PySide6.QtCore import QProcess
        self._process = QProcess(self)
        self._process.setWorkingDirectory(project_path)
        self._process.readyReadStandardOutput.connect(self._on_ready_read)
        self._process.readyReadStandardError.connect(self._on_ready_read_stderr)
        self._process.finished.connect(self._on_finished)
        self._pending_prompt = message
        self._process.started.connect(self._on_started)
        if continue_conversation:
            args = ["exec", "resume", "--last", "--full-auto", "--skip-git-repo-check", "-"]
        else:
            args = ["exec", "--full-auto", "--skip-git-repo-check", "-"]
        self._process.start("codex", args)

    def _on_started(self) -> None:
        if not self._process:
            return
        if self._pending_prompt:
            self._process.write(self._pending_prompt.encode("utf-8"))
        self._process.closeWriteChannel()
