import streamlit as st
import pandas as pd
import plotly.express as px
import time
from datetime import datetime, timedelta
import database as db

st.set_page_config(page_title="Controle de Estudos", layout="wide")
db.init_db()

# Gerenciamento de Sessão de Login
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None

# TELA DE LOGIN / CADASTRO (Caso não esteja logado)
if st.session_state.user_id is None:
    st.title("Painel de Controle de Estudos - Acesso")
    
    tab_login, tab_cadastro = st.tabs(["Entrar", "Criar Conta"])
    
    with tab_login:
        st.subheader("Fazer Login")
        with st.form("form_login"):
            usuario_input = st.text_input("Usuário")
            senha_input = st.text_input("Senha", type="password")
            submitted_login = st.form_submit_button("Entrar")
            
            if submitted_login:
                user_id = db.autenticar_usuario(usuario_input, senha_input)
                if user_id:
                    st.session_state.user_id = user_id
                    st.session_state.username = usuario_input
                    st.success("Login realizado com sucesso!")
                    st.rerun()
                else:
                    st.error("Usuário ou senha incorretos.")
                    
    with tab_cadastro:
        st.subheader("Criar Nova Conta")
        with st.form("form_cadastro"):
            novo_usuario = st.text_input("Escolha um Usuário")
            nova_senha = st.text_input("Escolha uma Senha", type="password")
            submitted_cad = st.form_submit_button("Cadastrar")
            
            if submitted_cad:
                if novo_usuario.strip() and nova_senha.strip():
                    sucesso = db.cadastrar_usuario(novo_usuario, nova_senha)
                    if sucesso:
                        st.success("Conta criada com sucesso! Vá na aba 'Entrar'.")
                    else:
                        st.error("Este nome de usuário já existe. Escolha outro.")
                else:
                    st.error("Preencha todos os campos.")
                    
    st.stop() # Para a execução aqui se não estiver logado

# ==========================================
# APLICATIVO PRINCIPAL (Usuário Logado)
# ==========================================
user_id = st.session_state.user_id

# Barra lateral com dados do usuário e botão de sair
with st.sidebar:
    st.write(f"Logado como: **{st.session_state.username}**")
    if st.button("Sair da Conta"):
        st.session_state.user_id = None
        st.session_state.username = None
        st.rerun()

if "rodando" not in st.session_state:
    st.session_state.rodando = False
if "inicio_timestamp" not in st.session_state:
    st.session_state.inicio_timestamp = None
if "tempo_acumulado" not in st.session_state:
    st.session_state.tempo_acumulado = 0

def formatar_tempo(segundos):
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    segs = int(segundos % 60)
    return f"{horas:02d}:{minutos:02d}:{segs:02d}"

