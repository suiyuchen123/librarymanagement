from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "bookmanage123456"

# 初始化数据库
def init_db():
    conn = sqlite3.connect("book.db")
    c = conn.cursor()
    # 管理员表
    c.execute('CREATE TABLE IF NOT EXISTS admin(id INTEGER PRIMARY KEY,username TEXT,pwd TEXT)')
    # 图书表
    c.execute('CREATE TABLE IF NOT EXISTS book(id INTEGER PRIMARY KEY,title TEXT,author TEXT,stock INTEGER)')
    # 读者表
    c.execute('CREATE TABLE IF NOT EXISTS reader(id INTEGER PRIMARY KEY,name TEXT,phone TEXT)')
    # 借阅表
    c.execute('CREATE TABLE IF NOT EXISTS borrow(id INTEGER PRIMARY KEY,book_id INTEGER,reader_id INTEGER,borrow_time TEXT,back_time TEXT)')
    # 默认管理员账号 admin / 123456
    c.execute("SELECT * FROM admin WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO admin(username,pwd) VALUES ('admin','123456')")
    conn.commit()
    conn.close()

init_db()

# 数据库工具函数
def get_conn():
    return sqlite3.connect("book.db")

# 登录页面
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        uname = request.form["username"]
        pwd = request.form["pwd"]
        conn = get_conn()
        res = conn.execute("SELECT * FROM admin WHERE username=? AND pwd=?",(uname,pwd)).fetchone()
        conn.close()
        if res:
            return redirect(url_for("index"))
        else:
            flash("账号或密码错误")
    return render_template("login.html")

# 首页仪表盘
@app.route("/index")
def index():
    conn = get_conn()
    book_count = conn.execute("SELECT COUNT(*) FROM book").fetchone()[0]
    reader_count = conn.execute("SELECT COUNT(*) FROM reader").fetchone()[0]
    borrow_count = conn.execute("SELECT COUNT(*) FROM borrow WHERE back_time IS NULL").fetchone()[0]
    conn.close()
    return render_template("index.html",book=book_count,reader=reader_count,borrow=borrow_count)

# 图书管理
@app.route("/book",methods=["GET","POST"])
def book():
    conn = get_conn()
    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        stock = int(request.form["stock"])
        conn.execute("INSERT INTO book(title,author,stock) VALUES (?,?,?)",(title,author,stock))
        conn.commit()
    books = conn.execute("SELECT * FROM book").fetchall()
    conn.close()
    return render_template("book.html",books=books)

# 删除图书
@app.route("/del_book/<int:bid>")
def del_book(bid):
    conn = get_conn()
    conn.execute("DELETE FROM book WHERE id=?",(bid,))
    conn.commit()
    conn.close()
    return redirect(url_for("book"))

# 读者管理
@app.route("/reader",methods=["GET","POST"])
def reader():
    conn = get_conn()
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        conn.execute("INSERT INTO reader(name,phone) VALUES (?,?)",(name,phone))
        conn.commit()
    readers = conn.execute("SELECT * FROM reader").fetchall()
    conn.close()
    return render_template("reader.html",readers=readers)

# 删除读者
@app.route("/del_reader/<int:rid>")
def del_reader(rid):
    conn = get_conn()
    conn.execute("DELETE FROM reader WHERE id=?",(rid,))
    conn.commit()
    conn.close()
    return redirect(url_for("reader"))

# 借阅页面
@app.route("/borrow",methods=["GET","POST"])
def borrow():
    conn = get_conn()
    books = conn.execute("SELECT * FROM book WHERE stock>0").fetchall()
    readers = conn.execute("SELECT * FROM reader").fetchall()
    records = conn.execute('''
        SELECT br.id,b.title,r.name,br.borrow_time,br.back_time
        FROM borrow br
        JOIN book b ON br.book_id=b.id
        JOIN reader r ON br.reader_id=r.id
    ''').fetchall()
    if request.method == "POST":
        bid = int(request.form["book_id"])
        rid = int(request.form["reader_id"])
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.execute("INSERT INTO borrow(book_id,reader_id,borrow_time) VALUES (?,?,?)",(bid,rid,now))
        conn.execute("UPDATE book SET stock=stock-1 WHERE id=?",(bid,))
        conn.commit()
    conn.close()
    return render_template("borrow.html",books=books,readers=readers,records=records)

# 归还图书
@app.route("/back/<int:borrow_id>")
def back(borrow_id):
    conn = get_conn()
    bid = conn.execute("SELECT book_id FROM borrow WHERE id=?",(borrow_id,)).fetchone()[0]
    back_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn.execute("UPDATE borrow SET back_time=? WHERE id=?",(back_time,borrow_id))
    conn.execute("UPDATE book SET stock=stock+1 WHERE id=?",(bid,))
    conn.commit()
    conn.close()
    return redirect(url_for("borrow"))

# 底部兼容Python3.14，端口改为5001避免占用
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(line_buffering=True)
    app.run(host="127.0.0.1", port=5001, debug=False)