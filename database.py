import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "estudos_multiuser.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Tabela de usuários
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL
        )
    ''')
    
    # Tabela de sessões vinculada ao usuário
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            materia TEXT NOT NULL,
            conteudo TEXT,
            duracao_segundos INTEGER NOT NULL,
            data_estudo DATE NOT NULL,
            FOREIGN KEY (user_id) REFERENCES usuarios (id)
        )
    ''')
    
    # Tabela de agenda vinculada ao usuário
    c.execute('''
        CREATE TABLE IF NOT EXISTS agenda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            data_alvo DATE NOT NULL,
            materia TEXT,
            anotacao TEXT NOT NULL,
            concluido INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES usuarios (id)
        )
    ''')
    
    # Tabela de resumos vinculada ao usuário
    c.execute('''
        CREATE TABLE IF NOT EXISTS resumos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            materia TEXT NOT NULL,
            titulo TEXT NOT NULL,
            conteudo_anotacao TEXT NOT NULL,
            data_criacao DATE NOT NULL,
            FOREIGN KEY (user_id) REFERENCES usuarios (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

def cadastrar_usuario(username, senha):
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('INSERT INTO usuarios (username, senha_hash) VALUES (?, ?)', 
                  (username.strip(), hash_senha(senha)))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def autenticar_usuario(username, senha):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, senha_hash FROM usuarios WHERE username = ?', (username.strip(),))
    resultado = c.fetchone()
    conn.close()
    
    if resultado and resultado[1] == hash_senha(senha):
        return resultado[0] # Retorna o ID do usuário
    return None

def registrar_sessao(user_id, materia, conteudo, duracao_segundos, data_estudo=None):
    if data_estudo is None:
        data_estudo = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO sessoes (user_id, materia, conteudo, duracao_segundos, data_estudo)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, materia.strip(), conteudo.strip(), duracao_segundos, data_estudo))
    conn.commit()
    conn.close()

def obter_sessoes(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, materia, conteudo, duracao_segundos, data_estudo FROM sessoes WHERE user_id = ?', (user_id,))
    dados = c.fetchall()
    conn.close()
    return dados

def zerar_historico_sessoes(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM sessoes WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

def adicionar_alerta(user_id, data_alvo, materia, anotacao):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO agenda (user_id, data_alvo, materia, anotacao, concluido)
        VALUES (?, ?, ?, ?, 0)
    ''', (user_id, data_alvo, materia.strip(), anotacao.strip()))
    conn.commit()
    conn.close()

def obter_alertas(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, data_alvo, materia, anotacao, concluido FROM agenda WHERE user_id = ? ORDER BY data_alvo ASC', (user_id,))
    dados = c.fetchall()
    conn.close()
    return dados

def alternar_status_alerta(alerta_id, user_id, status_atual):
    novo_status = 0 if status_atual == 1 else 1
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('UPDATE agenda SET concluido = ? WHERE id = ? AND user_id = ?', (novo_status, alerta_id, user_id))
    conn.commit()
    conn.close()

def deletar_alerta(alerta_id, user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM agenda WHERE id = ? AND user_id = ?', (alerta_id, user_id))
    conn.commit()
    conn.close()

def adicionar_resumo(user_id, materia, titulo, conteudo_anotacao):
    data_criacao = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO resumos (user_id, materia, titulo, conteudo_anotacao, data_criacao)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, materia.strip(), titulo.strip(), conteudo_anotacao.strip(), data_criacao))
    conn.commit()
    conn.close()

def obter_resumos(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, materia, titulo, conteudo_anotacao, data_criacao FROM resumos WHERE user_id = ? ORDER BY data_criacao DESC', (user_id,))
    dados = c.fetchall()
    conn.close()
    return dados

def deletar_resumo(resumo_id, user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM resumos WHERE id = ? AND user_id = ?', (resumo_id, user_id))
    conn.commit()
    conn.close()
