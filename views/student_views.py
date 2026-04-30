from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QGroupBox, QTableWidget, QTableWidgetItem, QStackedWidget
)
from views.common_widgets import (
    BUTTON_STYLE, LABEL_STYLE, create_title_label,
    style_readonly_input, style_editable_input
)

class ProfileWidget(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name_input = None
        self.email_input = None
        self.role_input = None
        self.student_id_input = None
        self.status_input = None
        self.gender_input = None
        self.contact_input = None
        self.grade_input = None
        self.strand_input = None
        self.save_btn = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("My Profile")

        box = QGroupBox()
        box.setFixedWidth(650)
        box_layout = QVBoxLayout(box)

        label_style = "font-size: 17px; font-weight: bold;"

        # Create input fields
        self.name_input = QLineEdit(self.user.get("name", ""))
        self.email_input = QLineEdit(self.user.get("email", ""))
        style_readonly_input(self.email_input)

        self.role_input = QLineEdit(self.user.get("role", "Student"))
        self.student_id_input = QLineEdit(str(self.user.get("student_id", "N/A")))
        self.status_input = QLineEdit(self.user.get("enrollment_status", "Not Enrolled"))

        self.gender_input = QLineEdit(self.user.get("gender", "N/A"))
        self.contact_input = QLineEdit(self.user.get("contact_number", ""))
        self.grade_input = QLineEdit(self.user.get("grade_level", "N/A"))
        self.strand_input = QLineEdit(self.user.get("strand", "N/A"))

        # read-only fields
        for field in (self.gender_input, self.grade_input, self.strand_input):
            style_readonly_input(field)
            field.setFixedHeight(35)

        style_editable_input(self.contact_input)

        for field in (self.role_input, self.student_id_input, self.status_input):
            style_readonly_input(field)
            field.setFixedHeight(35)

            # Add fields to layout
        def add_field(label_text, field):
            lbl = QLabel(label_text)
            lbl.setStyleSheet(label_style)
            box_layout.addWidget(lbl)
            box_layout.addWidget(field)

        add_field("Name", self.name_input)
        add_field("Email", self.email_input)
        add_field("Role", self.role_input)
        add_field("Student ID", self.student_id_input)
        add_field("Gender", self.gender_input)
        add_field("Contact Number", self.contact_input)
        add_field("Grade Level", self.grade_input)
        add_field("Strand", self.strand_input)
        add_field("Enrollment Status", self.status_input)

        self.save_btn = QPushButton("Save Changes")
        self.save_btn.setStyleSheet(BUTTON_STYLE)

        box_layout.addSpacing(10)
        box_layout.addWidget(self.save_btn)

        layout.addStretch()
        layout.addWidget(title)
        layout.addSpacing(15)
        layout.addWidget(box, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "contact_number": self.contact_input.text().strip(),
            "email": self.user["email"]
        }

    def refresh(self, user):
        self.user = user
        self.name_input.setText(user.get("name", ""))
        self.email_input.setText(user.get("email", ""))
        self.role_input.setText(user.get("role", "Student"))
        self.student_id_input.setText(str(user.get("student_id", "N/A")))

        status = user.get("enrollment_status") or "Not Enrolled"
        self.status_input.setText(status)

        self.gender_input.setText(user.get("gender", "N/A"))
        self.contact_input.setText(user.get("contact_number", ""))
        self.grade_input.setText(user.get("grade_level", "N/A"))
        self.strand_input.setText(user.get("strand", "N/A"))


class EnrollmentFormView(QWidget):
    def __init__(self, user, student_id):
        super().__init__()
        self.user = user
        self.student_id = student_id
        self.gender_box = None
        self.grade_box = None
        self.strand_box = None
        self.previous_school = None
        self.contact_number = None
        self.guardian_name = None
        self.guardian_contact = None
        self.error_label = None
        self.submit_btn = None
        self.back_btn = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(12)

        title = create_title_label("Student Enrollment Form")

        box = QGroupBox("Enrollment Information")
        box.setFixedWidth(650)
        box.setStyleSheet("""
            QGroupBox {
                font-size: 18px;
                font-weight: bold;
                border: 1px solid #777;
                border-radius: 8px;
                margin-top: 15px;
                margin-bottom: 15px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px 0 5px;
            }
        """)

        box_layout = QVBoxLayout(box)
        box_layout.setSpacing(8)
        box_layout.setContentsMargins(25, 25, 25, 25)

        readonly_style = """
            QLineEdit {
                background-color: #f2f2f2;
                color: #555;
                font-size: 16px;
                height: 32px;
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 4px;
                margin-bottom: 15px;
            }
        """

        editable_style = """
            QLineEdit {
                font-size: 16px;
                height: 32px;
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 4px;
                margin-bottom: 15px;
            }
        """

        combo_style = """
            QComboBox {
                font-size: 16px;
                height: 32px;
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 4px;
                margin-bottom: 15px;
            }
        """

        label_style = "font-size: 15px; font-weight: bold; color: #333;"

        # Auto-filled fields
        student_id_input = QLineEdit(str(self.student_id))
        name_input = QLineEdit(self.user["name"])
        email_input = QLineEdit(self.user["email"])

        for field in (student_id_input, name_input, email_input):
            field.setReadOnly(True)
            field.setStyleSheet(readonly_style)
            field.setFixedHeight(43)

        # User input fields
        self.gender_box = QComboBox()
        self.gender_box.addItem("Select Gender")
        self.gender_box.model().item(0).setEnabled(False)
        self.gender_box.addItems(["Male", "Female", "Other"])
        self.gender_box.setStyleSheet(combo_style)
        self.gender_box.setFixedHeight(43)

        self.previous_school = QLineEdit()
        self.previous_school.setStyleSheet(editable_style)
        self.previous_school.setFixedHeight(43)

        self.contact_number = QLineEdit()
        self.contact_number.setStyleSheet(editable_style)
        self.contact_number.setFixedHeight(43)

        self.guardian_name = QLineEdit()
        self.guardian_name.setStyleSheet(editable_style)
        self.guardian_name.setFixedHeight(43)

        self.guardian_contact = QLineEdit()
        self.guardian_contact.setStyleSheet(editable_style)
        self.guardian_contact.setFixedHeight(43)

        self.grade_box = QComboBox()
        self.grade_box.addItem("Select Grade Level")
        self.grade_box.model().item(0).setEnabled(False)
        self.grade_box.addItems(["Grade 11", "Grade 12"])
        self.grade_box.setStyleSheet(combo_style)
        self.grade_box.setFixedHeight(43)

        self.strand_box = QComboBox()
        self.strand_box.addItem("Select Strand")
        self.strand_box.model().item(0).setEnabled(False)
        self.strand_box.addItems(["STEM", "ABM", "HUMSS", "GAS", "TVL"])
        self.strand_box.setStyleSheet(combo_style)
        self.strand_box.setFixedHeight(43)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: red; font-size: 14px;")

        # Add fields
        for lbl_text, field in [
            ("Student ID", student_id_input),
            ("Full Name", name_input),
            ("Email", email_input),
            ("Gender", self.gender_box),
            ("Previous School", self.previous_school),
            ("Contact Number", self.contact_number),
            ("Guardian Name", self.guardian_name),
            ("Guardian Contact", self.guardian_contact),
            ("Grade Level", self.grade_box),
            ("Strand", self.strand_box),
        ]:
            lbl = QLabel(lbl_text)
            lbl.setStyleSheet(label_style)
            box_layout.addWidget(lbl)
            box_layout.addWidget(field)

        # Buttons
        self.submit_btn = QPushButton(" Submit Enrollment ")
        self.submit_btn.setFixedHeight(38)
        self.submit_btn.setStyleSheet(BUTTON_STYLE)

        self.back_btn = QPushButton(" ← Back to Dashboard ")
        self.back_btn.setFixedHeight(36)
        self.back_btn.setStyleSheet(BUTTON_STYLE)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.back_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.submit_btn)

        box_layout.addWidget(self.error_label)
        box_layout.addSpacing(10)
        box_layout.addLayout(btn_layout)

        layout.addStretch()
        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addWidget(box, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()

    def get_data(self):
        return {
            "student_id": self.student_id,
            "gender": self.gender_box.currentText(),
            "grade": self.grade_box.currentText(),
            "strand": self.strand_box.currentText(),
            "previous_school": self.previous_school.text().strip(),
            "contact": self.contact_number.text().strip(),
            "guardian_name": self.guardian_name.text().strip(),
            "guardian_contact": self.guardian_contact.text().strip(),
        }

    def get_validation_errors(self):
        """Validate form data"""
        errors = []
        data = self.get_data()

        if (self.gender_box.currentIndex() == 0 or
                self.grade_box.currentIndex() == 0 or
                self.strand_box.currentIndex() == 0 or
                not data["previous_school"] or
                not data["guardian_name"]):
            errors.append("Please complete all required fields.")

        contact = data["contact"]
        if contact and not (contact.isdigit() and len(contact) == 11 and contact.startswith("09")):
            errors.append("Contact number must start with 09 and be 11 digits.")

        guardian = data["guardian_contact"]
        if guardian and not (guardian.isdigit() and len(guardian) == 11 and guardian.startswith("09")):
            errors.append("Guardian contact must start with 09 and be 11 digits.")

        return errors

    def set_error(self, message):
        self.error_label.setText(message)
        self.error_label.setStyleSheet("color: red; font-size: 14px;")


class EnrollmentStatusView(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.main_layout = None
        self.enroll_btn = None
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.render_content()

    def render_content(self):
        """Render enrollment status or button"""
        # Clear layout
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        status = self.user.get("enrollment_status")

        if status in ("Pending", "Approved", "Rejected"):
            status_box = QGroupBox("Enrollment Status")
            status_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            status_box.setStyleSheet("font-size: 30px;")
            status_box.setFixedWidth(600)

            box_layout = QVBoxLayout(status_box)
            box_layout.setContentsMargins(30, 45, 30, 45)
            box_layout.setSpacing(12)

            status_color = {
                "Pending": "#f39c12",
                "Approved": "#27ae60",
                "Rejected": "#c0392b"
            }.get(status, "#333")

            status_message = ""
            if status == "Pending":
                status_message = "<i>Waiting for admin approval.</i>"
            elif status == "Approved":
                status_message = "<i>You are officially enrolled.</i>"
            elif status == "Rejected":
                status_message = "<i>Your enrollment was rejected. Please contact the registrar.</i>"

            info = QLabel(
                f"<b>Status:</b> <span style='color:{status_color}'>{status}</span><br><br>"
                f"<b>Student ID:</b> {self.user.get('student_id')}<br>"
                f"<b>Grade:</b> {self.user.get('grade_level')}<br>"
                f"<b>Strand:</b> {self.user.get('strand')}<br><br>"
                f"{status_message}"
            )
            info.setStyleSheet("font-size: 16px;")

            box_layout.addSpacing(10)
            box_layout.addWidget(info)

            self.main_layout.addStretch()
            self.main_layout.addWidget(status_box, alignment=Qt.AlignmentFlag.AlignCenter)
            self.main_layout.addStretch()

        else:
            message = QLabel("You are not enrolled yet.")
            message.setStyleSheet("font-size: 35px;")
            message.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.enroll_btn = QPushButton("Start Enrollment")
            self.enroll_btn.setFixedHeight(45)
            self.enroll_btn.setFixedWidth(200)
            self.enroll_btn.setStyleSheet(BUTTON_STYLE)

            self.main_layout.addStretch()
            self.main_layout.addWidget(message)
            self.main_layout.addSpacing(20)
            self.main_layout.addWidget(self.enroll_btn, alignment=Qt.AlignmentFlag.AlignCenter)
            self.main_layout.addStretch()

    def refresh(self, user):
        self.user = user
        self.render_content()


class ClassScheduleView(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("Official Class Schedule")
        layout.addWidget(title)
        layout.addSpacing(15)

        if self.user.get("enrollment_status") != "Approved":
            msg = QLabel("Class schedule is available after enrollment approval.")
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            msg.setStyleSheet("font-size: 16px;")
            layout.addWidget(msg)
            layout.addStretch()
            return

        # Create schedule table placeholder
        box = QGroupBox()
        box_layout = QVBoxLayout(box)
        box_layout.setContentsMargins(25, 25, 25, 25)

        # This will be populated by controller
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Subject", "Day", "Time"])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.style_table(self.table)

        box_layout.addWidget(self.table)
        layout.addWidget(box)
        layout.addStretch()

    def set_schedule_data(self, schedules):
        # Remove old rows
        self.table.setRowCount(0)

        if not schedules:
            self.table.setRowCount(0)

            # Clear layout above table area
            parent_layout = self.table.parent().layout()

            # remove old widgets safely
            for i in reversed(range(parent_layout.count())):
                widget = parent_layout.itemAt(i).widget()
                if widget:
                    widget.setParent(None)

            empty = QLabel("No class schedule assigned yet.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("font-size: 16px; color: gray;")

            parent_layout.addWidget(empty)
            return

        # restore table if needed
        self.table.setRowCount(len(schedules))

        for row, s in enumerate(schedules):
            self.table.setItem(row, 0, QTableWidgetItem(s.get("subject_name", "")))
            self.table.setItem(row, 1, QTableWidgetItem(s.get("day", "")))
            self.table.setItem(row, 2, QTableWidgetItem(s.get("time_slot", "")))

    def style_table(self, table):
        """Apply styling to table"""
        table.setMinimumHeight(320)
        table.setSizeAdjustPolicy(QTableWidget.SizeAdjustPolicy.AdjustToContents)
        table.horizontalHeader().setStretchLastSection(True)
        table.verticalHeader().setDefaultSectionSize(42)
        table.setStyleSheet("""
            QTableWidget {
                font-size: 14px;
            }
            QHeaderView::section {
                font-size: 14px;
                font-weight: bold;
                padding: 6px;
            }
        """)

    def refresh(self, user):
        self.user = user
        # Reinitialize to show updated status
        self.clear_layout()
        self.init_ui()

    def clear_layout(self):
        layout = self.layout()
        if layout:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.setParent(None)
                    widget.deleteLater()


class StudentDashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self.sidebar_layout = None
        self.content_layout = None
        self.name_label = None
        self.enroll_page_reference = None
        self.content_stack = None
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)

        # LEFT SIDEBAR
        sidebar = QGroupBox()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("font-size: 15px;")

        self.sidebar_layout = QVBoxLayout(sidebar)

        # Profile section
        profile_icon = QLabel("👤")
        profile_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        profile_icon.setStyleSheet("font-size: 40px;")

        self.name_label = QLabel("User Name")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 16px;")

        self.sidebar_layout.addWidget(profile_icon)
        self.sidebar_layout.addWidget(self.name_label)
        self.sidebar_layout.addSpacing(20)

        # Sidebar buttons
        self.btn_profile = QPushButton("👤 Profile")
        self.btn_enroll = QPushButton("📄 Enrollment Status")
        self.btn_schedule = QPushButton("📅 Class Schedule")
        self.btn_logout = QPushButton("🚪 Logout")

        for btn in (self.btn_profile, self.btn_enroll, self.btn_schedule, self.btn_logout):
            btn.setFixedHeight(40)
            btn.setStyleSheet(BUTTON_STYLE)
            self.sidebar_layout.addWidget(btn)

        self.sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)

        # RIGHT CONTENT AREA
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack)