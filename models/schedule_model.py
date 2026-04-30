from models.database import DatabaseConnection

class ScheduleModel:

    @staticmethod
    def get_student_schedule(user_id):
        """Get class schedule for a student"""
        query = """
            SELECT DISTINCT
                s.subject_name,
                cs.day,
                cs.time_slot
            FROM enrollment_subjects es
            JOIN users u
                ON es.users_id = u.users_id
            JOIN class_schedule cs
                ON cs.subject_id = es.subject_id
               AND cs.grade_level = u.grade_level
               AND cs.strand = u.strand
               AND cs.section = u.section
            JOIN subjects s
                ON s.subject_id = es.subject_id
            WHERE es.users_id = %s
            ORDER BY cs.day, cs.time_slot
        """
        return DatabaseConnection.execute_query(query, (user_id,), fetch_all=True)

    @staticmethod
    def get_schedule_by_filter(grade, strand, section):
        """Get schedule subjects for a specific grade, strand, and section"""
        query = """
            SELECT s.subject_id, s.subject_name, cs.day, cs.time_slot
            FROM subjects s
            LEFT JOIN class_schedule cs
                ON cs.subject_id = s.subject_id
                AND cs.grade_level=%s
                AND cs.strand=%s
                AND cs.section=%s
            WHERE s.grade_level=%s
              AND s.strand=%s
        """
        return DatabaseConnection.execute_query(
            query,
            (grade, strand, section, grade, strand),
            fetch_all=True
        )

    @staticmethod
    def check_schedule_exists(grade, strand, section, subject_id):
        """Check if schedule already exists"""
        query = """
            SELECT 1
            FROM class_schedule
            WHERE grade_level=%s
              AND strand=%s
              AND section=%s
              AND subject_id=%s
        """
        return DatabaseConnection.execute_query(
            query,
            (grade, strand, section, subject_id),
            fetch_one=True
        ) is not None

    @staticmethod
    def check_time_conflict(grade, strand, section, day, time, subject_id):
        """Check if time slot is already assigned"""
        query = """
            SELECT 1
            FROM class_schedule
            WHERE grade_level=%s
              AND strand=%s
              AND section=%s
              AND day=%s
              AND time_slot=%s
              AND subject_id != %s
        """
        return DatabaseConnection.execute_query(
            query,
            (grade, strand, section, day, time, subject_id),
            fetch_one=True
        ) is not None

    @staticmethod
    def save_schedule(grade, strand, section, subject_id, day, time):
        """Save or update class schedule"""
        query = """
            INSERT INTO class_schedule
            (grade_level, strand, section, subject_id, day, time_slot)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            day=%s, time_slot=%s
        """
        DatabaseConnection.execute_query(
            query,
            (grade, strand, section, subject_id, day, time, day, time)
        )