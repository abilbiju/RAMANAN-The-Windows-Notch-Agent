"""Timer, stopwatch and Pomodoro: the model the notch reads for its live
"activity" pill, and the expanded tab that drives it."""

import time

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QVBoxLayout, QWidget

from .theme import SUB, G
from .widgets import Bar, ChipButton, GlyphButton, TextLabel, fmt_time

FOCUS, BREAK, LONG_BREAK = 25 * 60, 5 * 60, 15 * 60
ROUNDS = 4
PRESETS = (1, 5, 10, 25, 45)  # minutes


class TimerModel(QObject):
    """One clock at a time. `changed` fires on every tick while running and on
    every user action; `finished` when a countdown runs out (title, detail)."""

    changed = Signal()
    finished = Signal(str, str)

    MODES = ("timer", "stopwatch", "pomodoro")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = "timer"
        self.duration = 5 * 60   # timer length, seconds
        self.running = False
        self._started = 0.0
        self._banked = 0.0       # seconds elapsed before the last pause
        self.phase = "focus"     # pomodoro: focus | break | long
        self.round = 1
        self._tick = QTimer(self, interval=250, timeout=self._on_tick)

    # ---- reading ---------------------------------------------------------------

    def elapsed(self):
        return self._banked + (time.monotonic() - self._started if self.running else 0.0)

    def length(self):
        if self.mode == "pomodoro":
            return {"focus": FOCUS, "break": BREAK, "long": LONG_BREAK}[self.phase]
        return self.duration if self.mode == "timer" else 0

    def remaining(self):
        return max(0.0, self.length() - self.elapsed())

    def display(self):
        """The big number: time left, or time so far for the stopwatch."""
        return fmt_time(self.elapsed() if self.mode == "stopwatch" else self.remaining() + 0.999)

    def progress(self):
        return min(1.0, self.elapsed() / self.length()) if self.length() else None

    def started(self):
        """Running, or paused partway (so the pill and Reset make sense)."""
        return self.running or self._banked > 0

    def title(self):
        if self.mode == "stopwatch":
            return "Stopwatch"
        if self.mode == "timer":
            return f"{fmt_time(self.duration)} timer"
        return {"focus": "Focus", "break": "Short break", "long": "Long break"}[self.phase]

    def detail(self):
        if self.mode == "pomodoro":
            return f"Round {self.round} of {ROUNDS}"
        return "" if self.running else "Paused" if self._banked else ""

    # ---- actions ---------------------------------------------------------------

    def setMode(self, mode):
        if mode != self.mode:
            self.reset()
            self.mode = mode
            self.changed.emit()

    def setDuration(self, seconds):
        self.duration = max(60, min(int(seconds), 99 * 60))
        if self.mode == "timer" and not self.started():
            self.changed.emit()

    def add(self, seconds):
        """±1 minute: before starting it sets the length, while running it extends."""
        self.duration = max(60, min(self.duration + seconds, 99 * 60))
        if self.mode == "timer" and self.started() and self.remaining() <= 0:
            self.reset()
        self.changed.emit()

    def toggle(self):
        self.pause() if self.running else self.start()

    def start(self):
        if not self.running:
            self.running = True
            self._started = time.monotonic()
            self._tick.start()
            self.changed.emit()

    def pause(self):
        if self.running:
            self._banked = self.elapsed()
            self.running = False
            self._tick.stop()
            self.changed.emit()

    def reset(self):
        self.running = False
        self._tick.stop()
        self._banked = 0.0
        self.phase, self.round = "focus", 1
        self.changed.emit()

    def skip(self):
        """Pomodoro: jump to the next phase."""
        if self.mode == "pomodoro":
            self._advance(announce=False)

    def _advance(self, announce=True):
        if self.phase == "focus":
            done = f"Focus round {self.round} done"
            self.phase = "long" if self.round >= ROUNDS else "break"
            nxt = "Time for a long break" if self.phase == "long" else "Take a 5 minute break"
        else:
            done = "Break's over"
            self.round = 1 if self.phase == "long" else self.round + 1
            self.phase = "focus"
            nxt = f"Round {self.round} of {ROUNDS}: back to work"
        self._banked = 0.0
        self._started = time.monotonic()
        if announce:
            self.finished.emit(done, nxt)
        self.changed.emit()

    def _on_tick(self):
        if self.mode != "stopwatch" and self.remaining() <= 0:
            if self.mode == "pomodoro":
                self._advance()
                return
            length = fmt_time(self.duration)
            self.running = False
            self._tick.stop()
            self._banked = 0.0
            self.finished.emit("Time's up", f"Your {length} timer is done")
        self.changed.emit()


