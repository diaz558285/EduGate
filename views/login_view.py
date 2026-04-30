from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QGroupBox
)
from views.common_widgets import (
    BUTTON_STYLE, LogoLabel, create_title_label
)

class LoginView(QWidget):
    def __init__(self):
        super().__init__()
        self.email_input = None
        self.password_input = None
        self.role_box = None
        self.login_btn = None
        self.register_btn = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)

        logo = LogoLabel()

        title = create_title_label(
            "Welcome to Senior High School Enrollment System\n"
        )

        # Role dropdown
        self.role_box = QComboBox()
        self.role_box.addItems(["Student", "Admin"])

        # Login fields
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        # Left layout (login)
        login_group = QGroupBox()
        login_group.setFixedSize(350, 240)
        login_group.setStyleSheet("font-size: 16px; font-weight: normal;")

        login_layout = QVBoxLayout()

        login_label = QLabel("Login")
        login_label.setStyleSheet("font-size: 23px; font-weight: bold;")

        self.login_btn = QPushButton("Login")
        self.login_btn.setStyleSheet(BUTTON_STYLE)

        self.register_btn = QPushButton("Register")
        self.register_btn.setStyleSheet(BUTTON_STYLE)
        self.register_btn.hide()

        self.role_box.currentTextChanged.connect(self._toggle_register_button)
        self._toggle_register_button(self.role_box.currentText())

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.login_btn)
        btn_layout.addWidget(self.register_btn)

        login_layout.addStretch()
        login_layout.addWidget(login_label, alignment=Qt.AlignmentFlag.AlignCenter)
        login_layout.addSpacing(15)
        login_layout.addWidget(self.email_input)
        login_layout.addSpacing(10)
        login_layout.addWidget(self.password_input)
        login_layout.addSpacing(15)
        login_layout.addLayout(btn_layout)
        login_layout.addStretch()

        login_group.setLayout(login_layout)

        # Right layout (role)
        role_group = QGroupBox("Select Role")
        role_group.setStyleSheet("font-size: 19px; font-weight: bold; ")
        role_group.setFixedSize(350, 180)

        role_layout = QVBoxLayout()
        role_layout.setContentsMargins(15, 30, 15, 15)
        role_layout.addSpacing(10)
        role_layout.addWidget(self.role_box)
        role_layout.addStretch()

        role_group.setLayout(role_layout)

        # Main body layout
        body_layout = QHBoxLayout()
        body_layout.addStretch()
        body_layout.addWidget(login_group)
        body_layout.addSpacing(30)
        body_layout.addWidget(role_group)
        body_layout.addStretch()

        main_layout.addSpacing(130)
        main_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addSpacing(15)
        main_layout.addWidget(title)
        main_layout.addSpacing(40)
        main_layout.addLayout(body_layout)
        main_layout.addStretch()

    def get_email(self):
        return self.email_input.text()

    def get_password(self):
        return self.password_input.text()

    def get_role(self):
        return self.role_box.currentText()

    def set_role(self, role):
        self.role_box.setCurrentText(role)

    def clear_inputs(self):
        self.email_input.clear()
        self.password_input.clear()

    def _toggle_register_button(self, role):
        if role == "Student":
            self.register_btn.show()
        else:
            self.register_btn.hide()