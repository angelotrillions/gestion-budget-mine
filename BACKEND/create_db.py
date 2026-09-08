import mariadb

try:
    conn = mariadb.connect(
        host='127.0.0.1', 
        user='root', 
        password='root',
        port=3306
    )
    cursor = conn.cursor()
    cursor.execute('SHOW DATABASES;')
    print([db[0] for db in cursor.fetchall()])
    cursor.close()
    conn.close()
    print("✅ Success with password 'root'")
except Exception as e:
    print(f"Error: {e}")
