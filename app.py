# app.py - servidor do sistema financeiro

# Importa o Flask (framework web)
from flask import Flask, render_template, request, redirect, url_for
import sqlite3  # banco de dados
from datetime import date  # para pegar a data de hoje

app = Flask(__name__)

# BANCO DE DADOS


def conectar():
    """Abre a conexão com o banco SQLite"""
    conn = sqlite3.connect('banco.db')
    conn.row_factory = sqlite3.Row  # retorna como dicionário
    return conn

def criar_tabela():
    """Cria a tabela se ainda não existir"""
    conn = conectar()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS transacoes (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            nome      TEXT    NOT NULL,
            valor     REAL    NOT NULL,
            tipo      TEXT    NOT NULL,
            categoria TEXT    NOT NULL,
            data      TEXT    NOT NULL
        )
    ''')
    conn.commit()
    conn.close()



# Página inicial
@app.route('/')
def index():
    conn = conectar()

    # Busca todas as transações do banco
    transacoes = conn.execute(
        'SELECT * FROM transacoes ORDER BY id DESC'
    ).fetchall()

    # Calcula receitas, despesas e saldo
    receitas  = sum(t['valor'] for t in transacoes if t['tipo'] == 'receita')
    despesas  = sum(t['valor'] for t in transacoes if t['tipo'] == 'despesa')
    saldo     = receitas - despesas

    conn.close()

    return render_template(
        'index.html',
        transacoes=transacoes,
        receitas=receitas,
        despesas=despesas,
        saldo=saldo
    )

# Adicionar transação
@app.route('/adicionar', methods=['GET', 'POST'])
def adicionar():
    if request.method == 'POST':
        nome      = request.form['nome']
        valor     = float(request.form['valor'])
        tipo      = request.form['tipo']
        categoria = request.form['categoria']
        data      = date.today().strftime('%d/%m/%Y')

        conn = conectar()
        conn.execute(
            'INSERT INTO transacoes (nome, valor, tipo, categoria, data) VALUES (?, ?, ?, ?, ?)',
            (nome, valor, tipo, categoria, data)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    return render_template('adicionar.html')

# Editar transação
@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    conn = conectar()

    if request.method == 'POST':
        nome      = request.form['nome']
        valor     = float(request.form['valor'])
        tipo      = request.form['tipo']
        categoria = request.form['categoria']

        conn.execute(
            'UPDATE transacoes SET nome=?, valor=?, tipo=?, categoria=? WHERE id=?',
            (nome, valor, tipo, categoria, id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    transacao = conn.execute(
        'SELECT * FROM transacoes WHERE id=?', (id,)
    ).fetchone()
    conn.close()

    return render_template('editar.html', transacao=transacao)

# Deletar transação
@app.route('/deletar/<int:id>')
def deletar(id):
    conn = conectar()
    conn.execute('DELETE FROM transacoes WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))


# Iniciar servidor

if __name__ == '__main__':
    criar_tabela()
    app.run(debug=True, host='0.0.0.0')