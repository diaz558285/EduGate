from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel

# --------- UI STYLES ---------
PRIMARY_COLOR = "MediumPurple"

BUTTON_STYLE = f"""
QPushButton {{
    background-color: {PRIMARY_COLOR};
    color: white;
    font-size: 14px;
    font-weight: bold;
    border-radius: 8px;
    padding: 6px;
}}
QPushButton:hover {{
    background-color: #8F00FF;
}}
"""

APPROVE_BTN_STYLE = """
QPushButton {
    background-color: #2ecc71;
}
QPushButton:hover {
    background-color: #27ae60;
}
"""

REJECT_BTN_STYLE = """
QPushButton {
    background-color: #e74c3c;
}
QPushButton:hover {
    background-color: #c0392b;
}
"""

TITLE_STYLE = "font-size: 30px; font-weight: bold;"
LABEL_STYLE = "font-size: 14px; font-weight: bold;"

class LogoLabel(QLabel):
    """Centered logo widget"""
    def __init__(self):
        super().__init__()
        pixmap = QPixmap("edugate.png")
        self.setPixmap(pixmap.scaled(
            160, 160,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

def create_title_label(text):
    """Create a styled title label"""
    label = QLabel(text)
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label.setStyleSheet(TITLE_STYLE)
    return label

def create_label(text, style=LABEL_STYLE):
    """Create a styled label"""
    label = QLabel(text)
    label.setStyleSheet(style)
    return label

def style_readonly_input(widget):
    """Apply readonly styling to input widget"""
    widget.setReadOnly(True)
    widget.setStyleSheet("background-color:#f2f2f2;")

def style_editable_input(widget):
    """Apply editable styling to input widget"""
    widget.setReadOnly(False)
    widget.setStyleSheet("background-color: white;")