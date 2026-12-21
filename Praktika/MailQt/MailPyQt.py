import os
import sys
import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from PyQt6 import QtWidgets, uic
from PyQt6.QtCore import QThread, pyqtSignal
 
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SENDER_EMAIL = "brotoyoto@gmail.com"
APP_PASSWORD = "azma wypl qsne uqlx"

class MailSenderThread(QThread):
    finished_signal = pyqtSignal(bool,str)

    def __init__(self, to_email, subject, body, file_paths = None):
        super().__init__()
        self.to_email = to_email
        self.subject = subject
        self.body = body
        self.file_paths = file_paths or []
    
    def run(self):
        try:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = self.to_email
            msg['Subject'] = self.subject
            msg.attach(MIMEText(self.body, 'plain', 'utf-8'))

            for path in self.file_paths:
                if os.path.isfile(path):
                    filename = os.path.basename(path)
                    with open(path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        'attachment',
                        filename=('utf-8', '', filename)
                    )
                    msg.attach(part)

            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout = 15) as server:
                server.login(SENDER_EMAIL, APP_PASSWORD)
                server.send_message(msg)

            self.finished_signal.emit(True, "Письмо успешно отправленно!")
        except Exception as e:
            self.finished_signal.emit(False, f'Ошибка отправки: {e}')

class Email(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("Email.ui", self)

        self.attached_files = []
        self.send_button.clicked.connect(self.start_sending)
        self.attach_button.clicked.connect(self.select_files)

    def select_files(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self,
            "Выберите файл для отправки",
            "",
            "Все файлы (*)"
        )
        if files:
            self.attached_files = files
            names = ", ".join(os.path.basename(f) for f in files)
            self.file_label.setText(f"Выбрано: {names}")

    def start_sending(self):
        to_email = self.email_input.text().strip()
        subject = self.subject_input.text().strip()
        body = self.body_input.text()

        if not to_email:
            QtWidgets.QMessageBox.warning(self, "Внимание", "Введите email получателя")
            return

        self.send_button.setEnabled(False)
        self.send_button.setText("Отправка. . . ")

        self.thread = MailSenderThread(to_email, subject, body, self.attached_files)
        self.thread.finished_signal.connect(self.on_finished)
        self.thread.start()

    def on_finished(self, success, message):
        self.send_button.setEnabled(True)
        self.send_button.setText("Отправить")

        if success:
            QtWidgets.QMessageBox.information(self, "Успех", message)
            self.body_input.clear()
            self.attached_files = []
            self.file_label.setText("File not select")
        else:
            QtWidgets.QMessageBox.critical(self, "Errors Bruh", message)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Email()
    window.show()
    sys.exit(app.exec())