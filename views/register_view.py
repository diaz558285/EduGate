from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QGroupBox
)
from views.common_widgets import BUTTON_STYLE, create_title_label

class RegisterView(QWidget):
    def __init__(self):
        super().__init__()
        self.name_input = None
        self.email_input = None
        self.password_input = None
        self.error_label = None
        self.register_btn = None
        self.back_btn = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        title = create_title_label("Student Registration")

        # Input fields
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email (@gmail.com)")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password (6 characters)")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.error_label = QLabel("")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_label.setStyleSheet("color: red; font-size: 16px; margin: 10px 0;")

        for field in (self.name_input, self.email_input, self.password_input):
            field.setFixedHeight(40)
            field.setStyleSheet("font-size: 15px; padding: 5px;")

        box = QGroupBox()
        box.setFixedWidth(600)
        box_layout = QVBoxLayout(box)
        box_layout.setSpacing(15)
        box_layout.setContentsMargins(30, 30, 30, 30)

        # Labels and inputs with better spacing
        label_style = "font-size: 15px; font-weight: bold; color: #333;"

        for lbl_text, field in [
            ("Full Name:", self.name_input),
            ("Email:", self.email_input),
            ("Password:", self.password_input)
        ]:
            lbl = QLabel(lbl_text)
            lbl.setStyleSheet(label_style)
            box_layout.addWidget(lbl)
            box_layout.addWidget(field)
            box_layout.addSpacing(5)

        box.setLayout(box_layout)

        # Buttons
        self.register_btn = QPushButton("Register")
        self.register_btn.setFixedHeight(35)
        self.register_btn.setFixedWidth(140)
        self.register_btn.setStyleSheet(BUTTON_STYLE)

        self.back_btn = QPushButton("Back to Login")
        self.back_btn.setFixedHeight(35)
        self.back_btn.setFixedWidth(140)
        self.back_btn.setStyleSheet(BUTTON_STYLE)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        btn_layout.addStretch()
        btn_layout.addWidget(self.register_btn, 1)
        btn_layout.addWidget(self.back_btn, 1)
        btn_layout.addStretch()

        # Main layout assembly
        layout.addStretch()
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(30)
        layout.addWidget(box, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.error_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(20)
        layout.addLayout(btn_layout)
        layout.addStretch()

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "email": self.email_input.text().strip(),
            "password": self.password_input.text().strip()
        }

    def set_error(self, message, is_success=False):
        color = "green" if is_success else "red"
        self.error_label.setStyleSheet(f"color: {color}; font-size: 16px; margin: 10px 0;")
        self.error_label.setText(message)

    def clear(self):
        self.name_input.clear()
        self.email_input.clear()
        self.password_input.clear()
        self.error_label.clear()

    def set_email(self, email):
        self.email_input.setText(email)