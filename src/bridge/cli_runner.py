import re
import shutil

from PySide6.QtCore import QObject, QProcess, Signal


# Strips common ANSI escape sequences (CSI/OSC/etc.) from terminal output.
_ANSI_RE = re.compile(
    r"(?:\x1B\][^\x07]*(?:\x07|\x1B\\))|(?:\x1B[@-_][0-?]*[ -/]*[@-~])"
)


class CliRunner(QObject):
    output_line = Signal(str)   # one decoded stdout line
    finished = Signal(int)      # exit code

    def __init__(self, parent=None):
        super().__init__(parent)
        self._process: QProcess | None = None

    @property
    def is_running(self) -> bool:
        return (
            self._process is not None
            and self._process.state() != QProcess.ProcessState.NotRunning
        )

    def start(self, project_path: str, message: str, continue_conversation: bool = False) -> None:
        if self.is_running:
            return
        if not shutil.which("claude"):
            self.output_line.emit(
                "Fehler: 'claude' nicht im PATH gefunden. "
                "Bitte Claude CLI installieren oder im Modus-Screen auf 'Codex' wechseln."
            )
            self.finished.emit(-1)
            return
        self._process = QProcess(self)
        self._process.setWorkingDirectory(project_path)
        self._process.readyReadStandardOutput.connect(self._on_ready_read)
        self._process.readyReadStandardError.connect(self._on_ready_read_stderr)
        self._process.finished.connect(self._on_finished)
        if continue_conversation:
            args = ["-p", "--continue", message]
        else:
            args = ["-p", message]
        self._process.start("claude", args)

    def stop(self) -> None:
        if not self._process:
            return
        if self._process.state() != QProcess.ProcessState.NotRunning:
            self._process.terminate()
            if not self._process.waitForFinished(3000):
                self._process.kill()

    def _on_ready_read(self) -> None:
        if not self._process:
            return
        raw = self._process.readAllStandardOutput()
        text = bytes(raw).decode("utf-8", errors="replace")
        for line in text.splitlines():
            clean = self._sanitize(line)
            if clean:
                self.output_line.emit(clean)

    def _on_ready_read_stderr(self) -> None:
        if not self._process:
            return
        raw = self._process.readAllStandardError()
        text = bytes(raw).decode("utf-8", errors="replace")
        for line in text.splitlines():
            clean = self._sanitize(line)
            if not clean:
                continue
            low = clean.lower()
            if "no stdin data received" in low or "piping from a slow command" in low:
                continue
            self.output_line.emit(clean)

    def _on_finished(self, exit_code: int, _exit_status) -> None:
        self.finished.emit(exit_code)

    @staticmethod
    def _sanitize(line: str) -> str:
        return _ANSI_RE.sub("", line).strip("\r")
