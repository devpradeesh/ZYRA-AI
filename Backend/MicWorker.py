# Backend/MicWorker.py

from PyQt5.QtCore import QObject, pyqtSignal
from Backend.SpeechToText import SpeechRecognition


class MicWorker(QObject):
    started = pyqtSignal()
    finished = pyqtSignal(str)

    def run(self):
        try:
            print("DEBUG: Worker started")
            self.started.emit()

            query = SpeechRecognition()

            print("DEBUG: Recognized:", query)

            self.finished.emit(query)

        except Exception as e:
            print("MicWorker Error:", e)
            self.finished.emit("")
