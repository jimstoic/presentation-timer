import time
import threading
from enum import Enum

class TimerState(Enum):
    STOPPED = "STOPPED"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    FINISHED = "FINISHED"

class TimerMode(Enum):
    COUNTDOWN = "COUNTDOWN"
    COUNTUP = "COUNTUP"

class PresentationTimer:
    def __init__(self):
        self._duration = 0  # seconds
        self._remaining = 0
        self._elapsed = 0
        self._state = TimerState.STOPPED
        self._mode = TimerMode.COUNTDOWN
        self._observers = []
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread = None
        
        # For internal tracking
        self._target_time = 0 # For countdown
        self._start_time_anchor = 0 # For countup

    def add_observer(self, observer):
        """Observer callback should accept (remaining_time, state)"""
        self._observers.append(observer)

    def remove_observer(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify_observers(self):
        for observer in self._observers:
            try:
                # We pass both remaining (for countdown) and elapsed (for countup)
                # But to keep signature simple or backward compatible, we might need to change it.
                # Let's update observers to accept the timer instance or a data dict.
                # For now, let's stick to passing 'current_value' based on mode.
                val = self._remaining if self._mode == TimerMode.COUNTDOWN else self._elapsed
                observer(val, self._state)
            except Exception as e:
                print(f"Error notifying observer: {e}")

    def set_mode(self, mode):
        with self._lock:
            self._mode = mode

    def set_duration(self, hours, minutes, seconds):
        with self._lock:
            self._duration = hours * 3600 + minutes * 60 + seconds
            self._remaining = self._duration
            self._elapsed = 0
            self._state = TimerState.STOPPED
            self._notify_observers()

    def adjust_time(self, seconds):
        """Adjust time by seconds. Positive adds time (delays end), negative removes time."""
        with self._lock:
            if self._state == TimerState.RUNNING:
                if self._mode == TimerMode.COUNTDOWN:
                    self._target_time += seconds
                    # Recalculate remaining immediately for UI responsiveness
                    self._remaining = self._target_time - time.monotonic()
                else:
                    # In count up, adding time means we want the clock to show a HIGHER number?
                    # Or does it mean we want to add to the duration?
                    # Usually "Add 1 min" means "I have 1 more minute to speak".
                    # In Countdown: Remaining increases.
                    # In Countup: Usually we just track elapsed. If there is a target duration, maybe we shouldn't touch elapsed.
                    # Let's assume adjust_time is for manipulating the CURRENT displayed value.
                    # For Countup: "Add 1 min" -> Make elapsed time LESS? (so I have more time until I hit the limit?)
                    # No, usually "Add 1 min" means "Extend the deadline".
                    # If Countup is just "Time Elapsed", changing it is weird.
                    # Let's assume this feature is primarily for Countdown.
                    # But if user wants to "correct" the time, e.g. "Oops I started late", maybe they want to jump forward.
                    # Let's define: adjust_time(x) adds x to the "Time Remaining" concept.
                    # Countdown: Remaining += x.
                    # Countup: Elapsed -= x (So we are "earlier" in the talk).
                    self._start_time_anchor += seconds
                    self._elapsed = time.monotonic() - self._start_time_anchor
                self._notify_observers()
            elif self._state == TimerState.PAUSED:
                if self._mode == TimerMode.COUNTDOWN:
                    self._remaining += seconds
                else:
                    self._elapsed -= seconds
                self._notify_observers()

    def start(self):
        with self._lock:
            if self._state == TimerState.RUNNING:
                return
            
            now = time.monotonic()
            
            if self._state == TimerState.STOPPED or self._state == TimerState.FINISHED:
                self._remaining = self._duration
                self._elapsed = 0
            
            if self._mode == TimerMode.COUNTDOWN:
                # Resume or Start
                self._target_time = now + self._remaining
            else:
                # Resume or Start
                self._start_time_anchor = now - self._elapsed

            self._state = TimerState.RUNNING
            
            if self._thread is None or not self._thread.is_alive():
                self._stop_event.clear()
                self._thread = threading.Thread(target=self._run_loop, daemon=True)
                self._thread.start()
            
            self._notify_observers()

    def pause(self):
        with self._lock:
            if self._state == TimerState.RUNNING:
                self._state = TimerState.PAUSED
                now = time.monotonic()
                if self._mode == TimerMode.COUNTDOWN:
                    self._remaining = max(0, self._target_time - now)
                else:
                    self._elapsed = now - self._start_time_anchor
                self._notify_observers()

    def reset(self):
        with self._lock:
            self._state = TimerState.STOPPED
            self._remaining = self._duration
            self._elapsed = 0
            self._notify_observers()

    def _run_loop(self):
        while not self._stop_event.is_set():
            with self._lock:
                if self._state == TimerState.RUNNING:
                    now = time.monotonic()
                    
                    if self._mode == TimerMode.COUNTDOWN:
                        self._remaining = self._target_time - now
                        if self._remaining <= 0:
                            self._remaining = 0
                            self._state = TimerState.FINISHED
                            self._notify_observers()
                        else:
                            self._notify_observers()
                    else:
                        self._elapsed = now - self._start_time_anchor
                        # Countup doesn't really "Finish" unless we enforce a limit.
                        # But let's keep it running.
                        self._notify_observers()
                        
                elif self._state == TimerState.STOPPED or self._state == TimerState.PAUSED:
                    pass
            
            time.sleep(0.1)
