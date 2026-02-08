"""
Dashboard Interativo de Compliance
Permite filtrar por empresa, tipo de documento e período
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from clickhouse_driver import Client
from datetime import datetime, timedelta

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Compliance",
    page_icon="📊",
    layout="wide"
)

# --- CONFIGURAÇÃO DO CLICKHOUSE ---
@st.cache_resource
def get_clickhouse_client():
    """Cria conexão com ClickHouse (cache para reutilizar)"""
    return Client(
        host="10.8.8.10",
        port=9002,
        user="default",
        password="20254si08",
        database='db_Nexus_test',
        settings={'receive_timeout': 30, 'send_timeout': 30}
    )

client = get_clickhouse_client()

# --- FUNÇÕES DE CONSULTA ---
@st.cache_data(ttl=300)  # Cache de 5 minutos
def carregar_dados_completos():
    """Carrega todos os dados do star schema"""
    query = """
    SELECT 
        c.Company_PK,
        c.CNPJ,
        c.Business_Name as Empresa,
        c.State_UF as Estado,
        d.Document_PK,
        d.Document_Type as Tipo_Documento,
        d.Issuing_Authority as Orgao_Emissor,
        t.Time_PK,
        t.Full_Date as Data_Validade,
        t.Day_of_Week as Dia_Semana,
        t.Month_Year as Mes_Ano,
        t.Quarter as Trimestre,
        f.Days_Remaining_Validity as Dias_Restantes,
        f.Compliance_Status as Status
    FROM Fact_Compliance_Snapshot f
    JOIN Dim_Company c ON f.Company_FK = c.Company_PK
    JOIN Dim_Document d ON f.Document_FK = d.Document_PK
    JOIN Dim_Time t ON f.Time_FK = t.Time_PK
    ORDER BY t.Full_Date
    """
    
    result = client.execute(query)
    
    if not result:
        return pd.DataFrame()
    
    df = pd.DataFrame(result, columns=[
        'Company_PK', 'CNPJ', 'Empresa', 'Estado',
        'Document_PK', 'Tipo_Documento', 'Orgao_Emissor',
        'Time_PK', 'Data_Validade', 'Dia_Semana', 'Mes_Ano', 'Trimestre',
        'Dias_Restantes', 'Status'
    ])
    
    return df

# --- INTERFACE PRINCIPAL ---
st.title("📊 Dashboard de Compliance - Monitoramento de Documentos")
st.markdown("""
Sistema de acompanhamento de documentos regulatórios e contratos de empresas.  
Monitora CND, CNDT, CRF FGTS, CREMESP e Contratos de Locação.
""")
st.markdown("---")

# Carregar dados
with st.spinner("Carregando dados do banco..."):
    df = carregar_dados_completos()

if df.empty:
    st.error("❌ Nenhum dado encontrado no banco de dados")
    st.stop()

# Limpar dados inválidos
# Remover empresas com nomes inválidos
df = df[~df['Empresa'].isin(['N/A', 'nan', 'NaN', 'null', ''])]
df = df[df['Empresa'].notna()]

# Remover CNPJs vazios ou inválidos
df = df[df['CNPJ'].notna()]
df = df[df['CNPJ'] != '']

# Converter Data_Validade para datetime se necessário
df['Data_Validade'] = pd.to_datetime(df['Data_Validade'])

# Calcular dias restantes em tempo real (desde hoje)
hoje = pd.Timestamp(datetime.now().date())
df['Dias_Restantes_Hoje'] = (df['Data_Validade'] - hoje).dt.days

# Criar coluna de status atualizado
def calcular_status_atual(dias):
    if dias < 0:
        return "Vencido"
    elif dias <= 30:
        return "Crítico"
    elif dias <= 90:
        return "Atenção"
    else:
        return "Regular"

df['Status_Atual'] = df['Dias_Restantes_Hoje'].apply(calcular_status_atual)

# --- SIDEBAR COM FILTROS ---
st.sidebar.header("🔍 Filtros")

# Mostrar estatísticas dos dados
total_empresas = df['Empresa'].nunique()
total_docs = len(df)
st.sidebar.info(f"""
**📊 Dados Disponíveis**  
🏢 {total_empresas} empresas  
📄 {total_docs} documentos
""")

st.sidebar.markdown("---")

# Filtro: Empresa
empresas_validas = sorted([emp for emp in df['Empresa'].unique() if emp and str(emp).strip() != ''])
empresas_disponiveis = ['Todas'] + empresas_validas
empresa_selecionada = st.sidebar.selectbox(
    "🏢 Selecione a Empresa:",
    empresas_disponiveis
)

# Filtro: Tipo de Documento
tipos_disponiveis = ['Todos'] + sorted(df['Tipo_Documento'].unique().tolist())
tipo_selecionado = st.sidebar.selectbox(
    "📄 Selecione o Tipo de Documento:",
    tipos_disponiveis
)

# Filtro: Status
status_disponiveis = ['Todos'] + sorted(df['Status'].unique().tolist())
status_selecionado = st.sidebar.selectbox(
    "⚠️ Selecione o Status:",
    status_disponiveis
)

# Filtro: Intervalo de Datas
st.sidebar.markdown("---")
st.sidebar.subheader("📅 Período de Validade")

# Obter range de datas disponíveis (apenas para valores padrão)
data_min = df['Data_Validade'].min()
data_max = df['Data_Validade'].max()

# Informar ao usuário o range dos dados
st.sidebar.caption(f"📊 Dados disponíveis: {data_min.strftime('%d/%m/%Y')} a {data_max.strftime('%d/%m/%Y')}")

# Seletor de intervalo de datas (SEM LIMITES)
col_data1, col_data2 = st.sidebar.columns(2)

with col_data1:
    data_inicio = st.date_input(
        "De:",
        value=data_min,
        format="DD/MM/YYYY",
        help="Selecione qualquer data (sem limites)"
    )

with col_data2:
    data_fim = st.date_input(
        "Até:",
        value=data_max,
        format="DD/MM/YYYY",
        help="Selecione qualquer data (sem limites)"
    )

# Validar intervalo de datas
if data_inicio > data_fim:
    st.sidebar.error("⚠️ Data inicial deve ser menor que data final!")
    st.sidebar.info("As datas foram trocadas automaticamente")
    data_inicio, data_fim = data_fim, data_inicio

# Aplicar filtros
df_filtrado = df.copy()

if empresa_selecionada != 'Todas':
    df_filtrado = df_filtrado[df_filtrado['Empresa'] == empresa_selecionada]

if tipo_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Tipo_Documento'] == tipo_selecionado]

if status_selecionado != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Status'] == status_selecionado]

# Filtro de intervalo de datas
df_filtrado = df_filtrado[
    (df_filtrado['Data_Validade'] >= pd.Timestamp(data_inicio)) &
    (df_filtrado['Data_Validade'] <= pd.Timestamp(data_fim))
]

# --- MÉTRICAS PRINCIPAIS ---
st.header("📈 Visão Geral")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_docs = len(df_filtrado)
    st.metric("📄 Total de Documentos", total_docs)

with col2:
    empresas_unicas = df_filtrado['Empresa'].nunique()
    st.metric("🏢 Empresas", empresas_unicas)

with col3:
    docs_vencidos = len(df_filtrado[df_filtrado['Status_Atual'] == 'Vencido'])
    percentual_vencido = (docs_vencidos / total_docs * 100) if total_docs > 0 else 0
    st.metric(
        "⚠️ Documentos Vencidos", 
        docs_vencidos,
        delta=f"{percentual_vencido:.1f}%",
        delta_color="inverse"
    )

with col4:
    # Calcular média de dias restantes (apenas para documentos não vencidos)
    docs_validos = df_filtrado[df_filtrado['Dias_Restantes_Hoje'] >= 0]
    if len(docs_validos) > 0:
        media_dias = int(docs_validos['Dias_Restantes_Hoje'].mean())
        st.metric("⏰ Média Dias Restantes", f"{media_dias} dias")
    else:
        st.metric("⏰ Média Dias Restantes", "N/A")

st.markdown("---")

# --- ALERTAS CRÍTICOS ---
if not df_filtrado.empty:
    # Documentos mais críticos (vencidos ou prestes a vencer)
    docs_criticos = df_filtrado[df_filtrado['Dias_Restantes_Hoje'] <= 30].copy()
    
    if not docs_criticos.empty:
        st.subheader("🚨 Atenção: Documentos Críticos")
        
        # Ordenar por dias restantes (mais urgente primeiro)
        docs_criticos = docs_criticos.sort_values('Dias_Restantes_Hoje')
        
        # Mostrar top 5 documentos mais críticos
        top_criticos = docs_criticos.head(5)
        
        for idx, row in top_criticos.iterrows():
            dias = row['Dias_Restantes_Hoje']
            
            if dias < 0:
                cor = "🔴"
                mensagem = f"**VENCIDO há {abs(dias)} dia{'s' if abs(dias) > 1 else ''}**"
            elif dias == 0:
                cor = "⚠️"
                mensagem = "**VENCE HOJE!**"
            elif dias <= 7:
                cor = "🔴"
                mensagem = f"**Vence em {dias} dia{'s' if dias > 1 else ''}**"
            elif dias <= 30:
                cor = "🟡"
                mensagem = f"Vence em {dias} dias (crítico)"
            else:
                cor = "🟠"
                mensagem = f"Vence em {dias} dias"
            
            st.warning(
                f"{cor} **{row['Empresa']}** - {row['Tipo_Documento']} | "
                f"Validade: {pd.to_datetime(row['Data_Validade']).strftime('%d/%m/%Y')} | "
                f"{mensagem}"
            )
        
        if len(docs_criticos) > 5:
            st.caption(f"... e mais {len(docs_criticos) - 5} documento(s) crítico(s)")
    
    st.markdown("---")

# --- GRÁFICOS ---
if not df_filtrado.empty:
    
    # Layout com 2 colunas
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("📊 Distribuição por Status")
        
        # Gráfico de Pizza - Status
        status_counts = df_filtrado['Status'].value_counts()
        
        cores_status = {
            'Vencido': '#ff4444',
            'Em Alerta': '#ffaa00',
            'Válido': '#00cc44',
            'Data Inválida': '#999999'
        }
        
        fig_status = go.Figure(data=[go.Pie(
            labels=status_counts.index,
            values=status_counts.values,
            hole=0.4,
            marker=dict(colors=[cores_status.get(s, '#cccccc') for s in status_counts.index])
        )])
        
        fig_status.update_layout(
            height=400,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
        )
        
        st.plotly_chart(fig_status, use_container_width=True)
    
    with col_right:
        st.subheader("📄 Documentos por Tipo")
        
        # Gráfico de Barras - Tipo de Documento
        tipo_counts = df_filtrado['Tipo_Documento'].value_counts().reset_index()
        tipo_counts.columns = ['Tipo', 'Quantidade']
        
        fig_tipos = px.bar(
            tipo_counts,
            x='Tipo',
            y='Quantidade',
            color='Quantidade',
            color_continuous_scale='Blues',
            text='Quantidade'
        )
        
        fig_tipos.update_traces(textposition='outside')
        fig_tipos.update_layout(
            height=400,
            showlegend=False,
            xaxis_title="Tipo de Documento",
            yaxis_title="Quantidade"
        )
        
        st.plotly_chart(fig_tipos, use_container_width=True)
    
    # Gráfico de Linha - Vencimentos ao Longo do Tempo
    st.subheader("📅 Linha do Tempo de Vencimentos")
    
    if len(df_filtrado) > 0:
        # Criar coluna de mês para agrupamento
        df_filtrado['Mes_Completo'] = pd.to_datetime(df_filtrado['Data_Validade']).dt.to_period('M').astype(str)
        
        # Agrupar por mês
        timeline = df_filtrado.groupby('Mes_Completo').size().reset_index()
        timeline.columns = ['Mes', 'Quantidade']
        timeline = timeline.sort_values('Mes')
        
        # Adicionar informação de ano/mês formatado
        timeline['Mes_Formatado'] = timeline['Mes'].apply(
            lambda x: pd.Period(x).strftime('%b/%Y')
        )
        
        fig_timeline = px.line(
            timeline,
            x='Mes_Formatado',
            y='Quantidade',
            markers=True,
            title=f'Documentos Vencendo por Mês ({data_inicio.strftime("%m/%Y")} - {data_fim.strftime("%m/%Y")})'
        )
        
        fig_timeline.update_traces(
            line=dict(color='#0066cc', width=3),
            marker=dict(size=8)
        )
        
        fig_timeline.update_layout(
            height=400,
            xaxis_title="Período (Mês/Ano)",
            yaxis_title="Quantidade de Documentos",
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_timeline, use_container_width=True)
    else:
        st.warning("⚠️ Nenhum dado no período selecionado para exibir a linha do tempo")
    
    # Heatmap - Empresas x Tipo de Documento
    st.subheader("🔥 Mapa de Calor: Empresas x Tipos de Documento")
    
    heatmap_data = df_filtrado.groupby(['Empresa', 'Tipo_Documento']).size().reset_index()
    heatmap_data.columns = ['Empresa', 'Tipo_Documento', 'Quantidade']
    
    heatmap_pivot = heatmap_data.pivot(
        index='Empresa',
        columns='Tipo_Documento',
        values='Quantidade'
    ).fillna(0)
    
    fig_heatmap = px.imshow(
        heatmap_pivot,
        labels=dict(x="Tipo de Documento", y="Empresa", color="Quantidade"),
        color_continuous_scale='RdYlGn_r',
        aspect="auto"
    )
    
    fig_heatmap.update_layout(height=400)
    
    st.plotly_chart(fig_heatmap, use_container_width=True)
    
    st.markdown("---")
    
    # --- TABELA DETALHADA ---
    st.subheader("📋 Detalhamento dos Documentos")
    
    # Preparar tabela para exibição
    df_exibir = df_filtrado[[
        'Empresa', 'CNPJ', 'Tipo_Documento', 'Orgao_Emissor',
        'Data_Validade', 'Dias_Restantes_Hoje', 'Status_Atual', 'Estado'
    ]].copy()
    
    # Formatar colunas
    df_exibir['Data_Validade'] = pd.to_datetime(df_exibir['Data_Validade']).dt.strftime('%d/%m/%Y')
    
    # Criar coluna formatada com dias restantes
    def formatar_dias_restantes(dias):
        if dias < 0:
            return f"🔴 {dias} (há {abs(dias)} dia{'s' if abs(dias) > 1 else ''})"
        elif dias == 0:
            return f"⚠️ 0 (VENCE HOJE)"
        elif dias <= 7:
            return f"🔴 {dias} (em {dias} dia{'s' if dias > 1 else ''})"
        elif dias <= 30:
            return f"🟡 {dias} (crítico)"
        elif dias <= 90:
            return f"🟠 {dias} (atenção)"
        else:
            return f"🟢 {dias} dias"
    
    df_exibir['Dias_Restantes_Formatado'] = df_exibir['Dias_Restantes_Hoje'].apply(formatar_dias_restantes)
    
    # Adicionar emoji ao status
    status_emoji = {
        'Vencido': '🔴',
        'Crítico': '🟡',
        'Atenção': '�',
        'Regular': '🟢'
    }
    df_exibir['Status_Formatado'] = df_exibir['Status_Atual'].apply(lambda x: f"{status_emoji.get(x, '')} {x}")
    
    # Ordenar por dias restantes (mais críticos primeiro)
    df_exibir = df_exibir.sort_values('Dias_Restantes_Hoje')
    
    # Selecionar colunas finais para exibição
    df_exibir_final = df_exibir[[
        'Empresa', 'CNPJ', 'Tipo_Documento', 'Orgao_Emissor',
        'Data_Validade', 'Dias_Restantes_Formatado', 'Status_Formatado', 'Estado'
    ]].copy()
    
    df_exibir_final.columns = [
        'Empresa', 'CNPJ', 'Tipo de Documento', 'Órgão Emissor',
        'Data Validade', 'Dias Restantes', 'Status', 'UF'
    ]
    
    # Mostrar filtros aplicados
    filtros_ativos = []
    if empresa_selecionada != 'Todas':
        filtros_ativos.append(f"Empresa: {empresa_selecionada}")
    if tipo_selecionado != 'Todos':
        filtros_ativos.append(f"Tipo: {tipo_selecionado}")
    if status_selecionado != 'Todos':
        filtros_ativos.append(f"Status: {status_selecionado}")
    if data_inicio != data_min or data_fim != data_max:
        filtros_ativos.append(f"Período: {data_inicio.strftime('%d/%m/%Y')} - {data_fim.strftime('%d/%m/%Y')}")
    
    if filtros_ativos:
        st.info(f"**Filtros ativos:** {' | '.join(filtros_ativos)} | **{len(df_filtrado)} de {len(df)} registros**")
    else:
        st.info(f"**Visualizando todos os dados:** {len(df_filtrado)} registros")
    
    # Exibir tabela
    st.dataframe(
        df_exibir_final,
        use_container_width=True,
        hide_index=True,
        height=400
    )
    
    # Botão de download
    csv = df_exibir_final.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Baixar dados em CSV",
        data=csv,
        file_name=f'compliance_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
        mime='text/csv'
    )

else:
    st.warning("⚠️ Nenhum dado encontrado com os filtros selecionados.")
    st.info("""
    **Dicas:**
    - Tente ajustar o intervalo de datas
    - Verifique se há dados no período selecionado
    - Remova alguns filtros para ampliar a busca
    """)

# --- FOOTER ---
st.markdown("---")
col_footer1, col_footer2, col_footer3 = st.columns(3)

with col_footer1:
    st.caption(f"📊 Dashboard de Compliance")
    
with col_footer2:
    st.caption(f"🔄 Atualizado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
with col_footer3:
    if st.button("🔄 Atualizar Dados"):
        st.cache_data.clear()
        st.rerun()
