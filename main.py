import sys
from PyQt6.QtWidgets import QApplication
from views.main_window import MainWindow
from controllers.auth_controller import AuthController


def main():
    app = QApplication(sys.argv)

    # Set application theme
    app.setStyleSheet("""
        QWidget {
            background-color: #E6E0F8;   /* lavender */
            color: black;
            font-family: Arial;
        }

        QGroupBox {
            background-color: white;
            border-radius: 12px;
            border: 1px solid #d0d0d0;
            margin-top: 8px;
        }

        QGroupBox QWidget {
            background-color: white;
        }

        QLabel {
            color: black;
        }

        QLineEdit, QComboBox {
            background-color: white;
            color: black;
            border: 1px solid #aaa;
            border-radius: 6px;
            padding: 6px;
        }
    """)

    # Create main window
    window = MainWindow()

    # Create and setup authentication controller
    auth_controller = AuthController(
        window,
        window.login_view,
        window.register_view
    )

    # Show window
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()