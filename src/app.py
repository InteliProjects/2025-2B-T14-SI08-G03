"""
NEXUS Dashboard - Document & Compliance Management
Real-time connection to ClickHouse (db_Nexus_3)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import clickhouse_connect
from datetime import datetime

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="NEXUS - Document Management",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CSS CUSTOMIZADO - VISUAL PROFISSIONAL
# ============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp { font-family: 'Inter', sans-serif; }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    
    /* === NAVEGAÇÃO SIDEBAR - RETÂNGULO SEM BOLINHA === */
    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 4px !important;
    }
    
    /* Container de cada opção */
    [data-testid="stSidebar"] [role="radiogroup"] > div {
        background: transparent !important;
        border-radius: 8px !important;
        padding: 0 !important;
        margin: 2px 0 !important;
        transition: all 0.2s ease !important;
    }
    
    [data-testid="stSidebar"] [role="radiogroup"] > div:hover {
        background: rgba(99, 102, 241, 0.15) !important;
    }
    
    /* Item selecionado - fundo escuro */
    [data-testid="stSidebar"] [role="radiogroup"] > div:has(input:checked) {
        background: rgba(99, 102, 241, 0.3) !important;
        border-left: 3px solid #6366f1 !important;
    }
    
    /* Label interno */
    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 12px 16px !important;
        margin: 0 !important;
        width: 100% !important;
        cursor: pointer !important;
    }
    
    /* ESCONDER CÍRCULO/BOLINHA DO RADIO */
    [data-testid="stSidebar"] [role="radiogroup"] [data-testid="stMarkdownContainer"] {
        display: flex !important;
        align-items: center !important;
    }
    
    [data-testid="stSidebar"] [role="radiogroup"] input[type="radio"] {
        display: none !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
        position: absolute !important;
    }
    
    [data-testid="stSidebar"] [role="radiogroup"] [data-testid="stWidgetLabel"] {
        display: none !important;
    }
    
    /* Círculo visual do Streamlit - ESCONDER */
    [data-testid="stSidebar"] [role="radiogroup"] > div > div:first-child {
        display: none !important;
    }
    
    [data-testid="stSidebar"] [role="radiogroup"] span {
        color: #e5e7eb !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
    }
    
    /* === BOTÕES DO MENU SIDEBAR === */
    [data-testid="stSidebar"] button[kind="secondary"] {
        background: transparent !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        color: #e5e7eb !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        transition: all 0.2s ease !important;
    }
    
    [data-testid="stSidebar"] button[kind="secondary"]:hover {
        background: rgba(99, 102, 241, 0.15) !important;
        border: none !important;
    }
    
    [data-testid="stSidebar"] button[kind="secondary"]:focus {
        box-shadow: none !important;
    }
    
    /* === CARDS DE MÉTRICAS === */
    .metric-card {
        background: linear-gradient(135deg, #1e1e2f 0%, #2d2d44 100%);
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #6366f1;
        margin-bottom: 10px;
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .metric-card.danger { border-left-color: #ef4444; }
    .metric-card.warning { border-left-color: #f59e0b; }
    .metric-card.success { border-left-color: #10b981; }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .metric-delta {
        font-size: 0.7rem;
        color: #6b7280;
        margin-top: 4px;
    }
    
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #f3f4f6;
        margin: 16px 0 12px 0;
        padding-bottom: 8px;
        border-bottom: 1px solid #374151;
    }
    
    .alert-card {
        background: rgba(239, 68, 68, 0.1);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 6px;
    }
    .alert-card.warning {
        background: rgba(245, 158, 11, 0.1);
        border-color: rgba(245, 158, 11, 0.3);
    }
    
    .logo-text {
        font-size: 1.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .logo-subtitle {
        font-size: 0.7rem;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    
    .connection-status {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 12px;
        background: rgba(16, 185, 129, 0.1);
        border-radius: 6px;
        font-size: 0.75rem;
        color: #10b981;
    }
    .connection-dot {
        width: 8px;
        height: 8px;
        background: #10b981;
        border-radius: 50%;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# CONEXÃO COM CLICKHOUSE (TEMPO REAL)
# ============================================================================
@st.cache_resource
def get_client():
    """Conexão persistente com ClickHouse"""
    return clickhouse_connect.get_client(
        host="10.8.8.10",
        port=8123,
        username="default",
        password="20254si08",
        database="db_Nexus_3"
    )

client = get_client()

# ============================================================================
# FUNÇÕES DE DADOS (QUERIES REAIS)
# ============================================================================
@st.cache_data(ttl=60)  # Cache de 1 minuto
def get_all_documents():
    """Busca todos os documentos consolidados (sem duplicatas)"""
    query = """
    SELECT DISTINCT 'CNDT' as Tipo, b.Company_Name as Entidade, m.Status, f.Days_Remaining_Validity, m.Certificate_Number
    FROM Fact_CNDT_Expiry f
    JOIN Dim_CNDT_Business b ON f.CNDT_Business_FK = b.CNDT_Business_PK
    JOIN Dim_CNDT_Metadata m ON f.CNDT_Metadata_FK = m.CNDT_Metadata_PK
    
    UNION ALL
    
    SELECT DISTINCT 'CND_RFB', b.Business_Name, m.Status, f.Days_Remaining_Validity, m.Certificate_Number
    FROM Fact_CND_RFB_Expiry f
    JOIN Dim_CND_RFB_Business b ON f.CND_RFB_Business_FK = b.CND_RFB_Business_PK
    JOIN Dim_CND_RFB_Metadata m ON f.CND_RFB_Metadata_FK = m.CND_Metadata_PK
    
    UNION ALL
    
    SELECT DISTINCT 'CRF_FGTS', b.Business_Name, m.Status, f.Days_Remaining_Validity, m.Certificate_Number
    FROM Fact_CRF_FGTS_Expiry f
    JOIN Dim_Business_FGTS b ON f.Business_FK = b.Business_FGTS_PK
    JOIN Dim_CRF_FGTS_Metadata m ON f.Certificate_Metadata_FK = m.CRF_Metadata_PK
    
    UNION ALL
    
    SELECT DISTINCT 'CREMESP', e.Establishment_Name, 'ATIVO', f.Days_Remaining_Validity, ''
    FROM Fact_CREMESP_Expiry f
    JOIN Dim_CREMESP_Establishment e ON f.Establishment_FK = e.Establishment_PK
    
    ORDER BY Days_Remaining_Validity ASC
    """
    result = client.query(query)
    df = pd.DataFrame(result.result_rows, columns=['Tipo', 'Entidade', 'Status', 'Dias_Restantes', 'Certificado'])
    return df

@st.cache_data(ttl=60)
def get_nfts():
    """Busca notas fiscais (sem duplicatas)"""
    query = """
    SELECT DISTINCT
        p.Provider_Name as Prestador,
        p.Client_Name as Cliente,
        s.Service_Description as Servico,
        s.Total_Amount as Valor,
        f.Days_Remaining_Validity as Dias_Restantes
    FROM Fact_NFTS_Expiry f
    JOIN Dim_NFTS_Parties p ON f.Party_FK = p.NFTS_Party_PK
    JOIN Dim_NFTS_Service s ON f.Service_FK = s.Service_PK
    ORDER BY s.Total_Amount DESC
    """
    result = client.query(query)
    df = pd.DataFrame(result.result_rows, columns=['Prestador', 'Cliente', 'Servico', 'Valor', 'Dias_Restantes'])
    return df

@st.cache_data(ttl=60)
def get_contracts():
    """Busca contratos de locação (sem duplicatas)"""
    query = """
    SELECT DISTINCT
        rp.Landlord_Name as Locador,
        rp.Tenant_Name as Locatario,
        prop.Property_Address as Endereco,
        prop.City as Cidade,
        rt.Monthly_Amount as Valor_Mensal,
        rt.Duration_Months as Duracao_Meses,
        rt.Purpose as Finalidade,
        f.Days_Remaining_Validity as Dias_Restantes
    FROM Fact_Rental_Contract_Expiry f
    JOIN Dim_Rental_Parties rp ON f.Rental_Parties_FK = rp.Rental_Parties_PK
    JOIN Dim_Rental_Property prop ON f.Property_FK = prop.Property_PK
    JOIN Dim_Rental_Terms rt ON f.Contract_Terms_FK = rt.Rental_Terms_PK
    ORDER BY rt.Monthly_Amount DESC
    """
    result = client.query(query)
    df = pd.DataFrame(result.result_rows, columns=['Locador', 'Locatario', 'Endereco', 'Cidade', 'Valor_Mensal', 'Duracao_Meses', 'Finalidade', 'Dias_Restantes'])
    return df

@st.cache_data(ttl=60)
def get_kpis():
    """Busca KPIs principais (contagens distintas)"""
    # Total de documentos únicos (usando PKs das Facts)
    total = client.query("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT CNDT_Business_FK, CNDT_Metadata_FK FROM Fact_CNDT_Expiry
            UNION ALL SELECT DISTINCT CND_RFB_Business_FK, CND_RFB_Metadata_FK FROM Fact_CND_RFB_Expiry
            UNION ALL SELECT DISTINCT Business_FK, Certificate_Metadata_FK FROM Fact_CRF_FGTS_Expiry
            UNION ALL SELECT DISTINCT Establishment_FK, Professional_FK FROM Fact_CREMESP_Expiry
            UNION ALL SELECT DISTINCT Party_FK, Service_FK FROM Fact_NFTS_Expiry
            UNION ALL SELECT DISTINCT Rental_Parties_FK, Property_FK FROM Fact_Rental_Contract_Expiry
        )
    """).result_rows[0][0]
    
    # Vencidos (documentos únicos)
    vencidos = client.query("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT CNDT_Business_FK, CNDT_Metadata_FK FROM Fact_CNDT_Expiry WHERE Days_Remaining_Validity < 0
            UNION ALL SELECT DISTINCT CND_RFB_Business_FK, CND_RFB_Metadata_FK FROM Fact_CND_RFB_Expiry WHERE Days_Remaining_Validity < 0
            UNION ALL SELECT DISTINCT Business_FK, Certificate_Metadata_FK FROM Fact_CRF_FGTS_Expiry WHERE Days_Remaining_Validity < 0
            UNION ALL SELECT DISTINCT Establishment_FK, Professional_FK FROM Fact_CREMESP_Expiry WHERE Days_Remaining_Validity < 0
            UNION ALL SELECT DISTINCT Party_FK, Service_FK FROM Fact_NFTS_Expiry WHERE Days_Remaining_Validity < 0
            UNION ALL SELECT DISTINCT Rental_Parties_FK, Property_FK FROM Fact_Rental_Contract_Expiry WHERE Days_Remaining_Validity < 0
        )
    """).result_rows[0][0]
    
    # Críticos (0-30 dias, documentos únicos)
    criticos = client.query("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT CNDT_Business_FK, CNDT_Metadata_FK FROM Fact_CNDT_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30
            UNION ALL SELECT DISTINCT CND_RFB_Business_FK, CND_RFB_Metadata_FK FROM Fact_CND_RFB_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30
            UNION ALL SELECT DISTINCT Business_FK, Certificate_Metadata_FK FROM Fact_CRF_FGTS_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30
            UNION ALL SELECT DISTINCT Establishment_FK, Professional_FK FROM Fact_CREMESP_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30
            UNION ALL SELECT DISTINCT Party_FK, Service_FK FROM Fact_NFTS_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30
            UNION ALL SELECT DISTINCT Rental_Parties_FK, Property_FK FROM Fact_Rental_Contract_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30
        )
    """).result_rows[0][0]
    
    # Valor NFs (valores distintos)
    valor_nfs = client.query("SELECT SUM(Total_Amount) FROM Dim_NFTS_Service").result_rows[0][0]
    
    # Valor Contratos (valores distintos)
    valor_contratos = client.query("SELECT SUM(Monthly_Amount) FROM Dim_Rental_Terms").result_rows[0][0]
    
    return {
        'total': total,
        'vencidos': vencidos,
        'criticos': criticos,
        'valor_nfs': float(valor_nfs) if valor_nfs else 0,
        'valor_contratos': float(valor_contratos) if valor_contratos else 0
    }

