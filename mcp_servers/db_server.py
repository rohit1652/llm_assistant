import oracledb

class DBOperations:
    def __init__(self):
        user_id = "apps"
        user_password = "apps"
        dsn = "localhost:1521/xe" 
        self.conn = oracledb.connect(user=user_id, password=user_password, dsn=dsn)
        self.cursor = self.conn.cursor()
    
    def get_all_tables(self):
        self.cursor.execute("SELECT table_name FROM user_tables")
        return self.cursor.fetchall()
    
    def get_table_columns(self, table_name):
        self.cursor.execute(f"SELECT column_name FROM user_tab_columns WHERE table_name = '{table_name}'")
        return self.cursor.fetchall()
