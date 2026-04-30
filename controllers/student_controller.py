from PyQt6.QtCore import pyqtSignal, QObject
from models.user_model import UserModel
from models.enrollment_model import EnrollmentModel
from models.schedule_model import ScheduleModel
from views.student_views import (
    StudentDashboardView, ProfileWidget, EnrollmentFormView,
    EnrollmentStatusView, ClassScheduleView
)

class StudentController(QObject):
    def __init__(self, main_window, user):
        super().__init__()
        self.main_window = main_window
        self.current_user = user
        self.dashboard = None
        self.profile_widget = None
        self.enroll_form = None
        self.enroll_status = None
        self.schedule_view = None

    def show_dashboard(self):
        """Display student dashboard"""
        try:
            self.dashboard = StudentDashboardView()
            self.dashboard.name_label.setText(self.current_user["name"])

            # Create content pages
            self.profile_widget = ProfileWidget(self.current_user)
            self.enroll_status = EnrollmentStatusView(self.current_user)
            self.schedule_view = ClassScheduleView(self.current_user)

            # Add pages to dashboard
            self.dashboard.content_stack.addWidget(self.profile_widget)
            self.dashboard.content_stack.addWidget(self.enroll_status)
            self.dashboard.content_stack.addWidget(self.schedule_view)

            # Connect buttons
            self.dashboard.btn_profile.clicked.connect(
                lambda: self.dashboard.content_stack.setCurrentIndex(0)
            )
            self.dashboard.btn_enroll.clicked.connect(self._show_enrollment_page)
            self.dashboard.btn_schedule.clicked.connect(self._load_schedule)
            self.dashboard.btn_logout.clicked.connect(self.logout)

            # Connect profile save
            self.profile_widget.save_btn.clicked.connect(self.handle_profile_save)

            # Connect enrollment button if user is not enrolled
            if self.enroll_status.enroll_btn:
                self.enroll_status.enroll_btn.clicked.connect(self.handle_enrollment_submit)

            self.main_window.add_dashboard(self.dashboard)

        except Exception as e:
            self.main_window.show_error("Student Dashboard Error", str(e))

    def _show_enrollment_page(self):
        """Show enrollment status page"""
        try:
            # Always show enrollment status view (index 1)
            # It will display:
            # - "Start Enrollment" button if not enrolled
            # - Status info if already enrolled
            self.dashboard.content_stack.setCurrentIndex(1)
        except Exception as e:
            self.main_window.show_error("Enrollment Error", str(e))

    def _load_schedule(self):
        """Load and display schedule"""
        try:
            if self.current_user.get("enrollment_status") != "Approved":
                self.dashboard.content_stack.setCurrentIndex(2)
                return

            schedules = ScheduleModel.get_student_schedule(self.current_user["users_id"])
            self.schedule_view.set_schedule_data(schedules)
            self.dashboard.content_stack.setCurrentIndex(2)
        except Exception as e:
            self.main_window.show_error("Schedule Error", str(e))

    def handle_profile_save(self):
        """Handle profile save"""
        try:
            data = self.profile_widget.get_data()

            # Validate contact
            if data["contact_number"]:
                if not (data["contact_number"].isdigit() and
                        len(data["contact_number"]) == 11 and
                        data["contact_number"].startswith("09")):
                    self.main_window.show_warning(
                        "Invalid Contact Number",
                        "Contact number must start with 09 and be exactly 11 digits."
                    )
                    return

            UserModel.update_user_profile(data)
            self.current_user.update(data)
            self.profile_widget.refresh(self.current_user)

            self.main_window.show_info("Profile Updated", "Your Profile has been successfully updated.")

        except Exception as e:
            self.main_window.show_error("Update Error", str(e))

    def handle_enrollment_submit(self):
        try:
            if self.enroll_form:
                self.dashboard.content_stack.setCurrentWidget(self.enroll_form)
                return

            student_id = EnrollmentModel.generate_student_id()
            self.enroll_form = EnrollmentFormView(self.current_user, student_id)

            self.dashboard.content_stack.addWidget(self.enroll_form)

            self.enroll_form.submit_btn.clicked.connect(
                lambda: self._process_enrollment(self.enroll_form)
            )
            self.enroll_form.back_btn.clicked.connect(
                lambda: self._close_enrollment(self.enroll_form)
            )

            self.dashboard.content_stack.setCurrentWidget(self.enroll_form)

        except Exception as e:
            self.main_window.show_error("Enrollment Error", str(e))

    def _process_enrollment(self, enroll_form):
        """Process enrollment submission"""
        try:
            errors = enroll_form.get_validation_errors()
            if errors:
                enroll_form.set_error("\n".join(errors))
                return

            data = enroll_form.get_data()

            EnrollmentModel.complete_enrollment(
                self.current_user,
                data["student_id"],
                data["grade"],
                data["strand"],
                data["gender"],
                data["previous_school"],
                data["contact"],
                data["guardian_name"],
                data["guardian_contact"]
            )

            # Update current user
            self.current_user = UserModel.get_user_by_email(self.current_user["email"])

            self.main_window.show_info(
                "Enrollment Submitted",
                "Your enrollment has been submitted successfully."
            )

            self._close_enrollment(enroll_form)
            self.refresh_dashboard()

        except Exception as e:
            self.main_window.show_error("Submission Error", str(e))

    def _close_enrollment(self, enroll_form):
        """Close enrollment form"""
        self.dashboard.content_stack.removeWidget(enroll_form)
        self.enroll_form = None
        self.dashboard.content_stack.setCurrentIndex(1)

    def refresh_dashboard(self):
        """Refresh dashboard displays"""
        self.dashboard.name_label.setText(self.current_user["name"])
        self.profile_widget.refresh(self.current_user)
        self.enroll_status.refresh(self.current_user)
        self.schedule_view.refresh(self.current_user)

        try:
            self.enroll_status.enroll_btn.clicked.disconnect()
        except Exception:
            pass

        if self.enroll_status.enroll_btn:
            self.enroll_status.enroll_btn.clicked.connect(self.handle_enrollment_submit)

        self.schedule_view.refresh(self.current_user)

    def logout(self):
        """Logout user"""
        self.main_window.cleanup_dashboards()
        self.main_window.switch_to_login()