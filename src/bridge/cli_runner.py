from PySide6.QtCore import QObject, QProcess, Signal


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

    def start(self, project_path: str, message: str) -> None:
        if self.is_running:
            return
        self._process = QProcess(self)
        self._process.setWorkingDirectory(project_path)
        self._process.readyReadStandardOutput.connect(self._on_ready_read)
        self._process.readyReadStandardError.connect(self._on_ready_read_stderr)
        self._process.finished.connect(self._on_finished)
        self._process.start("claude", ["-p", message])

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
            self.output_line.emit(line)

    def _on_ready_read_stderr(self) -> None:
        if not self._process:
            return
        raw = self._process.readAllStandardError()
        text = bytes(raw).decode("utf-8", errors="replace")
        for line in text.splitlines():
            if "no stdin data received" in line or "piping from a slow command" in line:
                continue
            self.output_line.emit(line)

    def _on_finished(self, exit_code: int, _exit_status) -> None:
        self.finished.emit(exit_code)
