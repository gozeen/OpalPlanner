import sqlite3

class Database:
    def __init__(self, db_path='opal_director_1.db'):
        self.db_path = db_path
        
    def initialize(self):
        """Initialize database tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("""CREATE TABLE IF NOT EXISTS FILE_PATHS(
                OPENED text,
                SAVED text,
                PRODUCT_CODE text
            )""")
            conn.commit()
        except sqlite3.Error as error:
            print(f"Database error: {error}")
        finally:
            if conn:
                conn.close()
                
    def set_paths(self, global_data):
        """Save paths to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('DELETE FROM FILE_PATHS;')
            c.execute("""INSERT INTO FILE_PATHS (OPENED, SAVED, PRODUCT_CODE) 
                      VALUES (?, ?, ?)""", 
                      (global_data.file_path, global_data.save_loc, global_data.product_code))
            conn.commit()
        except sqlite3.Error as error:
            print(f"Database error: {error}")
        finally:
            if conn:
                conn.close()
                
    def get_paths(self, global_data):
        """Retrieve paths from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute("SELECT OPENED FROM FILE_PATHS")
            opened = c.fetchone()
            if opened:
                global_data.file_path = opened[0]
                
            c.execute("SELECT SAVED FROM FILE_PATHS")
            saved = c.fetchone()
            if saved:
                global_data.save_loc = saved[0]
                
            c.execute("SELECT PRODUCT_CODE FROM FILE_PATHS")
            pro_cod = c.fetchone()
            if pro_cod:
                global_data.product_code = pro_cod[0]
                
        except sqlite3.Error as error:
            print(f"Database error: {error}")
        finally:
            if conn:
                conn.close()