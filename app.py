import pymysql
pymysql.install_as_MySQLdb()
from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import os
import config

app = Flask(__name__)
app.secret_key = 'secret123'

# MySQL config
app.config['MYSQL_HOST'] = config.MYSQL_HOST
app.config['MYSQL_USER'] = config.MYSQL_USER
app.config['MYSQL_PASSWORD'] = config.MYSQL_PASSWORD
app.config['MYSQL_DB'] = config.MYSQL_DB
app.config['MYSQL_CHARSET'] = 'utf8'

mysql = MySQL(app)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# ================= ROUTES =================

@app.route('/')
def home():
    return render_template('login.html')


# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,%s)",
                    (name, email, password, role))
        mysql.connection.commit()

        return redirect('/')

    return render_template('register.html')


# LOGIN
@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s AND password=%s",
                (email, password))
    user = cur.fetchone()

    if user:
        session['user_id'] = user[0]
        session['role'] = user[4]

        return redirect('/dashboard')
    else:
        return "Invalid login"


# DASHBOARD
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', role=session['role'])


# JOB POST (ADMIN ONLY)
@app.route('/job_post', methods=['GET', 'POST'])
def job_post():
    if session['role'] != 'admin':
        return "Access Denied"

    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['description']
        company = request.form['company']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO jobs(title,description,company) VALUES(%s,%s,%s)",
                    (title, desc, company))
        mysql.connection.commit()

        return redirect('/dashboard')

    return render_template('job_post.html')

# To See Jobs
@app.route('/jobs')
def view_jobs():
    cur=mysql.connection.cursor()
    cur.execute("select * from jobs")
    jobs=cur.fetchall()
    return render_template('jobs.html',jobs=jobs)
   
# Apply Button

@app.route('/apply/<int:job_id>')
def apply(job_id):
    user_id = session['user_id']
    cur=mysql.connection.cursor()
    cur.execute("Insert into applications(user_id, job_id)values(%s,%s)",
                (user_id,job_id))
    mysql.connection.commit()
    cur.close()
    return "Applied Successfully"


# RESUME UPLOAD
@app.route('/upload_resume', methods=['GET', 'POST'])
def upload_resume():
    if request.method == 'POST':
        file = request.files['resume']
        filename = file.filename

        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO resumes(user_id, filename) VALUES(%s,%s)",
                    (session['user_id'], filename))
        mysql.connection.commit()

        return "Uploaded Successfully"

    return render_template('resume_upload.html')


# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)
