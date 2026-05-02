from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QTextEdit,
    QStackedWidget,
    QWidget,
    QLineEdit,
    QGridLayout,
    QBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFrame,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
)
from PyQt5.QtGui import (
    QIcon,
    QPainter,
    QColor,
    QMovie,
    QTextCharFormat,
    QFont,
    QPixmap,
    QTextBlockFormat,
)
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
import sys
import os
from PyQt5.QtCore import QThread
from Backend.MicWorker import MicWorker
from PyQt5.QtWidgets import QGraphicsDropShadowEffect

env_vars = dotenv_values(".env")
Assistantname = env_vars.get("Assistantname")
current_dir = os.getcwd()
old_chat_message = ""
TempDirPath = rf"{current_dir}\Frontend\Files"
GraphicsDirPath = rf"{current_dir}\Frontend\Graphics"


def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer


def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = [
        "how",
        "what",
        "who",
        "where",
        "when",
        "why",
        "which",
        "whose",
        "whom",
        "can you",
        "what's",
        "where's",
        "how's",
    ]

    if any(words + " " in new_query for words in question_words):
        if query_words[-1][-1] in [".", "?", "!"]:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"

    else:
        if query_words[-1][-1] in [".", "?", "!"]:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."
    return new_query.capitalize()


def SetMicrophoneStatus(Command):
    with open(rf"{TempDirPath}\Mic.data", "w", encoding="utf-8") as file:
        file.write(Command)


def GetMicrophoneStatus():
    with open(rf"{TempDirPath}\Mic.data", "r", encoding="utf-8") as file:
        Status = file.read()
    return Status


def SetAssistantStatus(Status):
    with open(rf"{TempDirPath}\Status.data", "w", encoding="utf-8") as file:
        file.write(Status)


def GetAssistantStatus():
    with open(rf"{TempDirPath}\Status.data", "r", encoding="utf-8") as file:
        Status = file.read()
    return Status


def GraphicsDirectoryPath(Filename):
    Path = rf"{GraphicsDirPath}\{Filename}"
    return Path


def TempDirectoryPath(Filename):
    Path = rf"{TempDirPath}\{Filename}"
    return Path


def ShowTextToScreen(Text):
    with open(rf"{TempDirPath}\Responses.data", "w", encoding="utf-8") as file:
        file.write(Text)


