"""
This module contains the main logic and UI for the Countdown Timer application.
It handles user input for time, starts the countdown, and triggers an alarm when done.
"""

import time
import sys
import pygame
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox
from PyQt6.QtCore import QTimer
from PyQt6 import uic
from pathlib import Path
from threading import Thread
from timer_window import TimerWindow

BASE_DIR = Path(__file__).resolve().parent


class UI(QMainWindow):
    """
    The main user interface class for the Countdown Timer application.
    Provides controls to set hours, minutes, and seconds, and manages the timer logic.
    """

    def __init__(self):
        """
        Initialize the main window, setup UI components, populate combo boxes,
        and initialize the timer and audio mixer.
        """
        super(UI, self).__init__()

        uic.loadUi(BASE_DIR / "main.ui", self)

        self.setWindowTitle("Countdown Timer")

        self.hoursC.addItems(str(f"{i:02}") for i in range(0, 24))
        self.minutesC.addItems(str(f"{i:02}") for i in range(0, 60))
        self.secondsC.addItems(str(f"{i:02}") for i in range(0, 60))

        self.set_button.clicked.connect(self.set)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_remaining_time)
        self.time_left = 0
        self.timer_running = True
        self.reset_time = 0
        pygame.mixer.init()

        self.show()

    def set(self):
        """
        Read the selected time from combo boxes and validate the input.
        If the time is valid, calculate total seconds and open the timer window.
        """
        hours = int(self.hoursC.currentText())
        minutes = int(self.minutesC.currentText())
        seconds = int(self.secondsC.currentText())

        if hours == 0 and minutes == 0 and seconds == 0:
            self.status_label.setText("You didn't set the timer!")

        else:
            self.time_left = (hours * 3600) + (minutes * 60) + seconds
            self.reset_time = self.time_left

            self.status_label.setText("Timer Started!")

            self.open_window()

    def update_remaining_time(self):
        """
        Update the remaining time every second. Format it as HH:MM:SS and
        update the display label. If time reaches zero, trigger the alarm.
        """
        if self.timer_running:
            if self.time_left > 0:
                self.time_left -= 1

                hours, remain = divmod(self.time_left, 3600)
                minutes, seconds = divmod(remain, 60)

                time_text = f"{hours:02}:{minutes:02}:{seconds:02}"
                self.second_window.countdown_label.setText(time_text)

            elif self.time_left == 0:
                self.status_label.setText("Set The Timer!")
                self.play_alarm()
                self.timer.stop()
        else:
            self.timer.stop()
            self.status_label.setText("Set The Timer!")

    def open_window(self):
        """
        Open the secondary countdown window, start the timer, and
        connect the buttons to their respective functions.
        """
        self.second_window = TimerWindow()

        if self.time_left > 0:
            self.timer.start(1000)
            self.timer_running = True
            self.update_remaining_time()

        self.second_window.show()

        self.second_window.PR_pushButton.clicked.connect(self.pause_resume)
        self.second_window.reset_pushButton.clicked.connect(self.reset)

        self.second_window.closeEvent = self.second_window_closed

    def second_window_closed(self, event):
        """
        Handle the close event of the secondary window to cleanly
        stop the timer, update status, and stop any playing audio.
        """
        self.timer.stop()
        self.timer_running = False
        self.status_label.setText("Set The Timer")
        pygame.mixer.music.stop()
        event.accept()

    def pause_resume(self):
        """
        Toggle the running state of the timer between paused and resumed.
        """
        self.timer_running = not self.timer_running

        if self.timer_running:
            self.timer.start(1000)
            self.update_remaining_time()
        else:
            self.timer.stop()

    def reset(self):
        """
        Reset the countdown timer to its initially set value, update the UI,
        and restart the countdown process.
        """
        self.time_left = self.reset_time

        hours, remain = divmod(self.time_left, 3600)
        minutes, seconds = divmod(remain, 60)

        self.second_window.countdown_label.setText(
            f"{hours:02}:{minutes:02}:{seconds:02}"
        )

        self.status_label.setText("Timer Started!")

        self.timer_running = True
        self.timer.start(1000)
        self.update_remaining_time()

    def play_alarm(self):
        """
        Play the alarm sound in a background thread to prevent GUI freezing,
        and show a message box notifying the user that the time is up.
        """

        def alarm_thread():
            alarm_path = BASE_DIR / "alarm.mp3"
            pygame.mixer.music.load(alarm_path)
            pygame.mixer.music.play(-1)
            time.sleep(5)
            pygame.mixer.music.stop()

        Thread(target=alarm_thread, daemon=True).start()

        msg = QMessageBox(self)
        msg.setWindowTitle("Time's Up!")
        msg.setText("The countdown has finished!")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.buttonClicked.connect(lambda: pygame.mixer.music.stop())
        msg.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    UIWindow = UI()
    sys.exit(app.exec())
