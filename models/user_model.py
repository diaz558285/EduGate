from models.database import DatabaseConnection

class UserModel:
    @staticmethod
    def register_user(name, email, password):
        """Register a new student user"""
        query = """
            INSERT INTO users (name, email, password, role, is_enrolled)
            VALUES (%s, %s, %s, 'Student', 0)
        """
        DatabaseConnection.execute_query(query, (name, email, password))

    @staticmethod
    def authenticate_user(email, password):
        """Authenticate user by email and password"""
        query = "SELECT * FROM users WHERE email=%s AND password=%s"
        return DatabaseConnection.execute_query(query, (email, password), fetch_one=True)

    @staticmethod
    def email_exists(email):
        """Check if email is already registered"""
        query = "SELECT 1 FROM users WHERE email=%s"
        return DatabaseConnection.execute_query(query, (email,), fetch_one=True) is not None

    @staticmethod
    def get_user_by_email(email):
        """Retrieve user data by email"""
        query = "SELECT * FROM users WHERE email=%s"
        return DatabaseConnection.execute_query(query, (email,), fetch_one=True)

    @staticmethod
    def update_user_profile(user_data):
        """Update user name and contact number"""
        query = """
            UPDATE users
            SET name=%s, contact_number=%s
            WHERE email=%s
        """
        DatabaseConnection.execute_query(
            query,
            (user_data["name"], user_data.get("contact_number", ""), user_data["email"])
        )

    @staticmethod
    def save_login_history(email, role):
        """Save login history"""
        query = "INSERT INTO login_history (email, role) VALUES (%s, %s)"
        DatabaseConnection.execute_query(query, (email, role))

    @staticmethod
    def get_login_history():
        """Retrieve all login history"""
        query = "SELECT email, role, login_time FROM login_history ORDER BY login_time DESC"
        return DatabaseConnection.execute_query(query, fetch_all=True)