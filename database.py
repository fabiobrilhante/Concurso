import sqlite3
from datetime import datetime

DB_NAME = "estudos.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            materia TEXT NOT NULL,
            conteudo TEXT,
            duracao_segundos INTEGER NOT NULL,
            data_estudo DATE NOT NULL
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS agenda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_alvo DATE NOT NULL,
            materia TEXT,
            anotacao TEXT NOT NULL,
            concluido INTEGER DEFAULT 0
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS resumos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            materia TEXT NOT NULL,
            titulo TEXT NOT NULL,
            conteudo_anotacao TEXT NOT NULL,
            data_criacao DATE NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def registrar_sessao(materia, conteudo, duracao_segundos, data_estudo=None):
    if data_estudo is None:
        data_estudo = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO sessoes (materia, conteudo, duracao_segundos, data_estudo)
        VALUES (?, ?, ?, ?)
    ''', (materia.strip(), conteudo.strip(), duracao_segundos, data_estudo))
    conn.commit()
    conn.close()

def obter_sessoes():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, materia, conteudo, duracao_segundos, data_estudo FROM sessoes')
    dados = c.fetchall()
    conn.close()
    return dados

def zerar_historico_sessoes():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM sessoes')
    conn.commit()
    conn.close()

def adicionar_alerta(data_alvo, materia, anotacao):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO agenda (data_alvo, materia, anotacao, concluido)
        VALUES (?, ?, ?, 0)
    ''', (data_alvo, materia.strip(), anotacao.strip()))
    conn.commit()
    conn.close()

def obter_alertas():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, data_alvo, materia, anotacao, concluido FROM agenda ORDER BY data_alvo ASC')
    dados = c.fetchall()
    conn.close()
    return dados

def alternar_status_alerta(alerta_id, status_atual):
    novo_status = 0 if status_atual == 1 else 1
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('UPDATE agenda SET concluido = ? WHERE id = ?', (novo_status, alerta_id))
    conn.commit()
    conn.close()

def deletar_alerta(alerta_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM agenda WHERE id = ?', (alerta_id,))
    conn.commit()
    conn.close()

def adicionar_resumo(materia, titulo, conteudo_anotacao):
    data_criacao = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO resumos (materia, titulo, conteudo_anotacao, data_criacao)
        VALUES (?, ?, ?, ?)
    ''', (materia.strip(), titulo.strip(), conteudo_anotacao.strip(), data_criacao))
    conn.commit()
    conn.close()

def obter_resumos():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, materia, titulo, conteudo_anotacao, data_criacao FROM resumos ORDER BY data_criacao DESC')
    dados = c.fetchall()
    conn.close()
    return dados

def deletar_resumo(resumo_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM resumos WHERE id = ?', (resumo_id,))
    conn.commit()
    conn.close()
