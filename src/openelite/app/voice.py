"""Spoken alerts through the operating system's own voice.

Windows: one long-lived PowerShell process holding a System.Speech synthesizer, fed one line per
sentence over stdin (no per-alert startup cost, no quoting problems). macOS: the `say` command.
Anything else: silent. Nothing is installed and nothing leaves the machine.
"""

from __future__ import annotations

import logging
import queue
import subprocess
import sys
import threading

log = logging.getLogger(__name__)

PS_SCRIPT = (
    "[Console]::InputEncoding = [System.Text.Encoding]::UTF8; "
    "Add-Type -AssemblyName System.Speech; "
    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
    "$s.Rate = {rate}; "
    "while ($true) {{ $l = [Console]::In.ReadLine(); if ($null -eq $l) {{ break }}; "
    "if ($l.Length -gt 0) {{ try {{ $s.Speak($l) }} catch {{ }} }} }}"
)


class Speaker:
    def __init__(self, rate: int = 0):
        self.rate = max(-5, min(5, int(rate)))
        self._q: queue.Queue[str | None] = queue.Queue()
        self._proc: subprocess.Popen | None = None
        self._thread = threading.Thread(target=self._run, name="voice", daemon=True)
        self._thread.start()

    @property
    def available(self) -> bool:
        return sys.platform in ("win32", "darwin")

    def say(self, text: str) -> None:
        text = " ".join(str(text).split())
        if text and self.available:
            self._q.put(text)

    def set_rate(self, rate: int) -> None:
        rate = max(-5, min(5, int(rate)))
        if rate != self.rate:
            self.rate = rate
            self._restart()

    def stop(self) -> None:
        self._q.put(None)

    # ------------------------------------------------------------------ internals
    def _restart(self) -> None:
        proc, self._proc = self._proc, None
        if proc and proc.stdin:
            try:
                proc.stdin.close()
            except OSError:
                pass

    def _ensure(self) -> subprocess.Popen | None:
        if self._proc and self._proc.poll() is None:
            return self._proc
        if sys.platform != "win32":
            return None
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            self._proc = subprocess.Popen(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_SCRIPT.format(rate=self.rate)],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=flags, text=True, encoding="utf-8",
            )
        except OSError as e:
            log.warning("voice unavailable: %s", e)
            self._proc = None
        return self._proc

    def _run(self) -> None:
        while True:
            text = self._q.get()
            if text is None:
                self._restart()
                return
            try:
                if sys.platform == "win32":
                    proc = self._ensure()
                    if proc and proc.stdin:
                        proc.stdin.write(text + "\n")
                        proc.stdin.flush()
                elif sys.platform == "darwin":
                    subprocess.run(["say", "-r", str(175 + self.rate * 20), text], check=False, timeout=30)
            except (OSError, ValueError, subprocess.TimeoutExpired) as e:
                log.warning("voice failed: %s", e)
                self._restart()