class TimerPage(QWidget):
    """Mode picker on top, the big time on the left, controls on the right."""

    def __init__(self, model, parent=None):
        super().__init__(parent)
        self.model = model
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 0, 4, 0)
        root.setSpacing(6)

        modes = QHBoxLayout()
        modes.setSpacing(6)
        self.mode_group = QButtonGroup(self)
        for i, (mode, label) in enumerate((("timer", "Timer"), ("stopwatch", "Stopwatch"), ("pomodoro", "Pomodoro"))):
            chip = ChipButton(label)
            chip.setCheckable(True)
            self.mode_group.addButton(chip, i)
            modes.addWidget(chip)
        modes.addStretch()
        self.mode_group.idClicked.connect(lambda i: model.setMode(TimerModel.MODES[i]))
        root.addLayout(modes)

        body = QHBoxLayout()
        body.setSpacing(14)
        clock = QVBoxLayout()
        clock.setSpacing(0)
        self.time = TextLabel(40, QFont.Weight.DemiBold)
        self.time.setFixedHeight(48)
        self.status = TextLabel(12, color=SUB)
        clock.addWidget(self.time)
        clock.addWidget(self.status)
        body.addLayout(clock, 1)

        controls = QVBoxLayout()
        controls.setSpacing(6)
        self.presets = QHBoxLayout()
        self.presets.setSpacing(4)
        self.preset_chips = []
        for minutes in PRESETS:
            chip = ChipButton(f"{minutes}m", 11, f"{minutes} minute timer")
            chip.clicked.connect(lambda _=False, m=minutes: (model.setDuration(m * 60), model.reset()))
            self.presets.addWidget(chip)
            self.preset_chips.append(chip)
        controls.addLayout(self.presets)
        buttons = QHBoxLayout()
        buttons.setSpacing(2)
        buttons.addStretch()
        self.minus = GlyphButton(G.REMOVE, 30, 12, "1 minute less")
        self.plus = GlyphButton(G.ADD, 30, 12, "1 minute more")
        self.play = GlyphButton(G.PLAY, 38, 19, "Start / Pause")
        self.reset = GlyphButton(G.RESET, 30, 13, "Reset")
        self.skip = GlyphButton(G.NEXT, 30, 13, "Skip to the next phase")
        self.minus.clicked.connect(lambda: model.add(-60))
        self.plus.clicked.connect(lambda: model.add(60))
        self.play.clicked.connect(model.toggle)
        self.reset.clicked.connect(model.reset)
        self.skip.clicked.connect(model.skip)
        for b in (self.minus, self.plus, self.play, self.reset, self.skip):
            buttons.addWidget(b)
        controls.addLayout(buttons)
        body.addLayout(controls)
        root.addLayout(body, 1)

        self.bar = Bar(4)
        root.addWidget(self.bar)
        model.changed.connect(self.refresh)
        self.refresh()

    def setAccent(self, color):
        self.bar.setColor(color)

    def refresh(self):
        m = self.model
        self.mode_group.button(TimerModel.MODES.index(m.mode)).setChecked(True)
        self.time.setText(m.display())
        if m.mode == "pomodoro":
            status = f"{m.title()} · round {m.round} of {ROUNDS}"
        elif m.mode == "stopwatch":
            status = "Running" if m.running else "Paused" if m.started() else "Press play to start"
        else:
            status = "Running" if m.running else "Paused" if m.started() else "Pick a length, then press play"
        self.status.setText(status)
        self.play.setGlyph(G.PAUSE if m.running else G.PLAY)
        countdown = m.mode == "timer"
        for chip in self.preset_chips:
            chip.setVisible(countdown)
        self.minus.setVisible(countdown)
        self.plus.setVisible(countdown)
        self.skip.setVisible(m.mode == "pomodoro")
        self.reset.setEnabled(m.started())
        progress = m.progress()
        self.bar.setVisible(progress is not None)
        self.bar.setValue(progress or 0.0)
