import mysql.connector
from mysql.connector import Error
from config import Config

class Database:
    @staticmethod
    def get_connection():
        try:
            connection = mysql.connector.connect(
                host=Config.MYSQL_HOST,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DATABASE
            )
            return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    @staticmethod
    def execute_query(query, params=None):
        connection = Database.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute(query, params or ())
                
                if query.strip().lower().startswith('select'):
                    result = cursor.fetchall()
                else:
                    connection.commit()
                    result = cursor.lastrowid
                
                cursor.close()
                return result
            except Error as e:
                print(f"Error executing query: {e}")
                connection.rollback()
                return None
            finally:
                connection.close()
        return None

    @staticmethod
    def execute_many(query, data):
        connection = Database.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.executemany(query, data)
                connection.commit()
                cursor.close()
                return True
            except Error as e:
                print(f"Error executing batch query: {e}")
                connection.rollback()
                return False
            finally:
                connection.close()
        return False