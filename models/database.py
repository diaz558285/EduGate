from db import get_connection

class DatabaseConnection:
    @staticmethod
    def get_connection():
        return get_connection()

    @staticmethod
    def execute_query(query, params=None, fetch_one=False, fetch_all=False):
        """Helper method to execute queries safely"""
        try:
            conn = DatabaseConnection.get_connection()
            cursor = conn.cursor(dictionary=True)

            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            if fetch_one:
                result = cursor.fetchone()
            elif fetch_all:
                result = cursor.fetchall()
            else:
                result = None

            conn.commit()
            conn.close()
            return result
        except Exception as e:
            raise e