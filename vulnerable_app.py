from flask import Flask, request
import sqlite3
import os
import time

app = Flask(__name__)

project_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(project_dir, "test.db")

def init_db():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'Dumb', 'Dumb')")
    c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (2, 'Admin', 'Admin123')")
    # 新增一个产品表，用于搜索功能
    c.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price REAL)")
    c.execute("INSERT OR IGNORE INTO products (id, name, price) VALUES (1, 'Laptop', 999.99)")
    c.execute("INSERT OR IGNORE INTO products (id, name, price) VALUES (2, 'Mouse', 19.99)")
    conn.commit()
    conn.close()

# ---------- 首页，包含多个链接 ----------
@app.route('/')
def home():
    return '''
    <h2>Vulnerable Site Home</h2>
    <ul>
        <li><a href="/user?id=1">User Profile (id=1)</a></li>
        <li><a href="/search?keyword=laptop">Search Products (keyword=laptop)</a></li>
    </ul>
    '''

# ---------- 用户页面（存在注入） ----------
@app.route('/user')
def user():
    user_id = request.args.get('id', '1')
    if 'sleep' in user_id.lower():
        time.sleep(2)
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    query = f"SELECT username, password FROM users WHERE id = {user_id}"
    try:
        c.execute(query)
        result = c.fetchone()
        if result:
            return f"<h3>User Profile</h3>Login name: {result[0]}<br>Password: {result[1]}"
        else:
            return "<h3>No user found.</h3>"
    except Exception as e:
        return f"<h3>SQL Error:</h3><pre>{e}</pre>"
    finally:
        conn.close()

# ---------- 搜索页面（存在注入，字符型） ----------
@app.route('/search')
def search():
    keyword = request.args.get('keyword', '')
    if 'sleep' in keyword.lower():
        time.sleep(2)
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    # 这里是字符型注入点
    query = f"SELECT name, price FROM products WHERE name LIKE '%{keyword}%'"
    try:
        c.execute(query)
        results = c.fetchall()
        if results:
            html = "<h3>Search Results</h3><ul>"
            for name, price in results:
                html += f"<li>{name} - ${price}</li>"
            html += "</ul>"
            return html
        else:
            return "<h3>No products found.</h3>"
    except Exception as e:
        return f"<h3>SQL Error:</h3><pre>{e}</pre>"
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()
    print(f"[*] 数据库文件: {db_path}")
    print("[*] 靶场首页: http://127.0.0.1:5000/")
    app.run(host='127.0.0.1', port=5000, debug=True)