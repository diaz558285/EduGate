from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QGroupBox, QTableWidget, QTableWidgetItem
)
from views.common_widgets import BUTTON_STYLE, APPROVE_BTN_STYLE, REJECT_BTN_STYLE, create_title_label


class LoginHistoryView(QWidget):
    def __init__(self):
        super().__init__()
        self.table = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("Login History")
        layout.addWidget(title)
        layout.addSpacing(15)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Email", "Role", "Login Time"])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.style_table(self.table)

        box = QGroupBox()
        box_layout = QVBoxLayout(box)
        box_layout.setContentsMargins(25, 25, 25, 25)
        box_layout.addWidget(self.table)

        layout.addSpacing(10)
        layout.addWidget(box)
        layout.addStretch()

    def set_data(self, records):
        """Populate table with login history"""
        if not records:
            self.table.setRowCount(0)
            empty = QLabel("No login records found.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            return

        self.table.setRowCount(len(records))
        for row, r in enumerate(records):
            self.table.setItem(row, 0, QTableWidgetItem(r.get("email", "")))
            self.table.setItem(row, 1, QTableWidgetItem(r.get("role", "")))
            self.table.setItem(row, 2, QTableWidgetItem(str(r.get("login_time", ""))))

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


class EnrollmentRequestsView(QWidget):
    def __init__(self):
        super().__init__()
        self.table = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("Enrollment Requests")
        layout.addWidget(title)
        layout.addSpacing(15)

        box = QGroupBox()
        box_layout = QVBoxLayout(box)
        box_layout.setContentsMargins(25, 25, 25, 25)

        # ✅ Create a stacked widget to switch between table and empty message
        from PyQt6.QtWidgets import QStackedWidget
        self.stack = QStackedWidget()

        # Table (index 0)
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Student ID", "Name", "Grade", "Strand", "Section", "Actions"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.style_table(self.table)
        self.stack.addWidget(self.table)

        # Empty message (index 1)
        self.empty_message = QLabel("(No pending enrollment requests.)")
        self.empty_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_message.setStyleSheet("font-size: 18px; color: #666;")
        self.empty_message.setMinimumHeight(200)
        self.stack.addWidget(self.empty_message)

        box_layout.addWidget(self.stack)
        layout.addSpacing(10)
        layout.addWidget(box)

    def set_data(self, requests):
        """Populate table with enrollment requests"""
        if not requests:
            self.table.setRowCount(0)
            self.stack.setCurrentIndex(1)  # ✅ Show empty message
            return

        self.stack.setCurrentIndex(0)  # ✅ Show table

        self.table.setRowCount(len(requests))
        self._request_rows = {}  # Store references to section boxes and buttons

        for row, student in enumerate(requests):
            self.table.setItem(row, 0, QTableWidgetItem(str(student.get("student_id", ""))))
            self.table.setItem(row, 1, QTableWidgetItem(student.get("name", "")))
            self.table.setItem(row, 2, QTableWidgetItem(student.get("grade_level", "")))
            self.table.setItem(row, 3, QTableWidgetItem(student.get("strand", "")))

            section_box = QComboBox()
            section_box.addItems(["Section A", "Section B", "Section C"])
            self.table.setCellWidget(row, 4, section_box)

            # Store reference
            self._request_rows[row] = {
                "email": student.get("email"),
                "section_box": section_box
            }

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(0, 0, 0, 0)

            approve_btn = QPushButton("Approve")
            approve_btn.setStyleSheet(APPROVE_BTN_STYLE)
            approve_btn.setProperty("row", row)
            approve_btn.setProperty("email", student.get("email"))

            reject_btn = QPushButton("Reject")
            reject_btn.setStyleSheet(REJECT_BTN_STYLE)
            reject_btn.setProperty("row", row)
            reject_btn.setProperty("email", student.get("email"))

            btn_layout.addWidget(approve_btn)
            btn_layout.addWidget(reject_btn)
            self.table.setCellWidget(row, 5, btn_widget)

    def get_section_for_email(self, email):
        """Get selected section for a student email"""
        for row, data in self._request_rows.items():
            if data["email"] == email:
                return data["section_box"].currentText()
        return None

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


class StudentRecordsView(QWidget):
    def __init__(self):
        super().__init__()
        self.search_input = None
        self.enrolled_table = None
        self.not_enrolled_table = None
        self._enrolled_rows = {}
        self._not_enrolled_rows = {}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("Student Records")
        layout.addWidget(title)
        layout.addSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by Student ID or Name")
        self.search_input.setFixedHeight(36)
        layout.addWidget(self.search_input)
        layout.addSpacing(15)

        # Enrolled students section
        enrolled_label = QLabel("Enrolled / Processed Students")
        enrolled_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(enrolled_label)

        self.enrolled_table = QTableWidget()
        self.enrolled_table.setColumnCount(7)
        self.enrolled_table.setHorizontalHeaderLabels([
            "Student ID", "Name", "Email", "Grade", "Strand", "Status", "Section"
        ])
        self.enrolled_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.style_table(self.enrolled_table)

        enrolled_box = QGroupBox()
        enrolled_layout = QVBoxLayout(enrolled_box)
        enrolled_layout.addWidget(self.enrolled_table)
        layout.addWidget(enrolled_box)

        layout.addSpacing(25)

        # Not enrolled students section
        not_label = QLabel("Not Enrolled Students")
        not_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(not_label)

        self.not_enrolled_table = QTableWidget()
        self.not_enrolled_table.setColumnCount(3)
        self.not_enrolled_table.setHorizontalHeaderLabels([
            "Student ID", "Name", "Email"
        ])
        self.not_enrolled_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.style_table(self.not_enrolled_table)

        not_box = QGroupBox()
        not_layout = QVBoxLayout(not_box)
        not_layout.addWidget(self.not_enrolled_table)
        layout.addWidget(not_box)

        layout.addStretch()

    def set_enrolled_data(self, enrolled):
        """Populate enrolled students table"""
        self._enrolled_rows = {}  # ✅ Reset first

        if not enrolled:
            self.enrolled_table.setRowCount(0)
            return

        self.enrolled_table.setRowCount(len(enrolled))
        for row in range(self.enrolled_table.rowCount()):
            self.enrolled_table.setRowHidden(row, False)

        for row, s in enumerate(enrolled):
            self.enrolled_table.setItem(row, 0, QTableWidgetItem(str(s.get("student_id", ""))))
            self.enrolled_table.setItem(row, 1, QTableWidgetItem(s.get("name", "")))
            self.enrolled_table.setItem(row, 2, QTableWidgetItem(s.get("email", "")))
            self.enrolled_table.setItem(row, 3, QTableWidgetItem(s.get("grade_level", "")))
            self.enrolled_table.setItem(row, 4, QTableWidgetItem(s.get("strand", "")))
            self.enrolled_table.setItem(row, 5, QTableWidgetItem(s.get("enrollment_status", "")))

            section_box = QComboBox()
            section_box.addItems(["Section A", "Section B", "Section C"])
            if s.get("section"):
                index = section_box.findText(s["section"])
                if index >= 0:
                    section_box.setCurrentIndex(index)

            section_box.setProperty("email", s.get("email"))
            self.enrolled_table.setCellWidget(row, 6, section_box)

            self._enrolled_rows[row] = {
                "email": s.get("email"),
                "section_box": section_box
            }

    def set_not_enrolled_data(self, not_enrolled):
        """Populate not enrolled students table"""
        self._not_enrolled_rows = {}  # ✅ Reset first

        if not not_enrolled:
            self.not_enrolled_table.setRowCount(0)
            return

        self.not_enrolled_table.setRowCount(len(not_enrolled))
        for row, s in enumerate(not_enrolled):
            self.not_enrolled_table.setItem(row, 0, QTableWidgetItem(str(s.get("student_id", ""))))
            self.not_enrolled_table.setItem(row, 1, QTableWidgetItem(s.get("name", "")))
            self.not_enrolled_table.setItem(row, 2, QTableWidgetItem(s.get("email", "")))

            self._not_enrolled_rows[row] = {
                "email": s.get("email")
            }

    def get_section_for_email(self, email):
        """Get selected section for a student"""
        if not hasattr(self, '_enrolled_rows') or not self._enrolled_rows:
            return None

        for row, data in self._enrolled_rows.items():
            if data["email"] == email:
                return data["section_box"].currentText()
        return None

    def enable_search_filter(self, callback):
        """Enable search filtering"""

        def filter_table():
            keyword = self.search_input.text().lower().strip()

            for row in range(self.enrolled_table.rowCount()):
                # ✅ SHOW ALL if search is empty
                if keyword == "":
                    self.enrolled_table.setRowHidden(row, False)
                    continue

                match = False
                for col in (0, 1):
                    item = self.enrolled_table.item(row, col)
                    if item and keyword in item.text().lower():
                        match = True
                        break

                self.enrolled_table.setRowHidden(row, not match)

        self.search_input.textChanged.connect(filter_table)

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


class ManageScheduleView(QWidget):
    def __init__(self):
        super().__init__()
        self.grade_box = None
        self.strand_box = None
        self.section_box = None
        self.table = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("Manage Schedule")
        layout.addWidget(title)
        layout.addSpacing(15)

        main_box = QGroupBox()
        main_box_layout = QVBoxLayout(main_box)
        main_box_layout.setContentsMargins(25, 25, 25, 25)
        main_box_layout.setSpacing(15)

        # Filters
        filter_box = QGroupBox()
        filter_layout = QHBoxLayout(filter_box)

        self.grade_box = QComboBox()
        self.grade_box.addItems(["Grade 11", "Grade 12"])

        self.strand_box = QComboBox()
        self.strand_box.addItems(["STEM", "ABM", "HUMSS", "GAS", "TVL"])

        self.section_box = QComboBox()
        self.section_box.addItems(["Section A", "Section B", "Section C"])

        filter_layout.addWidget(QLabel("Grade:"))
        filter_layout.addWidget(self.grade_box)
        filter_layout.addWidget(QLabel("Strand:"))
        filter_layout.addWidget(self.strand_box)
        filter_layout.addWidget(QLabel("Section:"))
        filter_layout.addWidget(self.section_box)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Subject", "Day", "Time", "Action"])
        self.table.horizontalHeader().setDefaultSectionSize(150)
        self.style_table(self.table)

        main_box_layout.addWidget(filter_box)
        main_box_layout.addWidget(self.table)

        layout.addWidget(main_box)
        layout.addStretch()

    def get_filter_values(self):
        """Get current filter values"""
        return {
            "grade": self.grade_box.currentText(),
            "strand": self.strand_box.currentText(),
            "section": self.section_box.currentText()
        }

    def set_schedule_data(self, schedules):
        """Populate table with schedule data"""
        self.table.setRowCount(len(schedules))
        self._schedule_rows = {}

        for row, s in enumerate(schedules):
            self.table.setItem(row, 0, QTableWidgetItem(s.get("subject_name", "")))

            day_box = QComboBox()
            day_box.addItems(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
            if s.get("day"):
                day_box.setCurrentText(s["day"])
            self.table.setCellWidget(row, 1, day_box)

            time_box = QComboBox()
            time_box.addItems([
                "7:00am - 8:00am", "8:00am - 9:00am", "9:00am - 10:00am",
                "10:00am - 11:00am", "11:00am - 12:00pm", "1:00pm - 2:00pm",
                "2:00pm - 3:00pm", "3:00pm - 4:00pm"
            ])
            if s.get("time_slot"):
                time_box.setCurrentText(s["time_slot"])
            self.table.setCellWidget(row, 2, time_box)

            save_btn = QPushButton("Save")
            save_btn.setStyleSheet(BUTTON_STYLE)
            save_btn.setProperty("subject_id", s.get("subject_id"))
            save_btn.setProperty("day_box", day_box)
            save_btn.setProperty("time_box", time_box)
            self.table.setCellWidget(row, 3, save_btn)

            self._schedule_rows[row] = {
                "subject_id": s.get("subject_id"),
                "day_box": day_box,
                "time_box": time_box,
                "save_btn": save_btn
            }

    def get_schedule_data_for_subject(self, subject_id):
        """Get day and time for a specific subject"""
        for row, data in self._schedule_rows.items():
            if data["subject_id"] == subject_id:
                return {
                    "day": data["day_box"].currentText(),
                    "time": data["time_box"].currentText()
                }
        return None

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


class ReportsView(QWidget):
    def __init__(self):
        super().__init__()
        self.summary_layout = None
        self.table = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        title = create_title_label("Official Report")
        layout.addWidget(title)
        layout.addSpacing(15)

        # Summary box
        summary_box = QGroupBox()
        self.summary_layout = QVBoxLayout(summary_box)

        summary_title = QLabel("Enrollment Summary")
        summary_title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            padding: 8px;
        """)
        self.summary_layout.addWidget(summary_title, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.summary_row = QHBoxLayout()
        self.summary_layout.addLayout(self.summary_row)

        layout.addWidget(summary_box)
        layout.addSpacing(25)

        # Master list table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Student ID", "Name", "Grade", "Strand", "Section", "Status"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.style_table(self.table)

        box = QGroupBox()
        box_layout = QVBoxLayout(box)

        master_title = QLabel("Master List of Enrolled Students")
        master_title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            padding: 8px;
        """)

        box_layout.addWidget(master_title)
        box_layout.addWidget(self.table)
        layout.addWidget(box)
        layout.addStretch()

    def set_summary(self, summary):
        """Populate summary statistics"""
        # Clear previous summary
        while self.summary_row.count():
            item = self.summary_row.takeAt(0)
            if item is not None:  # ✅ Check if item exists
                widget = item.widget()
                if widget is not None:  # ✅ Check if widget exists
                    widget.deleteLater()

        def summary_label(text):
            lbl = QLabel(text)
            lbl.setStyleSheet("font-size: 16px; font-weight: bold;")
            return lbl

        self.summary_row.addStretch()
        self.summary_row.addWidget(summary_label(f"Total: {summary.get('total', 0) or 0}"))
        self.summary_row.addSpacing(30)
        self.summary_row.addWidget(summary_label(f"Approved: {summary.get('approved', 0) or 0}"))
        self.summary_row.addSpacing(30)
        self.summary_row.addWidget(summary_label(f"Pending: {summary.get('pending', 0) or 0}"))
        self.summary_row.addSpacing(30)
        self.summary_row.addWidget(summary_label(f"Rejected: {summary.get('rejected', 0) or 0}"))
        self.summary_row.addStretch()

    def set_student_data(self, students):
        """Populate master list table"""
        if not students:
            self.table.setRowCount(0)
            return

        self.table.setRowCount(len(students))
        for row, s in enumerate(students):
            self.table.setItem(row, 0, QTableWidgetItem(str(s.get("student_id", ""))))
            self.table.setItem(row, 1, QTableWidgetItem(s.get("name", "")))
            self.table.setItem(row, 2, QTableWidgetItem(s.get("grade_level", "")))
            self.table.setItem(row, 3, QTableWidgetItem(s.get("strand", "")))
            self.table.setItem(row, 4, QTableWidgetItem(s.get("section", "Not Assigned")))
            self.table.setItem(row, 5, QTableWidgetItem(s.get("enrollment_status", "")))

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


class AdminDashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self.sidebar_layout = None
        self.content_layout = None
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

        self.name_label = QLabel("Admin Name")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 16px;")

        self.sidebar_layout.addWidget(profile_icon)
        self.sidebar_layout.addWidget(self.name_label)
        self.sidebar_layout.addSpacing(20)

        # Sidebar buttons
        self.btn_history = QPushButton("📜 Login History")
        self.btn_requests = QPushButton("📄 Enrollment Requests")
        self.btn_records = QPushButton("📁 Student Records")
        self.btn_schedule = QPushButton("📅 Manage Class Schedule")
        self.btn_reports = QPushButton("📊 Report")
        self.btn_logout = QPushButton("🚪 Logout")

        for btn in (self.btn_history, self.btn_requests, self.btn_records,
                    self.btn_schedule, self.btn_reports, self.btn_logout):
            btn.setFixedHeight(40)
            btn.setStyleSheet(BUTTON_STYLE)
            self.sidebar_layout.addWidget(btn)

        self.sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)

        # RIGHT CONTENT AREA
        from PyQt6.QtWidgets import QStackedWidget
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack)