from flask import Flask, render_template, request, redirect, session
import sqlite3
import hashlib

app = Flask(__name__)
app.secret_key = "MINHA_CHAVE_SECRETA"  # Necessário para usar sessão

# Função para criar tabela
def init_db():
    conn = sqlite3.connect("usuarios.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        senha TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()

init_db()

# Página de login
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = hashlib.sha256(request.form['senha'].encode()).hexdigest()
        conn = sqlite3.connect("usuarios.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE email=? AND senha=?", (email, senha))
        result = cursor.fetchone()
        conn.close()
        if result:
            session['usuario'] = email  # Salva o email na sessão
            return redirect('/dashboard')
        else:
            return "<h2>Email ou senha incorretos!</h2>"
    return render_template('login.html')

# Página de cadastro
@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        email = request.form['email']
        senha = hashlib.sha256(request.form['senha'].encode()).hexdigest()
        try:
            conn = sqlite3.connect("usuarios.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO usuarios (email, senha) VALUES (?, ?)", (email, senha))
            conn.commit()
            conn.close()
            return redirect('/')
        except sqlite3.IntegrityError:
            return "<h2>Erro: usuário já existe!</h2>"
    return render_template('cadastro.html')

# Dashboard / página de boas-vindas
@app.route('/dashboard')
def dashboard():
    if 'usuario' in session:
        email = session['usuario']
        return f"<h2>Bem-vindo, {email}!</h2><br><a href='/logout'>Sair</a>"
    else:
        return redirect('/')

# Logout
@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