def formatar_horas_minutos(segundos):
    h = int(segundos // 3600)
    m = int((segundos % 3600) // 60)
    if h > 0:
        return f"{h}h {m:02d}m"
    return f"{m}m"

st.title("Painel de Controle de Estudos")

aba_timer, aba_metricas, aba_resumos, aba_agenda = st.tabs([
    "Cronômetro e Registro", 
    "Métricas e Gráficos", 
    "Resumos e Anotações",
    "Agenda e Alertas"
])

# ==========================================
# ABA 1: CRONÔMETRO E REGISTRO
# ==========================================
with aba_timer:
    st.subheader("Sessão de Estudos")
    
    col_i1, col_i2, col_i3 = st.columns([1.5, 1.5, 1])
    with col_i1:
        materia_atual = st.text_input("Matéria", placeholder="Ex: Direito Processual Penal")
    with col_i2:
        conteudo_atual = st.text_input("Tópico / Conteúdo", placeholder="Ex: Prisão em Flagrante")
    with col_i3:
        data_atual = st.date_input("Data do Estudo", value=datetime.now())

    st.divider()

    tempo_total = st.session_state.tempo_acumulado
    if st.session_state.rodando:
        tempo_total += time.time() - st.session_state.inicio_timestamp
        
    tempo_str = formatar_tempo(tempo_total)

    st.markdown(
        f"""
        <div style="
            display: flex;
            justify-content: center;
            align-items: center;
            background-color: #0e1117;
            border: 2px solid #262730;
            border-radius: 10px;
            padding: 30px;
            margin: 20px 0;
        ">
            <span style="
                font-size: 80px;
                font-weight: 700;
                font-family: monospace;
                color: #ffaa00;
                letter-spacing: 4px;
            ">{tempo_str}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    b1, b2, b3 = st.columns(3)
    
    if b1.button("Iniciar / Retomar", use_container_width=True, disabled=st.session_state.rodando):
        if not materia_atual.strip():
            st.error("Preencha o campo Matéria antes de iniciar.")
        else:
            st.session_state.inicio_timestamp = time.time()
            st.session_state.rodando = True
            st.rerun()
        
    if b2.button("Pausar", use_container_width=True, disabled=not st.session_state.rodando):
        st.session_state.tempo_acumulado += time.time() - st.session_state.inicio_timestamp
        st.session_state.rodando = False
        st.rerun()
        
    if b3.button("Finalizar e Salvar", use_container_width=True):
        if st.session_state.rodando:
            st.session_state.tempo_acumulado += time.time() - st.session_state.inicio_timestamp
            st.session_state.rodando = False
        
        segundos_finais = int(st.session_state.tempo_acumulado)
        if segundos_finais > 0 and materia_atual.strip():
            db.registrar_sessao(
                user_id,
                materia_atual, 
                conteudo_atual, 
                segundos_finais, 
                data_atual.strftime("%Y-%m-%d")
            )
            st.session_state.tempo_acumulado = 0
            st.session_state.inicio_timestamp = None
            st.success(f"Sessão salva com sucesso: {materia_atual} ({formatar_horas_minutos(segundos_finais)})")
            time.sleep(1)
            st.rerun()
        else:
            st.error("Informe a matéria e tenha algum tempo registrado antes de salvar.")

    if st.session_state.rodando:
        time.sleep(1)
        st.rerun()

# ==========================================
# ABA 2: MÉTRICAS E GRÁFICOS
# ==========================================
with aba_metricas:
    col_topo_m, col_botao_m = st.columns([3, 1])
    with col_topo_m:
        filtro = st.radio(
            "Período de análise:", 
            ["Últimos 7 dias (Semana)", "Últimos 30 dias (Mês)", "Todo o período"], 
            horizontal=True
        )
    with col_botao_m:
        st.write("")
        if st.button("Zerar Meu Histórico", type="secondary"):
            db.zerar_historico_sessoes(user_id)
            st.success("Histórico zerado!")
            time.sleep(1)
            st.rerun()

    dados = db.obter_sessoes(user_id)
    
    if not dados:
        st.info("Nenhuma sessão de estudo registrada até o momento.")
    else:
        df = pd.DataFrame(dados, columns=["id", "materia", "conteudo", "segundos", "data"])
        df["data"] = pd.to_datetime(df["data"])
        df["horas_decimal"] = df["segundos"] / 3600.0
        
        hoje = pd.to_datetime(datetime.now().strftime("%Y-%m-%d"))
        if filtro == "Últimos 7 dias (Semana)":
            df_filtrado = df[df["data"] >= (hoje - timedelta(days=7))]
        elif filtro == "Últimos 30 dias (Mês)":
            df_filtrado = df[df["data"] >= (hoje - timedelta(days=30))]
        else:
            df_filtrado = df.copy()
            
        if df_filtrado.empty:
            st.warning("Sem registros para o período selecionado.")
        else:
            total_segundos = df_filtrado["segundos"].sum()
            total_sessoes = len(df_filtrado)
            dias_estudados = df_filtrado["data"].nunique()
            
            k1, k2, k3 = st.columns(3)
            k1.metric("Tempo Total Líquido", formatar_horas_minutos(total_segundos))
            k2.metric("Sessões Realizadas", total_sessoes)
            k3.metric("Dias Ativos no Período", dias_estudados)
            
            st.divider()
            
            g1, g2 = st.columns(2)
            
            with g1:
                st.subheader("Distribuição de Tempo por Matéria")
                df_pizza = df_filtrado.groupby("materia", as_index=False).agg(
                    horas_decimal=("horas_decimal", "sum"),
                    segundos=("segundos", "sum")
                )
                df_pizza["rotulo_tempo"] = df_pizza["segundos"].apply(formatar_horas_minutos)
                
                fig_pizza = px.pie(
                    df_pizza, 
                    values="horas_decimal", 
                    names="materia", 
                    hole=0.35,
                    custom_data=["rotulo_tempo"]
                )
                fig_pizza.update_traces(textinfo="percent+label", hovertemplate="Matéria: %{label}<br>Tempo: %{customdata[0]}<br>Porcentagem: %{percent}")
                st.plotly_chart(fig_pizza, use_container_width=True)
                
            with g2:
                st.subheader("Frequência (Vezes Estudada no Período)")
                df_freq = df_filtrado.groupby("materia", as_index=False)["id"].count()
                df_freq.rename(columns={"id": "vezes"}, inplace=True)
                fig_bar = px.bar(
                    df_freq, 
                    x="materia", 
                    y="vezes", 
                    text="vezes",
                    labels={"materia": "Matéria", "vezes": "Quantidade de Sessões"}
                )
                st.plotly_chart(fig_bar, use_container_width=True)
                
            st.subheader("Detalhamento por Conteúdo e Tempo")
            df_conteudo = df_filtrado.groupby(["materia", "conteudo"], as_index=False).agg(
                segundos_totais=("segundos", "sum"),
                frequencia=("id", "count")
            )
            df_conteudo["Tempo Gasto"] = df_conteudo["segundos_totais"].apply(formatar_horas_minutos)
            df_conteudo = df_conteudo[["materia", "conteudo", "Tempo Gasto", "frequencia"]]
            df_conteudo.rename(columns={"materia": "Matéria", "conteudo": "Conteúdo", "frequencia": "Sessões"}, inplace=True)
            
            st.dataframe(df_conteudo, use_container_width=True, hide_index=True)

# ==========================================
# ABA 3: RESUMOS E ANOTAÇÕES
# ==========================================
with aba_resumos:
    col_form_res, col_lista_res = st.columns([1, 1.5])
    
    with col_form_res:
        st.subheader("Novo Resumo / Anotação")
        with st.form("form_resumo", clear_on_submit=True):
            r_materia = st.text_input("Matéria", placeholder="Ex: Direito Constitucional")
            r_titulo = st.text_input("Título do Tópico", placeholder="Ex: Direitos Individuais e Coletivos")
            r_conteudo = st.text_area("Anotação / Resumo detalhado", height=180)
            
            if st.form_submit_button("Salvar Resumo"):
                if r_materia.strip() and r_conteudo.strip():
                    db.adicionar_resumo(user_id, r_materia, r_titulo, r_conteudo)
                    st.success("Resumo salvo com sucesso.")
                    st.rerun()
                else:
                    st.error("Preencha ao menos a Matéria e o Conteúdo.")
                    
    with col_lista_res:
        st.subheader("Banco de Resumos e Revisões")
        resumos = db.obter_resumos(user_id)
        
        if not resumos:
            st.info("Nenhum resumo cadastrado ainda.")
        else:
            filtro_materia = st.text_input("Filtrar por matéria:", placeholder="Digite para filtrar...")
            
            for item in resumos:
                r_id, r_mat, r_tit, r_txt, r_data = item
                
                if filtro_materia and filtro_materia.lower() not in r_mat.lower():
                    continue
                    
                with st.container(border=True):
                    c_txt, c_btn = st.columns([5, 1])
                    c_txt.markdown(f"**{r_mat}** — *{r_tit}* (`{r_data}`)")
                    c_txt.write(r_txt)
                    
                    if c_btn.button("Excluir", key=f"del_res_{r_id}"):
                        db.deletar_resumo(r_id, user_id)
                        st.rerun()

# ==========================================
# ABA 4: AGENDA E ALERTAS
# ==========================================
with aba_agenda:
    col_form_ag, col_lista_ag = st.columns([1, 1.5])
    
    with col_form_ag:
        st.subheader("Novo Alerta / Compromisso")
        with st.form("form_agenda", clear_on_submit=True):
            ag_data = st.date_input("Data de alerta / revisão", value=datetime.now())
            ag_materia = st.text_input("Matéria relacionada")
            ag_nota = st.text_area("Anotação / Assunto de interesse", height=120)
            
            if st.form_submit_button("Salvar na Agenda"):
                if ag_nota.strip():
                    db.adicionar_alerta(user_id, ag_data.strftime("%Y-%m-%d"), ag_materia, ag_nota)
                    st.success("Alerta registrado.")
                    st.rerun()
                else:
                    st.error("Escreva uma anotação.")
                    
    with col_lista_ag:
        st.subheader("Alertas e Revisões Programadas")
        alertas = db.obter_alertas(user_id)
        
        if not alertas:
            st.info("Nenhum alerta agendado.")
        else:
            hoje_str = datetime.now().strftime("%Y-%m-%d")
            limite_semana = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            
            for item in alertas:
                a_id, a_data, a_mat, a_nota, a_conc = item
                
                status_tag = "[CONCLUÍDO]" if a_conc == 1 else (
                    "[ATRASADO]" if a_data < hoje_str else (
                    "[ESTA SEMANA]" if a_data <= limite_semana else "[FUTURO]"
                ))
                
                with st.container(border=True):
                    c_txt, c_btn1, c_btn2 = st.columns([4, 1, 1])
                    titulo_linha = f"**{a_data}** {status_tag} — **{a_mat}**" if a_mat else f"**{a_data}** {status_tag}"
                    c_txt.markdown(titulo_linha)
                    c_txt.write(a_nota)
                    
                    label_check = "Reabrir" if a_conc == 1 else "Concluir"
                    if c_btn1.button(label_check, key=f"chk_{a_id}"):
                        db.alternar_status_alerta(a_id, user_id, a_conc)
                        st.rerun()
                        
                    if c_btn2.button("Excluir", key=f"del_{a_id}"):
                        db.deletar_alerta(a_id, user_id)
                        st.rerun()
