"""
This module contains the TimerWindow class which represents the
countdown display window of the application.
"""

from pathlib import Path
from PyQt6.QtWidgets import QMainWindow
from PyQt6 import uic

BASE_DIR = Path(__file__).resolve().parent


class TimerWindow(QMainWindow):
    """
    A secondary window class that loads the timer window UI and
    displays the active countdown to the user.
    """

    def __init__(self):
        """
        Initialize the TimerWindow, load its UI file, and set the window title.
        """
        super().__init__()
        uic.loadUi(BASE_DIR / "timer_window.ui", self)
        self.setWindowTitle("Countdown Timer")
