import os
import logging
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = 'clave_secreta_super_segura'

# Redirige el log al directorio del usuario en Windows para evitar PermissionError
log_dir = os.path.expanduser("~")
log_file_path = os.path.join(log_dir, "app.log")

logging.basicConfig(
    filename=log_file_path,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    conn.close()
    return render_template('index.html', products=products, user=session['user'])

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Simulación de control de acceso y registro de auditoría de seguridad
        if username == 'admin' and password == 'admin123':
            session['user'] = username
            logging.info(f"Inicio de sesión exitoso para el usuario: {username} desde IP: {request.remote_addr}")
            return redirect(url_for('index'))
        else:
            # ¡CLAVE PARA LA ACTIVIDAD! Registramos el intento fallido (Fuerza bruta / Intrusión)
            logging.warning(f"FALLO DE AUTENTICACIÓN - Usuario incorrecto: {username} desde IP: {request.remote_addr}")
            flash('Credenciales incorrectas', 'danger')
    return render_template('login.html')

@app.route('/add', methods=['POST'])
def add_product():
    if 'user' not in session:
        return redirect(url_for('login'))
    name = request.form['name']
    price = request.form['price']
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (name, price) VALUES (?, ?)", (name, price))
    conn.commit()
    conn.close()
    logging.info(f"Producto añadido: {name} por un precio de {price}€ por el usuario {session['user']}")
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete_product(id):
    if 'user' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    logging.warning(f"PRODUCTO ELIMINADO - ID: {id} eliminado por el usuario {session['user']}")
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    logging.info(f"Cierre de sesión para el usuario: {session.get('user', 'desconocido')}")
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
