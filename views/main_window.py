from PyQt6.QtWidgets import QWidget, QStackedLayout, QMessageBox
from views.login_view import LoginView
from views.register_view import RegisterView

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EduGate - SHS Enrollment System")
        self.resize(1000, 900)
        self.setMinimumSize(900, 700)

        self.stack = QStackedLayout()
        self.setLayout(self.stack)

        # Create views
        self.login_view = LoginView()
        self.register_view = RegisterView()

        self.stack.addWidget(self.login_view)
        self.stack.addWidget(self.register_view)

    def switch_to_login(self):
        self.stack.setCurrentIndex(0)

    def switch_to_register(self):
        self.stack.setCurrentIndex(1)

    def add_dashboard(self, dashboard, index=2):
        """Add dashboard widget to stack"""
        if self.stack.count() > index:
            old_widget = self.stack.widget(index)
            self.stack.removeWidget(old_widget)
            old_widget.deleteLater()
        self.stack.addWidget(dashboard)
        self.stack.setCurrentWidget(dashboard)

    def switch_to_dashboard(self, dashboard):
        self.stack.setCurrentWidget(dashboard)

    def show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def show_warning(self, title, message):
        QMessageBox.warning(self, title, message)

    def show_info(self, title, message):
        QMessageBox.information(self, title, message)

    def cleanup_dashboards(self):
        """Remove all dashboards except login and register"""
        while self.stack.count() > 2:
            widget = self.stack.widget(2)
            self.stack.removeWidget(widget)
            widget.deleteLater()