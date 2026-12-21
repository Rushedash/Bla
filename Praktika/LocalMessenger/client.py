import sys
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel, QSpinBox, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtNetwork import QTcpSocket


class ChatClientWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Чат (PyQt6)")
        self.resize(620, 520)

        self.socket = QTcpSocket(self)
        self.socket.connected.connect(self._on_connected)
        self.socket.disconnected.connect(self._on_disconnected)
        self.socket.readyRead.connect(self._on_ready_read)
        self.socket.errorOccurred.connect(self._on_error)

        self._init_ui()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(10)

        top_bar = QHBoxLayout()

        left_badge = QFrame()
        left_badge.setStyleSheet("""
            QFrame {
                background-color: #eef2f5;
                border: 1px solid #cfd8dc;
                border-radius: 6px;
            }
            QLabel { border: none; font-weight: bold; color: #37474f; }
        """)
        left_layout = QHBoxLayout(left_badge)
        left_layout.setContentsMargins(10, 6, 10, 6)

        left_layout.addWidget(QLabel("IP:"))
        self.input_ip = QLineEdit("127.0.0.1")
        self.input_ip.setFixedWidth(115)
        left_layout.addWidget(self.input_ip)

        left_layout.addSpacing(8)
        left_layout.addWidget(QLabel("Порт:"))
        self.spin_port = QSpinBox()
        self.spin_port.setRange(1024, 65535)
        self.spin_port.setValue(5555)
        left_layout.addWidget(self.spin_port)

        self.btn_connect = QPushButton("Подключиться")
        self.btn_connect.setStyleSheet("padding: 4px 10px; font-weight: bold;")
        self.btn_connect.clicked.connect(self._toggle_connection)
        left_layout.addWidget(self.btn_connect)

        top_bar.addWidget(left_badge)
        top_bar.addStretch()


        right_badge = QFrame()
        right_badge.setStyleSheet("""
            QFrame {
                background-color: #eef2f5;
                border: 1px solid #cfd8dc;
                border-radius: 6px;
            }
            QLabel { border: none; font-weight: bold; color: #37474f; }
        """)
        right_layout = QHBoxLayout(right_badge)
        right_layout.setContentsMargins(10, 6, 10, 6)

        right_layout.addWidget(QLabel("Ник:"))
        self.input_nick = QLineEdit("Игрок 1")
        self.input_nick.setFixedWidth(120)
        right_layout.addWidget(self.input_nick)

        top_bar.addWidget(right_badge)
        main_layout.addLayout(top_bar)

        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setStyleSheet("font-size: 13px; background-color: #000000;")
        main_layout.addWidget(self.chat_history, stretch=1)

        bottom_layout = QVBoxLayout()
        bottom_layout.setSpacing(6)

        self.input_message = QLineEdit()
        self.input_message.setPlaceholderText("Введите сообщение сюда...")
        self.input_message.setMinimumHeight(36)
        self.input_message.setStyleSheet("font-size: 13px; padding: 4px 8px;")
        self.input_message.setEnabled(False)
        self.input_message.returnPressed.connect(self._send_message)
        bottom_layout.addWidget(self.input_message)

        self.btn_send = QPushButton("Отправить")
        self.btn_send.setMinimumHeight(36)
        self.btn_send.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                font-size: 13px;
                border-radius: 5px;
            }
            QPushButton:disabled {
                background-color: #b0bec5;
            }
            QPushButton:hover:!disabled {
                background-color: #1976D2;
            }
        """)
        self.btn_send.setEnabled(False)
        self.btn_send.clicked.connect(self._send_message)
        bottom_layout.addWidget(self.btn_send)

        main_layout.addLayout(bottom_layout)

    def _toggle_connection(self):
        if self.socket.state() == QTcpSocket.SocketState.ConnectedState:
            self.socket.disconnectFromHost()
        else:
            ip = self.input_ip.text().strip()
            port = self.spin_port.value()
            if not ip:
                QMessageBox.warning(self, "Ошибка", "Укажите IP-адрес сервера.")
                return
            self.btn_connect.setEnabled(False)
            self.chat_history.append(f"<i>Подключение к {ip}:{port}...</i>")
            self.socket.connectToHost(ip, port)

    def _on_connected(self):
        self.btn_connect.setEnabled(True)
        self.btn_connect.setText("Отключиться")
        self.input_ip.setEnabled(False)
        self.spin_port.setEnabled(False)
        self.input_nick.setEnabled(False)
        self.input_message.setEnabled(True)
        self.btn_send.setEnabled(True)
        self.input_message.setFocus()

        nick = self.input_nick.text().strip() or "Аноним"
        self.socket.write(f"*** {nick} присоединился к чату ***\n".encode("utf-8"))

    def _on_disconnected(self):
        self.btn_connect.setEnabled(True)
        self.btn_connect.setText("Подключиться")
        self.input_ip.setEnabled(True)
        self.spin_port.setEnabled(True)
        self.input_nick.setEnabled(True)
        self.input_message.setEnabled(False)
        self.btn_send.setEnabled(False)
        self.chat_history.append("<i>Вы отключились от сервера.</i>")

    def _on_error(self, socket_error):
        self.btn_connect.setEnabled(True)
        self.chat_history.append(f"<span style='color:red;'>Ошибка подключения: {self.socket.errorString()}</span>")

    def _send_message(self):
        text = self.input_message.text().strip()
        if not text:
            return

        nick = self.input_nick.text().strip() or "Аноним"
        time_str = datetime.now().strftime("%H:%M")
        formatted_msg = f"[{time_str}] <b>{nick}:</b> {text}\n"

        self.socket.write(formatted_msg.encode("utf-8"))
        self.input_message.clear()

    def _on_ready_read(self):
        data = self.socket.readAll().data().decode("utf-8", errors="ignore")
        for line in data.splitlines():
            if line.strip():
                self.chat_history.append(line)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatClientWindow()
    window.show()
    sys.exit(app.exec())
