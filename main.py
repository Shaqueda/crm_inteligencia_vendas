import streamlit as st
import pandas as pd
import re
from datetime import datetime

# ==============================================================================
# CONFIGURAÇÃO DA PÁGINA
# ==============================================================================
st.set_page_config(
    page_title="Cavaleiros da Computaria - Sales Intelligence",
    page_icon="🧹",
    layout="wide"
)

st.title("🧹 Inteligência & Faxina de Dados")
st.markdown("Deixe sua base de clientes **impecável** para vender mais.")

# ==============================================================================
# FUNÇÕES DE LIMPEZA (O MOTOR DA FAXINA)
# ==============================================================================

def limpar_telefone(telefone):
    """Padroniza para 5585999998888"""
    if pd.isna(telefone): return None
    telefone_str = re.sub(r'\D', '', str(telefone))
    if telefone_str.startswith('0'): telefone_str = telefone_str[1:]
    if 10 <= len(telefone_str) <= 11: telefone_str = '55' + telefone_str
    if 12 <= len(telefone_str) <= 13: return telefone_str
    else: return None

def limpar_valor(valor):
    """Transforma R$ texto em número float"""
    if pd.isna(valor): return 0.0
    if isinstance(valor, (int, float)): return float(valor)
    valor_str = str(valor).replace('R$', '').replace(' ', '').replace('.', '').replace(',', '.')
    try:
        return float(valor_str)
    except:
        return 0.0

def arrumar_nome(nome):
    """Transforma 'JOAO DA SILVA ' em 'Joao Da Silva'"""
    if pd.isna(nome): return "Cliente Sem Nome"
    nome_str = str(nome).strip() # Tira espaços do começo e fim
    nome_str = re.sub(r'\s+', ' ', nome_str) # Tira espaços duplos no meio
    return nome_str.title() # Deixa a primeira letra Maiúscula

def arrumar_email(email):
    """Deixa minúsculo e tira espaços"""
    if pd.isna(email): return ""
    email_str = str(email).lower().strip()
    if "@" not in email_str: return "" # Se não tem @, nem é email
    return email_str

def normalizar_status(status):
    """Padroniza a bagunça do status"""
    s = str(status).lower().strip()
    if any(x in s for x in ['pago', 'comprou', 'ok', 'finalizado', 'aprovado']):
        return 'Comprou'
    elif any(x in s for x in ['pendente', 'andamento', 'aguardando', 'boleto']):
        return 'Em Andamento'
    elif any(x in s for x in ['cancelado', 'devolvido']):
        return 'Cancelado'
    else:
        return 'Outro' # O que não sabemos

@st.cache_data
def converter_para_csv(df):
    return df.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')

# ==============================================================================
# BARRA LATERAL
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Configurações")
    arquivo_upload = st.file_uploader("Sobe a planilha bagunçada aqui", type=['csv', 'xlsx'])
    
    st.divider()
    
    st.subheader("🕵️‍♀️ Opções de Limpeza")
    remover_duplicados = st.checkbox("Remover Clientes Duplicados?", value=True, help="Mantém apenas o último registro encontrado do mesmo telefone.")
    
    st.divider()
    
    st.subheader("💰 Critérios VIP")
    min_vip = st.slider("Mínimo Gasto (R$)", 100, 5000, 500)

# ==============================================================================
# CORPO PRINCIPAL
# ==============================================================================