def get_status_indicator(dias):
    """Returns visual indicator based on remaining days"""
    if dias < 0:
        return "●"
    elif dias <= 30:
        return "●"
    else:
        return "●"

def get_status_label(dias):
    """Returns label based on remaining days"""
    if dias < 0:
        return "EXPIRED"
    elif dias <= 30:
        return "CRITICAL"
    else:
        return "OK"

def render_metric_card(label, value, card_type="default", delta=None):
    """Renders custom metric card"""
    type_class = {"danger": "danger", "warning": "warning", "success": "success"}.get(card_type, "")
    delta_html = f'<p class="metric-delta">{delta}</p>' if delta else '<p class="metric-delta">&nbsp;</p>'
    st.markdown(f'''
    <div class="metric-card {type_class}">
        <p class="metric-label">{label}</p>
        <p class="metric-value">{value}</p>
        {delta_html}
    </div>
    ''', unsafe_allow_html=True)

# ============================================================================
# SIDEBAR
# ============================================================================
with st.sidebar:
    st.markdown('''
    <div style="padding: 16px 0;">
        <p class="logo-text">NEXUS</p>
        <p class="logo-subtitle">Document Management</p>
    </div>
    ''', unsafe_allow_html=True)
    
    st.divider()
    
    # Custom menu with buttons
    menu_items = ["Home", "Certificates", "Invoices", "Contracts", "Dimensions"]
    
    if 'pagina' not in st.session_state:
        st.session_state.pagina = "Home"
    
    for item in menu_items:
        is_selected = st.session_state.pagina == item
        if is_selected:
            st.markdown(f'''
            <div style="background: rgba(99, 102, 241, 0.3); border-left: 3px solid #6366f1; border-radius: 8px; padding: 12px 16px; margin: 4px 0; cursor: pointer;">
                <span style="color: #ffffff; font-weight: 600; font-size: 0.9rem;">{item}</span>
            </div>
            ''', unsafe_allow_html=True)
        else:
            if st.button(item, key=f"nav_{item}", use_container_width=True):
                st.session_state.pagina = item
                st.experimental_rerun()
    
    pagina = st.session_state.pagina
    
    st.divider()
    
    st.markdown('''
    <div class="connection-status">
        <div class="connection-dot"></div>
        <span>ClickHouse Connected</span>
    </div>
    ''', unsafe_allow_html=True)
    
    st.caption(f"Updated: {datetime.now().strftime('%H:%M:%S')}")
    
    if st.button("Refresh", use_container_width=True):
        st.cache_data.clear()
        st.experimental_rerun()

