from models.database import DatabaseConnection

class EnrollmentModel:

    @staticmethod
    def generate_student_id():
        """Generate next student ID"""
        query = "SELECT MAX(student_id) FROM users"
        result = DatabaseConnection.execute_query(query, fetch_one=True)
        last_id = result[list(result.keys())[0]] if result else None
        return (last_id or 1000) + 1

    @staticmethod
    def complete_enrollment(user, student_id, grade, strand, gender,
                            previous_school, contact, guardian_name, guardian_contact):
        """Complete student enrollment"""
        query = """
            UPDATE users SET
                is_enrolled=1,
                enrollment_status='Pending',
                student_id=%s,
                grade_level=%s,
                strand=%s,
                gender=%s,
                previous_school=%s,
                contact_number=%s,
                guardian_name=%s,
                guardian_contact=%s
            WHERE email=%s
        """
        DatabaseConnection.execute_query(
            query,
            (student_id, grade, strand, gender, previous_school, contact,
             guardian_name, guardian_contact, user["email"])
        )

    @staticmethod
    def get_pending_enrollments():
        """Get all pending enrollment requests"""
        query = """
            SELECT student_id, name, email, grade_level, strand
            FROM users
            WHERE role = 'Student'
            AND enrollment_status='Pending'
        """
        return DatabaseConnection.execute_query(query, fetch_all=True)

    @staticmethod
    def get_enrollments_by_status(status):
        """Get enrollments by status"""
        query = """
            SELECT student_id, name, email, grade_level, strand
            FROM users
            WHERE role='Student'
            AND enrollment_status=%s
        """
        return DatabaseConnection.execute_query(query, (status,), fetch_all=True)

    @staticmethod
    def update_enrollment_status(email, status):
        """Update enrollment status"""
        query = """
            UPDATE users
            SET enrollment_status=%s
            WHERE email=%s
        """
        DatabaseConnection.execute_query(query, (status, email))

    @staticmethod
    def approve_with_section(email, section):
        """Approve enrollment and assign section and subjects"""
        conn = DatabaseConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute("""
                UPDATE users
                SET enrollment_status='Approved', section=%s
                WHERE email=%s
            """, (section, email))

            cursor.execute("""
                SELECT users_id, grade_level, strand
                FROM users
                WHERE email=%s
            """, (email,))
            student = cursor.fetchone()

            cursor.execute("""
                DELETE FROM enrollment_subjects
                WHERE users_id = %s
            """, (student["users_id"],))

            cursor.execute("""
                SELECT subject_id
                FROM subjects
                WHERE grade_level=%s AND strand=%s
                ORDER BY subject_id
                LIMIT 8
            """, (student["grade_level"], student["strand"]))
            subjects = cursor.fetchall()

            for subj in subjects:
                cursor.execute("""
                    INSERT IGNORE INTO enrollment_subjects (users_id, subject_id)
                    VALUES (%s, %s)
                """, (student["users_id"], subj["subject_id"]))

            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_enrolled_students():
        """Get all enrolled students"""
        query = """
            SELECT student_id, name, email, grade_level, strand, enrollment_status, section
            FROM users
            WHERE role='Student'
            AND enrollment_status IS NOT NULL
        """
        return DatabaseConnection.execute_query(query, fetch_all=True)

    @staticmethod
    def get_not_enrolled_students():
        """Get students not yet enrolled"""
        query = """
            SELECT student_id, name, email
            FROM users
            WHERE role='Student'
            AND enrollment_status IS NULL
        """
        return DatabaseConnection.execute_query(query, fetch_all=True)

    @staticmethod
    def update_student_section(email, section):
        """Update student section"""
        query = """
            UPDATE users
            SET section=%s
            WHERE email=%s
        """
        DatabaseConnection.execute_query(query, (section, email))

    @staticmethod
    def get_enrollment_summary():
        """Get enrollment statistics"""
        query = """
            SELECT
                COUNT(*) AS total,
                SUM(enrollment_status='Approved') AS approved,
                SUM(enrollment_status='Pending') AS pending,
                SUM(enrollment_status='Rejected') AS rejected
            FROM users
            WHERE role='Student'
        """
        return DatabaseConnection.execute_query(query, fetch_one=True)

    @staticmethod
    def get_approved_students():
        """Get all approved students"""
        query = """
            SELECT student_id, name, grade_level, strand, section, enrollment_status
            FROM users
            WHERE role='Student'
            AND enrollment_status='Approved'
            ORDER BY grade_level, strand, section, name
        """
        return DatabaseConnection.execute_query(query, fetch_all=True)