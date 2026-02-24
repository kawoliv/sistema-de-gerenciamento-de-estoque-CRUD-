import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

# --- FUNÇÕES DE BANCO DE DATOS (CRUD) ---

def conectar():
    return sqlite3.connect('estoque.db', check_same_thread=False)

def init_db():
    conn = conectar()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            preco REAL NOT NULL
            categoria TEXT
        )
    ''')
    conn.commit()
    conn.close()

def adicionar_produto(nome,categoria, qtd, preco):
    conn = conectar()
    c = conn.cursor()
    c.execute('INSERT INTO produtos (nome,categoria, quantidade, preco) VALUES (?, ?, ?,?)', (nome,categoria, qtd, preco))
    conn.commit()
    conn.close()

def deletar_produto(id_produto):
    conn = conectar()
    c = conn.cursor()
    c.execute('DELETE FROM produtos WHERE id = ?', (id_produto,))
    conn.commit()
    conn.close()


def atualizar_produto(id_atual, novo_id, novo_nome,nova_cat, nova_qtd, novo_preco):
    conn = conectar()
    c = conn.cursor()
    try:
        c.execute('''
            UPDATE produtos 
            SET id = ?, nome = ?,categoria = ?, quantidade = ?, preco = ? 
            WHERE id = ?
        ''', (novo_id, novo_nome,nova_cat, nova_qtd, novo_preco, id_atual))
        conn.commit()
        return True, "Sucesso"
    except sqlite3.IntegrityError:
        return False, "Erro: Este novo ID já está em uso por outro produto."
    finally:
        conn.close()

# --- INTERFACE STREAMLIT ---

st.set_page_config(page_title="Sistema CRUD Estoque", layout="wide")
init_db()

CATEGORIAS= ["Eletrônicos", "Alimentos", "Limpeza", "Vestuário", "Outros"]

st.title("📦 Sistema de Gestão de Estoque (CRUD)")

# Sidebar para Navegação
menu = ["Visualizar e Deletar", "Adicionar Produto", "Editar Produto"]
choice = st.sidebar.selectbox("Menu de Operações", menu)

# --- OPERAÇÃO: ADICIONAR ---
if choice == "Adicionar Produto":
    st.subheader("➕ Cadastrar Novo Item")
    with st.form("form_add"):
        nome = st.text_input("Nome do Produto")
        categoria = st.selectbox("Categoria", CATEGORIAS)
        qtd = st.number_input("Quantidade", min_value=0, step=1)
        preco = st.number_input("Preço Unitário (R$)", min_value=0.0, format="%.2f")
        btn_add = st.form_submit_button("Salvar no Banco")

        if btn_add:
            if nome:
                adicionar_produto(nome, qtd, preco)
                st.success(f"Produto '{nome}' adicionado com sucesso!")
            else:
                st.warning("Por favor, preencha o nome.")

# --- OPERAÇÃO: VISUALIZAR E DELETAR ---
elif choice == "Visualizar e Deletar":
    st.subheader("📋 Inventário Atual")
    conn = conectar()
    df = pd.read_sql("SELECT * FROM produtos", conn)
    conn.close()

    if not df.empty:
        st.dataframe(df, use_container_width=True)
        
        st.divider()
        st.subheader("🗑️ Remover Produto")
        id_para_deletar = st.selectbox("Selecione o ID para excluir", df['id'].tolist())
        if st.button("Confirmar Exclusão"):
            deletar_produto(id_para_deletar)
            st.toast("Produto removido!", icon="🗑️")
            st.rerun() # Atualiza a tela
    else:
        st.info("O estoque está vazio.")

# --- OPERAÇÃO: EDITAR ---
elif choice == "Editar Produto":
    st.subheader("📝 Atualizar Dados e ID")
    conn = conectar()
    df = pd.read_sql("SELECT * FROM produtos", conn)
    conn.close()

    if not df.empty:
        id_selecionado = st.selectbox("Selecione o produto atual (pelo ID)", df['id'].tolist())
        dados_atuais = df[df['id'] == id_selecionado].iloc[0]

        with st.form("form_edit"):
            col1, col2 = st.columns(2)
            with col1:
                # Campo para alterar o ID
                novo_id = st.number_input("Alterar ID para:", value=int(dados_atuais['id']), step=1)
                novo_nome = st.text_input("Novo Nome", value=dados_atuais['nome'])
            with col2:
                nova_qtd = st.number_input("Nova Quantidade", value=int(dados_atuais['quantidade']))
                novo_preco = st.number_input("Novo Preço", value=float(dados_atuais['preco']))
            
            btn_update = st.form_submit_button("Confirmar Alterações")

            if btn_update:
                sucesso, mensagem = atualizar_produto_com_id(
                    id_selecionado, novo_id, novo_nome, nova_qtd, novo_preco
                )
                if sucesso:
                    st.success("Produto atualizado com sucesso!")
                    st.rerun()
                else:
                    st.error(mensagem)
    else:
        st.info("Nada para editar.")

# --- DASHBOARD SIMPLES (Sempre visível no rodapé) ---
st.divider()
conn = conectar()
df_final = pd.read_sql("SELECT * FROM produtos", conn)
conn.close()

if not df_final.empty:
    fig = px.pie(df_final, values='quantidade', names='nome', title="Proporção de Itens em Estoque")
    st.plotly_chart(fig)