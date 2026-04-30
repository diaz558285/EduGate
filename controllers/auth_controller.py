from PyQt6.QtCore import pyqtSignal, QObject, QTimer
from models.user_model import UserModel


class AuthController(QObject):
    login_successful = pyqtSignal(dict)  # Emits user data
    login_failed = pyqtSignal(str)  # Emits error message
    registration_successful = pyqtSignal(str)  # Emits email
    registration_failed = pyqtSignal(str)  # Emits error message

    def __init__(self, main_window, login_view, register_view):
        super().__init__()
        self.main_window = main_window
        self.login_view = login_view
        self.register_view = register_view
        self._connect_signals()

    def _connect_signals(self):
        """Connect view signals to controller methods"""
        self.login_view.login_btn.clicked.connect(self.handle_login)
        self.login_view.register_btn.clicked.connect(self.show_register)
        self.login_view.role_box.currentTextChanged.connect(self._on_role_changed)

        self.register_view.register_btn.clicked.connect(self.handle_registration)
        self.register_view.back_btn.clicked.connect(self.show_login)

        self.login_successful.connect(self._on_login_success)
        self.login_failed.connect(self._on_login_failed)
        self.registration_successful.connect(self._on_registration_success)
        self.registration_failed.connect(self._on_registration_failed)

    def _on_role_changed(self, role):
        """Show/hide register button based on role"""
        if role == "Student":
            self.login_view.register_btn.show()
        else:
            self.login_view.register_btn.hide()

    def show_register(self):
        """Switch to registration screen"""
        self.register_view.clear()
        self.main_window.switch_to_register()

    def show_login(self):
        """Switch to login screen"""
        self.login_view.clear_inputs()
        self.main_window.switch_to_login()

    def handle_login(self):
        """Process login"""
        try:
            email = self.login_view.get_email()
            password = self.login_view.get_password()
            role = self.login_view.get_role()

            if not email or not password:
                self.login_failed.emit("Please enter both email and password")
                return

            user = UserModel.authenticate_user(email, password)

            if not user:
                self.login_failed.emit("Invalid credentials")
                return

            if user["role"] != role:
                self.login_failed.emit("Incorrect role selected")
                return

            # Save login history
            UserModel.save_login_history(user["email"], user["role"])

            self.login_successful.emit(user)

        except Exception as e:
            self.login_failed.emit(str(e))

    def _on_login_success(self, user):
        """Handle successful login"""
        role = user.get("role")
        if role == "Admin":
            from controllers.admin_controller import AdminController
            admin_controller = AdminController(self.main_window, user)
            admin_controller.show_dashboard()
        else:
            from controllers.student_controller import StudentController
            student_controller = StudentController(self.main_window, user)
            student_controller.show_dashboard()

    def _on_login_failed(self, message):
        """Handle login failure"""
        self.main_window.show_warning("Login Error", message)

    def handle_registration(self):
        """Process registration"""
        try:
            data = self.register_view.get_data()

            # Validation
            errors = []
            if not data["name"] or not data["email"] or not data["password"]:
                errors.append("Please fill in all required fields")

            if data["email"] and not data["email"].endswith("@gmail.com"):
                errors.append("Email should contain @gmail.com")

            if data["password"] and len(data["password"]) != 6:
                errors.append("Password needs exactly 6 characters")

            if errors:
                self.registration_failed.emit(" \n& ".join(errors))
                return

            if UserModel.email_exists(data["email"]):
                self.registration_failed.emit("Email already registered")
                return

            UserModel.register_user(data["name"], data["email"], data["password"])
            self.registration_successful.emit(data["email"])

        except Exception as e:
            self.registration_failed.emit(str(e))

    def _on_registration_success(self, email):
        """Handle successful registration"""
        self.register_view.set_error("Registration successful! Redirecting to login...", is_success=True)
        self.login_view.email_input.setText(email)
        self.login_view.password_input.clear()
        QTimer.singleShot(800, self.show_login)

    def _on_registration_failed(self, message):
        """Handle registration failure"""
        self.register_view.set_error(message)