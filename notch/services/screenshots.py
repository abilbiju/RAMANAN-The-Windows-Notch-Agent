"""Notices screenshots Windows saves (Win+PrtScn, Snipping Tool, Game Bar)."""

import os
import time
from pathlib import Path

from .base import Poller

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}
FOLDERID_SCREENSHOTS = "{b7bede81-df94-4682-a7d8-57a52620b86f}"


def screenshots_dir():
    try:
        from pywintypes import IID
        from win32com.shell import shell
        return Path(shell.SHGetKnownFolderPath(IID(FOLDERID_SCREENSHOTS)))
    except Exception:
        return Path(os.path.expanduser("~/Pictures/Screenshots"))


class Screenshots(Poller):
    interval = 1.0

    def setup(self):
        self.folder = screenshots_dir()
        self._since = time.time()  # only screenshots taken while the app runs
        self._seen = set()
        self._pending = {}  # path -> size at the last tick, until the file stops growing

    def tick(self):
        if not self.folder.is_dir():
            return
        with os.scandir(self.folder) as entries:
            for entry in entries:
                if Path(entry.name).suffix.lower() not in IMAGE_SUFFIXES or entry.path in self._seen:
                    continue
                stat = entry.stat()
                if stat.st_mtime <= self._since:
                    continue
                if stat.st_size and self._pending.get(entry.path) == stat.st_size:
                    del self._pending[entry.path]
                    self._seen.add(entry.path)
                    self.bus.screenshot.emit(entry.path)
                else:
                    self._pending[entry.path] = stat.st_size
