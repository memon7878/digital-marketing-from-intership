from flask import Flask, render_template, request, redirect, jsonify
import sqlite3

app = Flask(__name__)

# Hardcoded admin credentials
credentials = {
    'superadmin': 'admin123'
}

# Initialize the SQLite database
def init_db():
    conn = sqlite3.connect('contacts.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Login and home route
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')

        # Admin login
        if username in credentials and credentials[username] == password and role == 'admin':
            return render_template('index.html')

        # User login from DB
        conn = sqlite3.connect('contacts.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ? AND password = ? AND role = ?', (username, password, role))
        user = cursor.fetchone()
        conn.close()

        if user:
            return render_template('index.html')
        else:
            return jsonify({"error": "Invalid username, password, or role"}), 401

    return render_template('login.html')

# Signup handler
@app.route('/signup', methods=['POST'])
def signup():
    username = request.form.get('new_username')
    password = request.form.get('new_password')
    role = request.form.get('new_role')

    conn = sqlite3.connect('contacts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', (username, password, role))
    conn.commit()
    conn.close()
    return redirect('/')

# Update username
@app.route('/update-username', methods=['POST'])
def update_username():
    old_username = request.form.get('old_username')
    new_username = request.form.get('new_username')

    conn = sqlite3.connect('contacts.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET username = ? WHERE username = ?', (new_username, old_username))
    conn.commit()
    conn.close()
    return f"Username updated from {old_username} to {new_username}"

# Dashboard page
@app.route('/index')
def index():
    return render_template('index.html')

# Contact form submission
@app.route('/submit', methods=['POST'])
def submit():
    name = request.form['name']
    email = request.form['email']
    message = request.form['message']

    conn = sqlite3.connect('contacts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO contacts (name, email, message) VALUES (?, ?, ?)', (name, email, message))
    conn.commit()
    conn.close()

    return redirect('/index')


@app.route('/subscribe', methods=['POST'])
def subscribe():
    whatsapp_number = '919978910787'
    message = "Hi, I am interested in subscribing to your services."
    encoded_message = message.replace(" ", "%20")
    return redirect(f"https://wa.me/{whatsapp_number}?text={encoded_message}")


# Run Flask app
if __name__ == '__main__':
    app.run(debug=True)