class ChatSection(QWidget):

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(100, 60, 100, 80)
        layout.setSpacing(20)
        self.label = QLabel("")
        self.chat_text_edit = QTextEdit()
        self.chat_frame = QFrame()
        self.chat_frame.setStyleSheet("""
        QFrame {
            background-color: rgba(0, 0, 0, 0.6);
            border: 2px solid #00ffff;
            border-radius: 25px;
        }
        """)

        frame_layout = QVBoxLayout(self.chat_frame)
        frame_layout.setContentsMargins(20, 20, 20, 20)
        frame_layout.addWidget(self.chat_text_edit)

        layout.addWidget(self.chat_frame)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setColor(QColor("#00ffff"))
        shadow.setOffset(0)
        self.chat_frame.setGraphicsEffect(shadow)
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        self.setStyleSheet("background-color: black;")
        layout.setSizeConstraint(QVBoxLayout.SetDefaultConstraint)
        layout.setStretch(1, 1)
        self.setSizePolicy(QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding))
        text_color = QColor(Qt.blue)
        text_color_text = QTextCharFormat()
        text_color_text.setForeground(text_color)
        self.chat_text_edit.setCurrentCharFormat(text_color_text)
        self.gif_label = QLabel()
        self.gif_label.setStyleSheet("border: none;")
        movie = QMovie(GraphicsDirectoryPath("Zyra.gif"))
        max_gif_size_W = 480
        max_gif_size_H = 270
        movie.setScaledSize(QSize(max_gif_size_W, max_gif_size_H))
        self.gif_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        self.gif_label = QLabel("")
        self.label.setStyleSheet(
            "color: White; font-size:16px; margin-right: 195px; border: none; margin-top: -30px;"
        )
        self.label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.label)
        layout.setSpacing(-10)
        layout.addWidget(self.gif_label)
        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)
        self.timer = QTimer(self)
        self.glow_value = 0
        self.glow_timer = QTimer(self)
        self.glow_timer.timeout.connect(self.animateGlow)
        self.glow_timer.start(40)

        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(100)
        self.chat_text_edit.viewport().installEventFilter(self)
        self.setStyleSheet("""
        QWidget {
            background: transparent;
        }

        QTextEdit {
            background: transparent;
            border: none;
            color: #00ffff;
        }

        QScrollBar:vertical {
            border: none;
            background: rgba(0,0,0,0.4);
            width: 8px;
        }

        QScrollBar::handle:vertical {
            background: #00ffff;
            border-radius: 4px;
        }

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            background: none;
        }

        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {
            background: none;
        }
        """)

    def loadMessages(self):

        global old_chat_message

        try:
            with open(
                TempDirectoryPath("Responses.data"), "r", encoding="utf-8"
            ) as file:
                messages = file.read()

            if not messages:
                pass
            elif len(messages) <= 1:
                pass
            elif str(old_chat_message) == str(messages):
                pass
            else:
                self.addMessage(message=messages, color="White")
                old_chat_message = messages
        except FileNotFoundError:
            # Handle case where file doesn't exist yet
            pass
        except Exception as e:
            print(f"Error reading Responses.data: {e}")

    def SpeechRecogText(self):
        with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
            messages = file.read()
            self.label.setText(messages)

    def load_icon(self, path, width=60, height=60):
        pixmap = QPixmap(path)
        new_pixmap = pixmap.scaled(width, height)
        self.icon_label.setPixmap(new_pixmap)

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()

        charFormat = QTextCharFormat()
        charFormat.setForeground(QColor("#00ffff"))

        blockFormat = QTextBlockFormat()
        blockFormat.setTopMargin(12)
        blockFormat.setBottomMargin(12)
        blockFormat.setLeftMargin(20)
        blockFormat.setRightMargin(20)
        if Assistantname.lower() in message.lower():
            blockFormat.setAlignment(Qt.AlignLeft)
        else:
            blockFormat.setAlignment(Qt.AlignRight)

        cursor.setBlockFormat(blockFormat)
        cursor.setCharFormat(charFormat)

        # Neon glow effect
        styled_message = f"""
        <div style="
            background-color: rgba(0, 255, 255, 0.08);
            border: 1px solid #00ffff;
            border-radius: 12px;
            padding: 8px;
            color: #00ffff;
            font-family: Consolas;
            ">
            {message}
        </div>
        """
        self.chat_text_edit.verticalScrollBar().setValue(
            self.chat_text_edit.verticalScrollBar().maximum()
        )

        cursor.movePosition(cursor.End)
        cursor.select(cursor.BlockUnderCursor)
        cursor.removeSelectedText()
        cursor.insertHtml(styled_message)

        self.chat_text_edit.setTextCursor(cursor)

    def animateGlow(self):
        self.glow_value += 5
        if self.glow_value > 255:
            self.glow_value = 0

        glow_color = f"rgba(0, 255, 255, {self.glow_value})"

        self.chat_text_edit.setStyleSheet(f"""
            QTextEdit {{
                background: rgba(0, 20, 20, 0.9);
                border: 2px solid #00ffff;
                border-radius: 18px;
                color: #00ffff;
            }}
        """)


