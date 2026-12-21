import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPushButton, QLabel, QSpinBox
)
from PyQt6.QtNetwork import QTcpServer, QHostAddress, QNetworkInterface, QAbstractSocket



class ChatServerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Чат-Сервер (PyQt6)")
        self.resize(480, 380)

        self.server = QTcpServer(self)
        self.server.newConnection.connect(self._on_new_connection)
        self.clients = []

        self._init_ui()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        local_ip = self._get_local_ip()
        lbl_ip = QLabel(f"<b>Ваш IP в сети:</b> {local_ip}")
        layout.addWidget(lbl_ip)

        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("Порт:"))
        self.spin_port = QSpinBox()
        self.spin_port.setRange(1024, 65535)
        self.spin_port.setValue(5555)
        top_layout.addWidget(self.spin_port)

        self.btn_toggle = QPushButton("Запустить сервер")
        self.btn_toggle.clicked.connect(self._toggle_server)
        top_layout.addWidget(self.btn_toggle)
        layout.addLayout(top_layout)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        layout.addWidget(self.log_box)

    def _get_local_ip(self):
        for address in QNetworkInterface.allAddresses():
            if address.protocol() == QAbstractSocket.NetworkLayerProtocol.IPv4Protocol and not address.isLoopback():
                return address.toString()
        return "127.0.0.1"

    def _toggle_server(self):
        if self.server.isListening():
            for client in self.clients:
                client.disconnectFromHost()
            self.clients.clear()
            self.server.close()
            self.btn_toggle.setText("Запустить сервер")
            self.spin_port.setEnabled(True)
            self.log_box.append("🔴 Сервер остановлен.")
        else:
            port = self.spin_port.value()
            if self.server.listen(QHostAddress.SpecialAddress.Any, port):
                self.btn_toggle.setText("Остановить сервер")
                self.spin_port.setEnabled(False)
                self.log_box.append(f"🟢 Сервер запущен на порту {port}.")
            else:
                self.log_box.append(f"⚠️ Ошибка запуска: {self.server.errorString()}")

    def _on_new_connection(self):
        client_socket = self.server.nextPendingConnection()
        client_socket.readyRead.connect(lambda: self._on_ready_read(client_socket))
        client_socket.disconnected.connect(lambda: self._on_disconnected(client_socket))
        self.clients.append(client_socket)

        ip = client_socket.peerAddress().toString().replace("::ffff:", "")
        self.log_box.append(f"➕ Подключился клиент: {ip}")

    def _on_ready_read(self, sender_socket):
        data = sender_socket.readAll().data().decode("utf-8", errors="ignore").strip()
        message_clean = data
        if not message_clean:
            return

        self.log_box.append(f"💬 {message_clean}")
        for client in self.clients:
            client.write((message_clean + "\n").encode("utf-8"))

    def _on_disconnected(self, client_socket):
        if client_socket in self.clients:
            self.clients.remove(client_socket)
        self.log_box.append("➖ Клиент отключился.")
        client_socket.deleteLater()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatServerWindow()
    window.show()
    sys.exit(app.exec())
