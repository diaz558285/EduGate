from PyQt6.QtCore import pyqtSignal, QObject
from PyQt6.QtWidgets import QPushButton
from models.enrollment_model import EnrollmentModel
from models.schedule_model import ScheduleModel
from models.user_model import UserModel
from views.admin_views import (
    AdminDashboardView, LoginHistoryView, EnrollmentRequestsView,
    StudentRecordsView, ManageScheduleView, ReportsView
)


class AdminController(QObject):
    def __init__(self, main_window, user):
        super().__init__()
        self.main_window = main_window
        self.current_user = user
        self.dashboard = None
        self.login_history_view = None
        self.enrollment_requests_view = None
        self.student_records_view = None
        self.manage_schedule_view = None
        self.reports_view = None

    def show_dashboard(self):
        """Display admin dashboard"""
        try:
            self.dashboard = AdminDashboardView()
            self.dashboard.name_label.setText(self.current_user["name"])

            # Create content pages
            self.login_history_view = LoginHistoryView()
            self.enrollment_requests_view = EnrollmentRequestsView()
            self.student_records_view = StudentRecordsView()
            self.manage_schedule_view = ManageScheduleView()
            self.reports_view = ReportsView()

            # Load data
            self._load_login_history()
            self._load_enrollment_requests()
            self._load_student_records()
            self._load_reports()

            # Add pages to dashboard
            self.dashboard.content_stack.addWidget(self.login_history_view)
            self.dashboard.content_stack.addWidget(self.enrollment_requests_view)
            self.dashboard.content_stack.addWidget(self.student_records_view)
            self.dashboard.content_stack.addWidget(self.manage_schedule_view)
            self.dashboard.content_stack.addWidget(self.reports_view)

            # Connect buttons
            self.dashboard.btn_history.clicked.connect(
                lambda: self.dashboard.content_stack.setCurrentIndex(0)
            )
            self.dashboard.btn_requests.clicked.connect(
                lambda: self._on_requests_tab()
            )
            self.dashboard.btn_records.clicked.connect(
                lambda: self.dashboard.content_stack.setCurrentIndex(2)
            )
            self.dashboard.btn_schedule.clicked.connect(
                lambda: self._on_schedule_tab()
            )
            self.dashboard.btn_reports.clicked.connect(
                lambda: self._on_reports_tab()
            )
            self.dashboard.btn_logout.clicked.connect(self.logout)

            # Setup enrollment request buttons
            self._setup_enrollment_request_buttons()

            # Setup student records
            self._setup_student_records()

            self.main_window.add_dashboard(self.dashboard)

        except Exception as e:
            self.main_window.show_error("Admin Dashboard Error", str(e))

    def _load_login_history(self):
        """Load login history"""
        try:
            records = UserModel.get_login_history()
            self.login_history_view.set_data(records or [])
        except Exception as e:
            self.main_window.show_error("Load Error", str(e))

    def _load_enrollment_requests(self):
        """Load pending enrollment requests"""
        try:
            requests = EnrollmentModel.get_pending_enrollments()
            self.enrollment_requests_view.set_data(requests or [])
        except Exception as e:
            self.main_window.show_error("Load Error", str(e))

    def _load_student_records(self):
        """Load student records"""
        try:
            enrolled = EnrollmentModel.get_enrolled_students()
            not_enrolled = EnrollmentModel.get_not_enrolled_students()
            self.student_records_view.set_enrolled_data(enrolled or [])
            self.student_records_view.set_not_enrolled_data(not_enrolled or [])
        except Exception as e:
            self.main_window.show_error("Load Error", str(e))

    def _load_reports(self):
        """Load reports data"""
        try:
            summary = EnrollmentModel.get_enrollment_summary()
            students = EnrollmentModel.get_approved_students()
            self.reports_view.set_summary(summary or {})
            self.reports_view.set_student_data(students or [])
        except Exception as e:
            self.main_window.show_error("Load Error", str(e))

    def _setup_enrollment_request_buttons(self):
        """Setup enrollment request action buttons"""
        if not hasattr(self.enrollment_requests_view, '_request_rows'):  # ✅ Add check
            return

        for row in range(self.enrollment_requests_view.table.rowCount()):
            if row not in self.enrollment_requests_view._request_rows:  # ✅ Check row exists
                continue

            btn_widget = self.enrollment_requests_view.table.cellWidget(row, 5)
            if btn_widget:
                buttons = btn_widget.findChildren(QPushButton)  # ✅ Find QPushButton specifically
                for btn in buttons:
                    if "Approve" in btn.text():
                        email = self.enrollment_requests_view._request_rows[row]["email"]
                        btn.clicked.connect(
                            lambda _, e=email: self._handle_approve(e)
                        )
                    elif "Reject" in btn.text():
                        email = self.enrollment_requests_view._request_rows[row]["email"]
                        btn.clicked.connect(
                            lambda _, e=email: self._handle_reject(e)
                        )

    def _on_requests_tab(self):
        """Load fresh enrollment requests when tab is clicked"""
        self._load_enrollment_requests()
        self._setup_enrollment_request_buttons()
        self.dashboard.content_stack.setCurrentIndex(1)

    def _handle_approve(self, email):
        """Handle approval"""
        try:
            section = self.enrollment_requests_view.get_section_for_email(email)
            if not section:
                self.main_window.show_warning("Error", "Please select a section")
                return

            EnrollmentModel.approve_with_section(email, section)
            self.main_window.show_info("Success", "Enrollment approved successfully")
            self._on_requests_tab()
            self._load_student_records()
            self._load_reports()

        except Exception as e:
            self.main_window.show_error("Approval Error", str(e))

    def _handle_reject(self, email):
        """Handle rejection"""
        try:
            EnrollmentModel.update_enrollment_status(email, "Rejected")

            self.main_window.show_info("Success", "Enrollment rejected")

            self._on_requests_tab()
            self._load_student_records()
            self._load_reports()

        except Exception as e:
            self.main_window.show_error("Rejection Error", str(e))

    def _setup_student_records(self):
        """Setup student records interactions"""
        self.student_records_view.enable_search_filter(None)

        # Setup section updates
        if not hasattr(self.student_records_view, '_enrolled_rows'):  # ✅ Add check
            return

        for row in range(self.student_records_view.enrolled_table.rowCount()):
            section_widget = self.student_records_view.enrolled_table.cellWidget(row, 6)
            if section_widget and row in self.student_records_view._enrolled_rows:  # ✅ Check row exists
                email = self.student_records_view._enrolled_rows[row]["email"]
                section_widget.activated.connect(
                    lambda idx=0, e=email, w=section_widget:
                    self._handle_section_update(e, w.currentText())
                )

    def _handle_section_update(self, email, section):
        """Handle section update"""
        try:
            EnrollmentModel.update_student_section(email, section)
            self.main_window.show_info("Success", f"Section set to {section}")
            self._load_student_records()
        except Exception as e:
            self.main_window.show_error("Update Error", str(e))

    def _on_schedule_tab(self):
        """Load schedule view when tab is clicked"""
        self._setup_schedule_view()
        self.dashboard.content_stack.setCurrentIndex(3)

    def _setup_schedule_view(self):
        """Setup manage schedule view"""
        try:
            self.manage_schedule_view.grade_box.currentTextChanged.disconnect()
            self.manage_schedule_view.strand_box.currentTextChanged.disconnect()
            self.manage_schedule_view.section_box.currentTextChanged.disconnect()
        except:
            pass

        self._reload_schedule()

        # Connect filter changes
        self.manage_schedule_view.grade_box.currentTextChanged.connect(
            self._reload_schedule
        )
        self.manage_schedule_view.strand_box.currentTextChanged.connect(
            self._reload_schedule
        )
        self.manage_schedule_view.section_box.currentTextChanged.connect(
            self._reload_schedule
        )

    def _reload_schedule(self):
        """Reload schedule based on filters"""
        try:
            filters = self.manage_schedule_view.get_filter_values()
            schedules = ScheduleModel.get_schedule_by_filter(
                filters["grade"], filters["strand"], filters["section"]
            )
            self.manage_schedule_view.set_schedule_data(schedules or [])
            self._setup_schedule_save_buttons()
        except Exception as e:
            self.main_window.show_error("Load Error", str(e))

    def _setup_schedule_save_buttons(self):
        """Setup save button handlers for schedule"""
        for row in range(self.manage_schedule_view.table.rowCount()):
            btn_widget = self.manage_schedule_view.table.cellWidget(row, 3)
            if btn_widget:
                try:
                    btn_widget.clicked.disconnect()
                except:
                    pass

                row_data = self.manage_schedule_view._schedule_rows.get(row)
                if row_data:
                    subject_id = row_data["subject_id"]
                    btn_widget.clicked.connect(
                        lambda _, sid=subject_id: self._save_schedule(sid)
                    )

    def _save_schedule(self, subject_id):
        """Save schedule"""
        try:
            filters = self.manage_schedule_view.get_filter_values()
            schedule_data = self.manage_schedule_view.get_schedule_data_for_subject(subject_id)

            if not schedule_data or not schedule_data["day"] or not schedule_data["time"]:
                self.main_window.show_warning("Error", "Please select day and time")
                return

            # Check conflict
            if ScheduleModel.check_time_conflict(
                    filters["grade"], filters["strand"], filters["section"],
                    schedule_data["day"], schedule_data["time"], subject_id
            ):
                self.main_window.show_warning(
                    "Conflict",
                    f"{schedule_data['day']} {schedule_data['time']} is already assigned"
                )
                return

            ScheduleModel.save_schedule(
                filters["grade"], filters["strand"], filters["section"],
                subject_id, schedule_data["day"], schedule_data["time"]
            )

            self.main_window.show_info("Success", "Schedule saved successfully")
            self._reload_schedule()

        except Exception as e:
            self.main_window.show_error("Save Error", str(e))

    def _on_reports_tab(self):
        """Load reports when tab is clicked"""
        self._load_reports()
        self.dashboard.content_stack.setCurrentIndex(4)

    def logout(self):
        """Logout user"""
        self.main_window.cleanup_dashboards()
        self.main_window.switch_to_login()