class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        gif_label = QLabel()
        movie = QMovie(GraphicsDirectoryPath("Zyra.gif"))
        gif_label.setMovie(movie)
        max_gif_size_H = int(screen_width / 16 * 9)
        movie.setScaledSize(QSize(screen_width, max_gif_size_H))
        gif_label.setAlignment(Qt.AlignCenter)
        movie.start()
        gif_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.icon_label = QLabel()
        pixmap = QPixmap(GraphicsDirectoryPath("Mic_on.png"))
        new_pixmap = pixmap.scaled(60, 60)
        self.icon_label.setPixmap(new_pixmap)
        self.icon_label.setFixedSize(150, 150)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.toggled = False
        SetMicrophoneStatus("False")
        self.icon_label.mousePressEvent = self.toggle_icon
        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size:16px; margin-bottom:0;")
        content_layout.addWidget(gif_label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        content_layout.setContentsMargins(0, 0, 0, 150)
        self.setLayout(content_layout)
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)
        self.setStyleSheet("""
        QWidget {
            background: qradialgradient(
                cx:0.5, cy:0.5, radius:1,
                stop:0 #111122,
                stop:1 #000000
            );
        }
        """)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(100)

        # Initialize thread variables
        self.thread = None
        self.worker = None
        self.mic_pulse_value = 0

    def cleanup_thread(self):
        print("DEBUG: cleanup_thread() called")
        if self.thread is not None:
            self.thread.quit()
            self.thread.wait()
            self.thread.deleteLater()
        if self.worker is not None:
            self.worker.deleteLater()
        self.thread = None
        self.worker = None
        print("DEBUG: Thread and worker cleaned up")

        if hasattr(self, "pulse_timer"):
            self.pulse_timer.stop()

    def on_speech_finished(self, query):
        print("DEBUG: on_speech_finished:", query)

        if not query:
            return

        from main import process_query
        from Backend.TextToSpeech import TextToSpeech

        self.label.setText("⚡ Processing...")
        answer = process_query(query)

        self.label.setText("🤖 Thinking...")
        ShowTextToScreen("")
        self.typeWriterEffect(answer)

        print("DEBUG: Answer:", answer)

        TextToSpeech(answer)

    def SpeechRecogText(self):
        try:
            with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
                messages = file.read()
            self.label.setText(messages)
        except FileNotFoundError:
            self.label.setText("Ready...")
        except Exception as e:
            print(f"Error reading status: {e}")

    def load_icon(self, path, width=60, height=60):
        pixmap = QPixmap(path)
        new_pixmap = pixmap.scaled(width, height)
        self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        print("DEBUG: toggle_icon() method called")

        # Check if thread is already running
        if self.thread is not None and self.thread.isRunning():
            print("DEBUG: Thread already running, preventing double trigger")
            return  # prevent double trigger while running

        print("DEBUG: Starting new thread for speech recognition")
        self.load_icon(GraphicsDirectoryPath("Mic_off.png"), 60, 60)

        # Create new thread and worker
        self.thread = QThread()
        self.worker = MicWorker()
        self.worker.moveToThread(self.thread)

        # Connect signals
        self.thread.started.connect(self.worker.run)
        self.worker.started.connect(
            lambda: print("DEBUG: Worker started signal received")
        )
        self.worker.started.connect(lambda: self.label.setText("🎤 Speak now..."))
        self.worker.finished.connect(self.on_speech_finished)
        self.worker.finished.connect(self.thread.quit)

        # Thread cleanup connections
        self.thread.finished.connect(self.cleanup_thread)
        self.thread.finished.connect(
            lambda: print("DEBUG: Thread finished and cleaned up")
        )

        # Start the thread
        self.thread.start()
        print("DEBUG: Thread started successfully")

        # Update UI
        self.label.setText("🎤 Speak now...")
        self.pulse_timer = QTimer(self)
        self.pulse_timer.timeout.connect(self.animateMic)
        self.pulse_timer.start(80)

    def animateMic(self):
        self.mic_pulse_value += 1

        size = 60 + (self.mic_pulse_value % 15)

        pixmap = QPixmap(GraphicsDirectoryPath("Mic_off.png"))
        new_pixmap = pixmap.scaled(
            size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        self.icon_label.setPixmap(new_pixmap)

    def typeWriterEffect(self, text):
        self.current_text = ""
        self.full_text = text
        self.index = 0

        self.type_timer = QTimer(self)
        self.type_timer.timeout.connect(self.typeNextCharacter)
        self.type_timer.start(25)

    def typeNextCharacter(self):
        if self.index < len(self.full_text):
            self.current_text += self.full_text[self.index]
            ShowTextToScreen(f"{Assistantname} : {self.full_text}")
            self.index += 1
        else:
            self.type_timer.stop()


class MessageScreen(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        layout = QVBoxLayout()
        label = QLabel("")
        layout.addWidget(label)
        chat_section = ChatSection()
        layout.addWidget(chat_section)
        self.setLayout(layout)
        self.setStyleSheet("background-color: black;")
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)


class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.current_screen = None
        self.stacked_widget = stacked_widget
        self.initUI()

    def initUI(self):
        self.setFixedHeight(55)

        # Dark background
        self.setStyleSheet("""
            QWidget {
                background-color: #0f0f0f;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(10)

        # ===== Title =====
        title_label = QLabel(f"{str(Assistantname).capitalize()} AI")
        title_label.setStyleSheet("""
            color: #00ffff;
            font-size: 18px;
            font-weight: bold;
        """)

        # ===== Button Style =====
        button_style = """
            QPushButton {
                background-color: #1a1a1a;
                color: white;
                border: none;
                padding: 6px 15px;
                border-radius: 8px;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #2a2a2a;
            }

            QPushButton:pressed {
                background-color: #3a3a3a;
            }
        """

        # ===== Home Button =====
        home_button = QPushButton("  Home")
        home_button.setIcon(QIcon(GraphicsDirectoryPath("Home.png")))
        home_button.setStyleSheet(button_style)
        home_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))

        # ===== Chat Button =====
        message_button = QPushButton("  Chat")
        message_button.setIcon(QIcon(GraphicsDirectoryPath("Chats.png")))
        message_button.setStyleSheet(button_style)
        message_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))

        # ===== Window Controls =====
        minimize_button = QPushButton()
        minimize_button.setIcon(QIcon(GraphicsDirectoryPath("Minimize2.png")))
        minimize_button.setStyleSheet(button_style)
        minimize_button.clicked.connect(self.minimizeWindow)

        self.maximize_button = QPushButton()
        self.maximize_icon = QIcon(GraphicsDirectoryPath("Maximize.png"))
        self.restore_icon = QIcon(GraphicsDirectoryPath("Minimize.png"))
        self.maximize_button.setIcon(self.maximize_icon)
        self.maximize_button.setStyleSheet(button_style)
        self.maximize_button.clicked.connect(self.maximizeWindow)

        close_button = QPushButton()
        close_button.setIcon(QIcon(GraphicsDirectoryPath("Close.png")))
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #1a1a1a;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #aa0000;
            }
        """)
        close_button.clicked.connect(self.closeWindow)

        # ===== Layout Arrangement =====
        layout.addWidget(title_label)
        layout.addStretch(1)
        layout.addWidget(home_button)
        layout.addWidget(message_button)
        layout.addStretch(1)
        layout.addWidget(minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(close_button)

        self.draggable = True
        self.offset = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#0f0f0f"))
        super().paintEvent(event)

    def minimizeWindow(self):
        self.parent().showMinimized()

    def maximizeWindow(self):
        if self.parent().isMaximized():
            self.parent().showNormal()
            self.maximize_button.setIcon(self.maximize_icon)
        else:
            self.parent().showMaximized()
            self.maximize_button.setIcon(self.restore_icon)

    def closeWindow(self):
        self.parent().close()

    def mousePressEvent(self, event):
        if self.draggable:
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.draggable and self.offset:
            new_pos = event.globalPos() - self.offset
            self.parent().move(new_pos)

    def showMessageScreen(self):

        if self.current_screen is not None:
            self.current_screen.hide()
        message_screen = MessageScreen(self)
        layout = self.parent().layout()

        if layout is not None:
            layout.addWidget(message_screen)
        self.current_screen = message_screen

    def showInitialScreen(self):
        if self.current_screen is not None:
            self.current_screen.hide()
        initial_screen = InitialScreen(self)
        layout = self.parent().layout()
        if layout is not None:
            layout.addWidget(initial_screen)
        self.current_screen = initial_screen


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.setWindowModality(Qt.NonModal)
        self.initUI()

    def closeEvent(self, event):
        event.accept()

    def initUI(self):
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        stacked_widget = QStackedWidget(self)
        initial_screen = InitialScreen()
        message_screen = MessageScreen()
        stacked_widget.addWidget(initial_screen)
        stacked_widget.addWidget(message_screen)

        self.setGeometry(100, 100, min(1200, screen_width), min(800, screen_height))
        self.setWindowTitle("VELIX AI Assistant")
        self.setStyleSheet("""
        QMainWindow {
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #0f0c29,
                stop:0.5 #302b63,
                stop:1 #24243e
            );
        }
        """)

        top_bar = CustomTopBar(self, stacked_widget)
        self.setMenuWidget(top_bar)
        self.setCentralWidget(stacked_widget)

        self.show()
        self.raise_()
        self.activateWindow()
        self.setWindowState(self.windowState() & ~Qt.WindowMinimized | Qt.WindowActive)


def GraphicalUserInterface():
    try:
        app = QApplication(sys.argv)
        window = MainWindow()
        window.show()
        return app.exec_()
    except Exception as e:
        print(f"Error in GUI: {e}")
        return -1


if __name__ == "__main__":
    GraphicalUserInterface()