if arquivo_upload:
    try:
        # --- 1. LEITURA INTELIGENTE ---
        if arquivo_upload.name.endswith('.csv'):
            df = pd.read_csv(arquivo_upload, sep=None, engine='python')
        else:
            df = pd.read_excel(arquivo_upload)
        
        total_original = len(df)
        
        # --- 2. MAPEAMENTO DE COLUNAS ---
        colunas_reais = df.columns
        mapa = {}
        for col in colunas_reais:
            c = str(col).lower().strip()
            if 'nome' in c: mapa[col] = 'nome'
            elif 'mail' in c: mapa[col] = 'email'
            elif 'tel' in c or 'cel' in c or 'zap' in c: mapa[col] = 'telefone'
            elif 'valor' in c or ('total' in c and 'r$' in c): mapa[col] = 'valor_gasto'
            elif 'status' in c or 'pedido' in c or 'situacao' in c: mapa[col] = 'status_original'
        
        df = df.rename(columns=mapa)
        
        # Validação
        if 'telefone' not in df.columns:
            st.error("❌ Não achei a coluna de Telefone. Verifique o cabeçalho.")
            st.stop()

        # Cria colunas que faltam para não dar erro
        if 'nome' not in df.columns: df['nome'] = 'Desconhecido'
        if 'email' not in df.columns: df['email'] = ''
        if 'valor_gasto' not in df.columns: df['valor_gasto'] = 0.0
        if 'status_original' not in df.columns: df['status_original'] = 'Ok'

        # --- 3. A GRANDE FAXINA ---
        
        # Limpa Telefone
        df['telefone_formatado'] = df['telefone'].apply(limpar_telefone)
        
        # Remove quem não tem telefone (lixo)
        df_limpo = df.dropna(subset=['telefone_formatado']).copy()
        lixo_removido = total_original - len(df_limpo)
        
        # Limpa Nome (Capitalize)
        df_limpo['nome'] = df_limpo['nome'].apply(arrumar_nome)
        
        # Limpa Email (Lowercase)
        df_limpo['email'] = df_limpo['email'].apply(arrumar_email)
        
        # Limpa Valor (Float)
        df_limpo['valor_gasto'] = df_limpo['valor_gasto'].apply(limpar_valor)
        
        # Normaliza Status
        df_limpo['status'] = df_limpo['status_original'].apply(normalizar_status)

        # --- 4. REMOÇÃO DE DUPLICATAS ---
        duplicados_removidos = 0
        if remover_duplicados:
            antes_dedup = len(df_limpo)
            # Remove duplicatas baseadas no TELEFONE, mantendo o último registro
            df_limpo = df_limpo.drop_duplicates(subset=['telefone_formatado'], keep='last')
            duplicados_removidos = antes_dedup - len(df_limpo)

        # --- 5. SEGMENTAÇÃO ---
        
        # VIPs: Comprou E gastou acima do valor
        clientes_vip = df_limpo[
            (df_limpo['status'] == 'Comprou') & 
            (df_limpo['valor_gasto'] >= min_vip)
        ]
        
        # Cobrança: Status Em Andamento
        clientes_cobranca = df_limpo[df_limpo['status'] == 'Em Andamento']

        # --- DASHBOARD ---
        
        st.divider()
        
        # Métricas de Limpeza
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📥 Total Original", total_original)
        c2.metric("🗑️ Lixo/Sem Zap", f"-{lixo_removido}", delta_color="inverse")
        c3.metric("👯 Duplicados", f"-{duplicados_removidos}", delta_color="inverse")
        c4.metric("✨ Base Limpa", len(df_limpo))
        
        st.divider()
        
        # Métricas de Negócio
        k1, k2 = st.columns(2)
        k1.metric("🏆 VIPs (Lookalike)", len(clientes_vip))
        k2.metric("💸 Para Cobrar", len(clientes_cobranca))
        
        st.divider()

        # --- DOWNLOAD ---
        
        tab1, tab2, tab3 = st.tabs(["💎 Meta Ads (VIP)", "📞 WhatsApp (Cobrança)", "📋 Base Completa Limpa"])
        
        with tab1:
            st.write("Ideal para criar Públicos Semelhantes (Lookalike).")
            st.dataframe(clientes_vip[['nome', 'email', 'telefone_formatado', 'valor_gasto']].head())
            st.download_button(
                "⬇️ Baixar VIPs",
                converter_para_csv(clientes_vip[['nome', 'email', 'telefone_formatado', 'valor_gasto']]),
                "base_vip_meta.csv", "text/csv"
            )
            
        with tab2:
            st.write("Lista pronta para envio de cobrança.")
            st.dataframe(clientes_cobranca[['nome', 'telefone_formatado', 'status']].head())
            st.download_button(
                "⬇️ Baixar Cobrança",
                converter_para_csv(clientes_cobranca[['nome', 'telefone_formatado', 'valor_gasto']]),
                "base_cobranca.csv", "text/csv"
            )
            
        with tab3:
            st.write("A planilha inteira, mas agora organizada e bonita.")
            st.dataframe(df_limpo.head())
            st.download_button(
                "⬇️ Baixar TUDO Limpo",
                converter_para_csv(df_limpo),
                "base_completa_higienizada.csv", "text/csv"
            )

    except Exception as e:
        st.error(f"Erro técnico: {e}")

else:
    st.info("👈 Faça o upload da planilha para a mágica acontecer.")