# ============================================================================
# PAGE: HOME
# ============================================================================
if pagina == "Home":
    st.markdown("## Main Dashboard")
    st.caption("Consolidated view of documents and compliance")
    
    kpis = get_kpis()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        render_metric_card("Total Documents", kpis['total'])
    
    with col2:
        render_metric_card("Expired", kpis['vencidos'], "danger", f"{(kpis['vencidos']/kpis['total']*100):.0f}% of total")
    
    with col3:
        render_metric_card("Critical", kpis['criticos'], "warning", "next 30 days")
    
    with col4:
        render_metric_card("Invoices Value", f"R$ {kpis['valor_nfs']/1_000_000:.1f}M", "success")
    
    with col5:
        render_metric_card("Contracts/month", f"R$ {kpis['valor_contratos']/1_000_000:.1f}M", "success")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<p class="section-header">Expiry Status</p>', unsafe_allow_html=True)
        
        df_docs = get_all_documents()
        df_docs['Status_Calc'] = df_docs['Dias_Restantes'].apply(get_status_label)
        
        status_counts = df_docs['Status_Calc'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        
        colors = {'EXPIRED': '#ff4444', 'CRITICAL': '#ffaa00', 'OK': '#00cc44'}
        
        fig = px.pie(
            status_counts, 
            values='Count', 
            names='Status',
            color='Status',
            color_discrete_map=colors,
            hole=0.4
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<p class="section-header">Documents by Type</p>', unsafe_allow_html=True)
        
        tipo_counts = df_docs['Tipo'].value_counts().reset_index()
        tipo_counts.columns = ['Type', 'Count']
        
        # Define colors for each document type
        type_colors = {
            'CRF_FGTS': '#3b82f6',
            'CNDT': '#10b981', 
            'CND_RFB': '#f59e0b',
            'CREMESP': '#8b5cf6',
            'NFTS': '#ec4899',
            'Rental': '#06b6d4'
        }
        colors = [type_colors.get(t, '#6b7280') for t in tipo_counts['Type']]
        
        fig = go.Figure(data=[
            go.Bar(
                x=tipo_counts['Type'],
                y=tipo_counts['Count'],
                marker_color=colors,
                text=tipo_counts['Count'],
                textposition='outside',
                textfont=dict(size=14, color='white'),
                hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
            )
        ])
        fig.update_layout(
            height=350,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(
                title='',
                tickfont=dict(color='#9ca3af', size=11),
                showgrid=False
            ),
            yaxis=dict(
                title='',
                tickfont=dict(color='#9ca3af'),
                showgrid=True,
                gridcolor='rgba(255,255,255,0.1)'
            ),
            margin=dict(t=20, b=40, l=40, r=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Alerts
    st.markdown('<p class="section-header">Critical Documents</p>', unsafe_allow_html=True)
    
    df_criticos = df_docs[df_docs['Dias_Restantes'] <= 30].head(8)
    
    if not df_criticos.empty:
        for _, row in df_criticos.iterrows():
            if row['Dias_Restantes'] < 0:
                st.markdown(f'''
                <div class="alert-card">
                    <strong style="color: #ef4444;">● EXPIRED</strong> &nbsp;|&nbsp; 
                    <span style="color: #d1d5db;">{row['Tipo']}</span> &nbsp;|&nbsp;
                    <span style="color: #9ca3af;">{row['Entidade'][:45]}</span> &nbsp;|&nbsp;
                    <span style="color: #ef4444;">{abs(row['Dias_Restantes'])} days ago</span>
                </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown(f'''
                <div class="alert-card warning">
                    <strong style="color: #f59e0b;">● CRITICAL</strong> &nbsp;|&nbsp;
                    <span style="color: #d1d5db;">{row['Tipo']}</span> &nbsp;|&nbsp;
                    <span style="color: #9ca3af;">{row['Entidade'][:45]}</span> &nbsp;|&nbsp;
                    <span style="color: #f59e0b;">in {row['Dias_Restantes']} days</span>
                </div>
                ''', unsafe_allow_html=True)
    else:
        st.success("No critical documents!")
    
    st.divider()
    
    # Full table
    st.markdown('<p class="section-header">All Documents</p>', unsafe_allow_html=True)
    
    # Filters
    col_f1, col_f2, col_f3 = st.columns([2, 2, 1])
    with col_f1:
        tipo_filter = st.multiselect(
            "Type",
            options=df_docs['Tipo'].unique(),
            default=df_docs['Tipo'].unique()
        )
    with col_f2:
        status_filter = st.multiselect(
            "Status",
            options=['EXPIRED', 'CRITICAL', 'OK'],
            default=['EXPIRED', 'CRITICAL', 'OK']
        )
    with col_f3:
        st.markdown("<br>", unsafe_allow_html=True)
        csv = df_docs.to_csv(index=False).encode('utf-8')
        st.download_button("Export CSV", csv, f"docs_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv", use_container_width=True)
    
    df_filtered = df_docs[
        (df_docs['Tipo'].isin(tipo_filter)) &
        (df_docs['Status_Calc'].isin(status_filter))
    ]
    
    df_filtered['Status_Display'] = df_filtered['Dias_Restantes'].apply(get_status_label)
    
    st.dataframe(
        df_filtered[['Tipo', 'Entidade', 'Status', 'Dias_Restantes', 'Status_Display', 'Certificado']],
        use_container_width=True,
        hide_index=True,
        height=350
    )

# ============================================================================
# PÁGINA: CERTIDÕES
# ============================================================================
elif pagina == "Certificates":
    st.markdown("## Certificates")
    
    tabs = st.tabs(["CNDT", "CND RFB", "CRF FGTS", "CREMESP"])
    
    # CNDT
    with tabs[0]:
        st.caption("Labor Debt Clearance Certificate")
        
        query = """
        SELECT 
            b.Company_Name as Empresa,
            b.Tax_ID as CNPJ,
            m.Certificate_Number as Certificado,
            m.Status,
            m.Issuing_Body as Orgao,
            f.Days_Remaining_Validity as Dias
        FROM Fact_CNDT_Expiry f
        JOIN Dim_CNDT_Business b ON f.CNDT_Business_FK = b.CNDT_Business_PK
        JOIN Dim_CNDT_Metadata m ON f.CNDT_Metadata_FK = m.CNDT_Metadata_PK
        ORDER BY f.Days_Remaining_Validity ASC
        """
        df = pd.DataFrame(client.query(query).result_rows, 
                         columns=['Company', 'Tax_ID', 'Certificate', 'Status', 'Issuer', 'Days'])
        df['Situation'] = df['Days'].apply(get_status_label)
        
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    # CND RFB
    with tabs[1]:
        st.caption("Federal Debt Clearance Certificate")
        
        query = """
        SELECT 
            b.Business_Name as Empresa,
            b.CNPJ,
            m.Certificate_Number as Certificado,
            m.Certificate_Type as Tipo,
            m.Status,
            f.Days_Remaining_Validity as Dias
        FROM Fact_CND_RFB_Expiry f
        JOIN Dim_CND_RFB_Business b ON f.CND_RFB_Business_FK = b.CND_RFB_Business_PK
        JOIN Dim_CND_RFB_Metadata m ON f.CND_RFB_Metadata_FK = m.CND_Metadata_PK
        ORDER BY f.Days_Remaining_Validity ASC
        """
        df = pd.DataFrame(client.query(query).result_rows,
                         columns=['Company', 'CNPJ', 'Certificate', 'Type', 'Status', 'Days'])
        df['Situation'] = df['Days'].apply(get_status_label)
        
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    # CRF FGTS
    with tabs[2]:
        st.caption("FGTS Regularity Certificate")
        
        query = """
        SELECT 
            b.Business_Name as Empresa,
            b.CNPJ,
            b.Address_Raw as Endereco,
            m.Certificate_Number as Certificado,
            m.Status,
            f.Days_Remaining_Validity as Dias
        FROM Fact_CRF_FGTS_Expiry f
        JOIN Dim_Business_FGTS b ON f.Business_FK = b.Business_FGTS_PK
        JOIN Dim_CRF_FGTS_Metadata m ON f.Certificate_Metadata_FK = m.CRF_Metadata_PK
        ORDER BY f.Days_Remaining_Validity ASC
        """
        df = pd.DataFrame(client.query(query).result_rows,
                         columns=['Company', 'CNPJ', 'Address', 'Certificate', 'Status', 'Days'])
        df['Situation'] = df['Days'].apply(get_status_label)
        
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    # CREMESP
    with tabs[3]:
        st.caption("Regional Medical Council")
        
        query = """
        SELECT 
            e.Establishment_Name as Estabelecimento,
            e.CNPJ,
            e.Maintainer_Name as Mantenedor,
            p.Responsible_Name as Responsavel,
            p.CRM_Number as CRM,
            f.Days_Remaining_Validity as Dias
        FROM Fact_CREMESP_Expiry f
        JOIN Dim_CREMESP_Establishment e ON f.Establishment_FK = e.Establishment_PK
        JOIN Dim_CREMESP_Professional p ON f.Professional_FK = p.Professional_PK
        ORDER BY f.Days_Remaining_Validity ASC
        """
        df = pd.DataFrame(client.query(query).result_rows,
                         columns=['Establishment', 'CNPJ', 'Maintainer', 'Responsible', 'CRM', 'Days'])
        df['Situation'] = df['Days'].apply(get_status_label)
        
        st.dataframe(df, use_container_width=True, hide_index=True)

# ============================================================================
# PÁGINA: NOTAS FISCAIS
# ============================================================================
elif pagina == "Invoices":
    st.markdown("## Service Invoices")
    
    df_nfs = get_nfts()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        render_metric_card("Total Invoices", len(df_nfs))
    with col2:
        render_metric_card("Total Value", f"R$ {df_nfs['Valor'].sum():,.0f}", "success")
    with col3:
        render_metric_card("Avg per Invoice", f"R$ {df_nfs['Valor'].mean():,.0f}")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<p class="section-header">Value by Provider</p>', unsafe_allow_html=True)
        df_prestador = df_nfs.groupby('Prestador')['Valor'].sum().reset_index()
        df_prestador = df_prestador.sort_values('Valor', ascending=True).tail(8)
        fig = px.bar(df_prestador, x='Valor', y='Prestador', orientation='h', color='Valor', color_continuous_scale=['#10b981', '#059669'])
        fig.update_layout(
            height=400, 
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            font=dict(color='#9ca3af'), 
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(l=0, r=20, t=10, b=40)
        )
        fig.update_xaxes(showgrid=True, gridcolor='rgba(55,65,81,0.3)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<p class="section-header">Distribution by Client</p>', unsafe_allow_html=True)
        df_cli = df_nfs.groupby('Cliente')['Valor'].sum().reset_index()
        fig = px.bar(df_cli.sort_values('Valor', ascending=True).tail(8), x='Valor', y='Cliente', orientation='h', color='Valor', color_continuous_scale=['#6366f1', '#8b5cf6'])
        fig.update_layout(
            height=400, 
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            font=dict(color='#9ca3af'),
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(l=0, r=20, t=10, b=40)
        )
        fig.update_xaxes(showgrid=True, gridcolor='rgba(55,65,81,0.3)')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">Details</p>', unsafe_allow_html=True)
    
    df_display = df_nfs.copy()
    df_display['Valor'] = df_display['Valor'].apply(lambda x: f"R$ {x:,.2f}")
    df_display['Status'] = df_nfs['Dias_Restantes'].apply(get_status_label)
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)

# ============================================================================
# PÁGINA: CONTRATOS
# ============================================================================
elif pagina == "Contracts":
    st.markdown("## Rental Contracts")
    
    df_contracts = get_contracts()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Total Contracts", len(df_contracts))
    with col2:
        render_metric_card("Monthly Value", f"R$ {df_contracts['Valor_Mensal'].sum():,.0f}", "success")
    with col3:
        render_metric_card("Avg Monthly", f"R$ {df_contracts['Valor_Mensal'].mean():,.0f}")
    with col4:
        duracao_media = df_contracts[df_contracts['Duracao_Meses'] > 0]['Duracao_Meses'].mean()
        render_metric_card("Avg Duration", f"{duracao_media:.0f} months" if pd.notna(duracao_media) else "N/A")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<p class="section-header">By Purpose</p>', unsafe_allow_html=True)
        df_fin = df_contracts.groupby('Finalidade')['Valor_Mensal'].sum().reset_index()
        df_fin = df_fin.sort_values('Valor_Mensal', ascending=True)
        fig = px.bar(df_fin, x='Valor_Mensal', y='Finalidade', orientation='h', color='Valor_Mensal', color_continuous_scale=['#f59e0b', '#d97706'])
        fig.update_layout(
            height=350, 
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            font=dict(color='#9ca3af'),
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(l=0, r=20, t=10, b=40)
        )
        fig.update_xaxes(showgrid=True, gridcolor='rgba(55,65,81,0.3)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<p class="section-header">By City</p>', unsafe_allow_html=True)
        df_cidade = df_contracts.groupby('Cidade').size().reset_index(name='Qtd')
        df_cidade = df_cidade.sort_values('Qtd', ascending=True)
        fig = px.bar(df_cidade, x='Qtd', y='Cidade', orientation='h', color='Qtd', color_continuous_scale=['#6366f1', '#8b5cf6'])
        fig.update_layout(
            height=350, 
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            font=dict(color='#9ca3af'), 
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(l=0, r=20, t=10, b=40)
        )
        fig.update_xaxes(showgrid=True, gridcolor='rgba(55,65,81,0.3)')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-header">Details</p>', unsafe_allow_html=True)
    
    df_display = df_contracts.copy()
    df_display['Valor_Mensal'] = df_display['Valor_Mensal'].apply(lambda x: f"R$ {x:,.2f}")
    df_display['Status'] = df_contracts['Dias_Restantes'].apply(get_status_label)
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)

# ============================================================================
# PÁGINA: DIMENSÕES
# ============================================================================
elif pagina == "Dimensions":
    st.markdown("## Explore Dimensions")
    st.caption("View dimension table data")
    
    # Seletor de tabela
    dim_tables = [
        "Dim_Time", "Dim_Geography", "Dim_Document_Generic",
        "Dim_CNDT_Business", "Dim_CNDT_Metadata",
        "Dim_CND_RFB_Business", "Dim_CND_RFB_Metadata",
        "Dim_Business_FGTS", "Dim_CRF_FGTS_Metadata",
        "Dim_CREMESP_Establishment", "Dim_CREMESP_Professional",
        "Dim_NFTS_Parties", "Dim_NFTS_Service",
        "Dim_Rental_Parties", "Dim_Rental_Property", "Dim_Rental_Terms"
    ]
    
    selected_table = st.selectbox("Select Dimension", dim_tables)
    
    if selected_table:
        # Estrutura
        st.markdown(f'<p class="section-header">Estrutura: {selected_table}</p>', unsafe_allow_html=True)
        
        describe = client.query(f"DESCRIBE TABLE {selected_table}").result_rows
        df_struct = pd.DataFrame(describe, columns=['Coluna', 'Tipo', 'Default', 'Extra', 'Comment', 'Codec', 'TTL'])
        st.dataframe(df_struct[['Coluna', 'Tipo']], use_container_width=True, hide_index=True)
        
        # Dados
        st.markdown(f'<p class="section-header">Dados: {selected_table}</p>', unsafe_allow_html=True)
        
        count = client.query(f"SELECT COUNT(*) FROM {selected_table}").result_rows[0][0]
        st.caption(f"Total: {count} registros")
        
        result = client.query(f"SELECT * FROM {selected_table} LIMIT 100")
        df_data = pd.DataFrame(result.result_rows, columns=result.column_names)
        
        st.dataframe(df_data, use_container_width=True, hide_index=True)

# ============================================================================
# FOOTER
# ============================================================================
st.divider()
st.caption(f"NEXUS Dashboard | Conectado a db_Nexus_3 | Última atualização: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")