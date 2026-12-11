from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/', methods=['GET', 'POST'])
def index():
    conn = get_db_connection()

    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip()

        if name and email:
            conn.execute(
                'INSERT INTO users (name, email) VALUES (?, ?)',
                (name, email)
            )
            conn.commit()

        conn.close()
        return redirect('/')

    search = request.args.get('search', '').strip()

    if search:
        users = conn.execute(
            'SELECT * FROM users WHERE name LIKE ? OR email LIKE ?',
            (f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        users = conn.execute(
            'SELECT * FROM users ORDER BY id DESC'
        ).fetchall()

    conn.close()

    return render_template(
        'index.html',
        users=users,
        search=search
    )


@app.route('/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    conn = get_db_connection()

    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip()

        if name and email:
            conn.execute(
                'UPDATE users SET name=?, email=? WHERE id=?',
                (name, email, user_id)
            )
            conn.commit()

        conn.close()
        return redirect('/')

    user = conn.execute(
        'SELECT * FROM users WHERE id=?',
        (user_id,)
    ).fetchone()

    conn.close()

    if user is None:
        return 'User not found', 404

    return render_template('edit.html', user=user)


@app.route('/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    conn = get_db_connection()

    conn.execute(
        'DELETE FROM users WHERE id=?',
        (user_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)