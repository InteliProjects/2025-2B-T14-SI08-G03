"""
NEXUS Dashboard v2 - Unified Timeline View
Single page with timeline-based document visualization
Real-time connection to ClickHouse (db_Nexus_3)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import clickhouse_connect
from datetime import datetime, timedelta

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="NEXUS - Document Timeline",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar colapsada por padrão
)

# ============================================================================
# CSS - VISUAL LIMPO E MODERNO
# ============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* FORCE LIGHT THEME */
    :root {
        color-scheme: light !important;
    }
    
    .stApp {
        font-family: 'Inter', sans-serif;
        background: #e8e8e8 !important;
        color: #111827 !important;
    }
    
    /* Force all text to be dark */
    .stApp, .stApp * {
        color: #111827;
    }
    
    /* Header */
    .main-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 20px 0;
        border-bottom: 2px solid #d1d5db;
        margin-bottom: 24px;
        background: #ffffff;
        margin: -1rem -1rem 24px -1rem;
        padding: 20px 24px;
    }
    
    .logo-container {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .logo-text {
        font-size: 1.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #2b3279 0%, #ed6e18 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .logo-divider {
        width: 2px;
        height: 24px;
        background: #2b3279;
    }
    
    .logo-subtitle {
        font-size: 0.85rem;
        color: #111827;
        font-weight: 600;
    }
    
    /* Metric Cards Row */
    .metrics-row {
        display: flex;
        gap: 16px;
        margin-bottom: 24px;
    }
    
    .metric-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 20px 24px;
        flex: 1;
        border-left: 5px solid #2b3279;
        box-shadow: 0 2px 8px rgba(0,0,0,0.12);
    }
    .metric-card.danger { border-left-color: #ef4444; }
    .metric-card.warning { border-left-color: #ed6e18; }
    .metric-card.success { border-left-color: #10b981; }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #111827;
        margin: 0;
        line-height: 1.2;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #1f2937;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 4px;
        font-weight: 600;
    }
    
    /* Filter Bar */
    .filter-bar {
        background: #ffffff;
        border-radius: 12px;
        padding: 16px 24px;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.12);
    }
    
    .filter-label {
        font-size: 0.75rem;
        color: #111827;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: #111827;
        margin: 24px 0 16px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .section-header::before {
        content: '';
        width: 4px;
        height: 18px;
        background: #ed6e18;
        border-radius: 2px;
    }
    
    /* Timeline Card */
    .timeline-event {
        background: #ffffff;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 8px;
        border-left: 4px solid #2b3279;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 6px rgba(0,0,0,0.1);
    }
    .timeline-event.expired { border-left-color: #ef4444; }
    .timeline-event.critical { border-left-color: #ed6e18; }
    .timeline-event.ok { border-left-color: #10b981; }
    
    /* Status badges */
    .status-badge {
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    .status-expired { background: rgba(239,68,68,0.15); color: #dc2626; }
    .status-critical { background: rgba(237,110,24,0.15); color: #c2410c; }
    .status-ok { background: rgba(16,185,129,0.15); color: #059669; }
    
    /* Data Table styling */
    .dataframe {
        font-size: 0.85rem !important;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stSidebar"] {display: none;}
    
    /* Override Streamlit default styles for light theme */
    .stSelectbox > div > div {
        background-color: #ffffff !important;
        border-color: #d1d5db !important;
        border-width: 2px !important;
    }
    
    /* Selectbox text color - FORCE WHITE BACKGROUND */
    .stSelectbox [data-baseweb="select"] {
        background-color: #ffffff !important;
    }
    .stSelectbox [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #111827 !important;
    }
    .stSelectbox [data-baseweb="select"] span {
        color: #111827 !important;
    }
    .stSelectbox svg {
        fill: #111827 !important;
    }
    
    /* Dropdown menu styling */
    [data-baseweb="popover"] {
        background-color: #ffffff !important;
    }
    [data-baseweb="menu"] {
        background-color: #ffffff !important;
    }
    [data-baseweb="menu"] li {
        background-color: #ffffff !important;
        color: #111827 !important;
    }
    [data-baseweb="menu"] li:hover {
        background-color: #f3f4f6 !important;
    }
    
    .stButton > button {
        background-color: #2b3279 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
    }
    .stButton > button p,
    .stButton > button span,
    .stButton > button div {
        color: #ffffff !important;
    }
    .stButton > button:hover {
        background-color: #ed6e18 !important;
        color: #ffffff !important;
    }
    .stButton > button:hover p,
    .stButton > button:hover span,
    .stButton > button:hover div {
        color: #ffffff !important;
    }
    
    /* Year selector styling */
    .year-btn {
        background: #ffffff;
        border: 2px solid #d1d5db;
        border-radius: 8px;
        padding: 8px 16px;
        color: #111827;
        cursor: pointer;
        transition: all 0.2s;
        font-weight: 500;
    }
    .year-btn:hover, .year-btn.active {
        background: #2b3279;
        border-color: #2b3279;
        color: white;
    }
    
    /* Connection indicator */
    .connection-indicator {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.75rem;
        color: #10b981;
    }
    .connection-dot {
        width: 6px;
        height: 6px;
        background: #10b981;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    /* Info Tooltip */
    .info-tooltip {
        position: relative;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 18px;
        height: 18px;
        background: #2b3279;
        border-radius: 50%;
        font-size: 11px;
        color: #ffffff;
        cursor: help;
        margin-left: 6px;
        font-weight: 700;
    }
    .info-tooltip:hover {
        background: #ed6e18;
        color: white;
    }
    .info-tooltip .tooltip-text {
        visibility: hidden;
        width: 280px;
        background: #2b3279;
        color: #ffffff;
        text-align: left;
        border-radius: 8px;
        padding: 12px 14px;
        position: absolute;
        z-index: 1000;
        bottom: 125%;
        left: 50%;
        margin-left: -140px;
        opacity: 0;
        transition: opacity 0.3s;
        font-size: 12px;
        font-weight: 400;
        line-height: 1.5;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        border: none;
    }
    .info-tooltip .tooltip-text::after {
        content: '';
        position: absolute;
        top: 100%;
        left: 50%;
        margin-left: -6px;
        border-width: 6px;
        border-style: solid;
        border-color: #2b3279 transparent transparent transparent;
    }
    .info-tooltip:hover .tooltip-text {
        visibility: visible;
        opacity: 1;
    }
    .tooltip-title {
        font-weight: 600;
        color: #ed6e18;
        margin-bottom: 4px;
    }
    
    /* Chart containers */
    .chart-container {
        background: #ffffff;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    
    /* Legend container */
    .legend-container {
        background: #ffffff;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# CLICKHOUSE CONNECTION
# ============================================================================
@st.cache_resource
def get_client():
    """Persistent ClickHouse connection"""
    return clickhouse_connect.get_client(
        host="10.8.8.10",
        port=8123,
        username="default",
        password="20254si08",
        database="db_Nexus_3"
    )

client = get_client()

# ============================================================================
# DATA FUNCTIONS
# ============================================================================
@st.cache_data(ttl=60)
def get_all_companies():
    """Get all unique companies from all document types"""
    query = """
    SELECT DISTINCT Company_Name FROM Dim_CNDT_Business
    UNION ALL
    SELECT DISTINCT Business_Name FROM Dim_CND_RFB_Business
    UNION ALL
    SELECT DISTINCT Business_Name FROM Dim_Business_FGTS
    UNION ALL
    SELECT DISTINCT Establishment_Name FROM Dim_CREMESP_Establishment
    ORDER BY 1
    """
    result = client.query(query)
    companies = [row[0] for row in result.result_rows if row[0]]
    return sorted(set(companies))

@st.cache_data(ttl=60)
def get_timeline_data(company_filter=None, year_filter=None, month_filter=None):
    """Get documents with timeline info (expiry dates)"""
    
    # Query using LEFT JOIN and parsing date from Time_FK (YYYYMMDD format) when Dim_Time is missing
    # Uses IF to handle invalid dates (0 values)
    query = """
    SELECT DISTINCT
        'CNDT' as Doc_Type,
        b.Company_Name as Company,
        m.Certificate_Number as Document_ID,
        COALESCE(t_exp.Full_Date, toDate(concat(toString(intDiv(f.Expiry_Time_FK, 10000)), '-', toString(intDiv(f.Expiry_Time_FK % 10000, 100)), '-', toString(f.Expiry_Time_FK % 100)))) as Expiry_Date,
        COALESCE(t_exp.Year, toUInt16(intDiv(f.Expiry_Time_FK, 10000))) as Expiry_Year,
        COALESCE(t_exp.Month, toUInt8(intDiv(f.Expiry_Time_FK % 10000, 100))) as Expiry_Month,
        f.Days_Remaining_Validity as Days_Remaining,
        m.Status
    FROM Fact_CNDT_Expiry f
    JOIN Dim_CNDT_Business b ON f.CNDT_Business_FK = b.CNDT_Business_PK
    JOIN Dim_CNDT_Metadata m ON f.CNDT_Metadata_FK = m.CNDT_Metadata_PK
    LEFT JOIN Dim_Time t_exp ON f.Expiry_Time_FK = t_exp.Time_PK
    WHERE f.Expiry_Time_FK > 0
    
    UNION ALL
    
    SELECT DISTINCT
        'CND_RFB',
        b.Business_Name,
        m.Certificate_Number,
        COALESCE(t_exp.Full_Date, toDate(concat(toString(intDiv(f.Expiry_Time_FK, 10000)), '-', toString(intDiv(f.Expiry_Time_FK % 10000, 100)), '-', toString(f.Expiry_Time_FK % 100)))) as Expiry_Date,
        COALESCE(t_exp.Year, toUInt16(intDiv(f.Expiry_Time_FK, 10000))) as Expiry_Year,
        COALESCE(t_exp.Month, toUInt8(intDiv(f.Expiry_Time_FK % 10000, 100))) as Expiry_Month,
        f.Days_Remaining_Validity,
        m.Status
    FROM Fact_CND_RFB_Expiry f
    JOIN Dim_CND_RFB_Business b ON f.CND_RFB_Business_FK = b.CND_RFB_Business_PK
    JOIN Dim_CND_RFB_Metadata m ON f.CND_RFB_Metadata_FK = m.CND_Metadata_PK
    LEFT JOIN Dim_Time t_exp ON f.Expiry_Time_FK = t_exp.Time_PK
    WHERE f.Expiry_Time_FK > 0
    
    UNION ALL
    
    SELECT DISTINCT
        'CRF_FGTS',
        b.Business_Name,
        m.Certificate_Number,
        COALESCE(t_exp.Full_Date, toDate(concat(toString(intDiv(f.Expiry_Time_FK, 10000)), '-', toString(intDiv(f.Expiry_Time_FK % 10000, 100)), '-', toString(f.Expiry_Time_FK % 100)))) as Expiry_Date,
        COALESCE(t_exp.Year, toUInt16(intDiv(f.Expiry_Time_FK, 10000))) as Expiry_Year,
        COALESCE(t_exp.Month, toUInt8(intDiv(f.Expiry_Time_FK % 10000, 100))) as Expiry_Month,
        f.Days_Remaining_Validity,
        m.Status
    FROM Fact_CRF_FGTS_Expiry f
    JOIN Dim_Business_FGTS b ON f.Business_FK = b.Business_FGTS_PK
    JOIN Dim_CRF_FGTS_Metadata m ON f.Certificate_Metadata_FK = m.CRF_Metadata_PK
    LEFT JOIN Dim_Time t_exp ON f.Expiry_Time_FK = t_exp.Time_PK
    WHERE f.Expiry_Time_FK > 0
    
    UNION ALL
    
    SELECT DISTINCT
        'CREMESP',
        e.Establishment_Name,
        toString(p.CRM_Number),
        COALESCE(t_exp.Full_Date, toDate(concat(toString(intDiv(f.Expiry_Time_FK, 10000)), '-', toString(intDiv(f.Expiry_Time_FK % 10000, 100)), '-', toString(f.Expiry_Time_FK % 100)))) as Expiry_Date,
        COALESCE(t_exp.Year, toUInt16(intDiv(f.Expiry_Time_FK, 10000))) as Expiry_Year,
        COALESCE(t_exp.Month, toUInt8(intDiv(f.Expiry_Time_FK % 10000, 100))) as Expiry_Month,
        f.Days_Remaining_Validity,
        'ATIVO'
    FROM Fact_CREMESP_Expiry f
    JOIN Dim_CREMESP_Establishment e ON f.Establishment_FK = e.Establishment_PK
    JOIN Dim_CREMESP_Professional p ON f.Professional_FK = p.Professional_PK
    LEFT JOIN Dim_Time t_exp ON f.Expiry_Time_FK = t_exp.Time_PK
    WHERE f.Expiry_Time_FK > 0
    
    UNION ALL
    
    SELECT DISTINCT
        'NFTS',
        p.Provider_Name,
        f.NFTS_Document_ID,
        COALESCE(t_exp.Full_Date, toDate(concat(toString(intDiv(f.Due_Time_FK, 10000)), '-', toString(intDiv(f.Due_Time_FK % 10000, 100)), '-', toString(f.Due_Time_FK % 100)))) as Expiry_Date,
        COALESCE(t_exp.Year, toUInt16(intDiv(f.Due_Time_FK, 10000))) as Expiry_Year,
        COALESCE(t_exp.Month, toUInt8(intDiv(f.Due_Time_FK % 10000, 100))) as Expiry_Month,
        f.Days_Remaining_Validity,
        'EMITIDA'
    FROM Fact_NFTS_Expiry f
    JOIN Dim_NFTS_Parties p ON f.Party_FK = p.NFTS_Party_PK
    LEFT JOIN Dim_Time t_exp ON f.Due_Time_FK = t_exp.Time_PK
    WHERE f.Due_Time_FK > 0
    
    UNION ALL
    
    SELECT DISTINCT
        'RENTAL',
        rp.Tenant_Name,
        toString(f.Rental_Fact_PK),
        COALESCE(t_exp.Full_Date, toDate(concat(toString(intDiv(f.End_Time_FK, 10000)), '-', toString(intDiv(f.End_Time_FK % 10000, 100)), '-', toString(f.End_Time_FK % 100)))) as Expiry_Date,
        COALESCE(t_exp.Year, toUInt16(intDiv(f.End_Time_FK, 10000))) as Expiry_Year,
        COALESCE(t_exp.Month, toUInt8(intDiv(f.End_Time_FK % 10000, 100))) as Expiry_Month,
        f.Days_Remaining_Validity,
        'ATIVO'
    FROM Fact_Rental_Contract_Expiry f
    JOIN Dim_Rental_Parties rp ON f.Rental_Parties_FK = rp.Rental_Parties_PK
    LEFT JOIN Dim_Time t_exp ON f.End_Time_FK = t_exp.Time_PK
    WHERE f.End_Time_FK > 0
    
    ORDER BY 4 ASC
    """
    
    result = client.query(query)
    df = pd.DataFrame(
        result.result_rows,
        columns=['Doc_Type', 'Company', 'Document_ID', 'Expiry_Date', 'Expiry_Year', 'Expiry_Month', 'Days_Remaining', 'Status']
    )
    
    # Apply filters
    if company_filter and company_filter != "All Companies":
        df = df[df['Company'].str.contains(company_filter, case=False, na=False)]
    
    if year_filter and year_filter != "All Years":
        df = df[df['Expiry_Year'] == int(year_filter)]
    
    if month_filter and month_filter != "All Months":
        df = df[df['Expiry_Month'] == int(month_filter)]
    
    return df

@st.cache_data(ttl=60)
def get_available_years():
    """Get available years from data"""
    query = """
    SELECT DISTINCT t.Year
    FROM Dim_Time t
    WHERE t.Time_PK IN (
        SELECT Expiry_Time_FK FROM Fact_CNDT_Expiry
        UNION ALL SELECT Expiry_Time_FK FROM Fact_CND_RFB_Expiry
        UNION ALL SELECT Expiry_Time_FK FROM Fact_CRF_FGTS_Expiry
        UNION ALL SELECT Expiry_Time_FK FROM Fact_CREMESP_Expiry
    )
    ORDER BY Year DESC
    """
    result = client.query(query)
    return [row[0] for row in result.result_rows]

@st.cache_data(ttl=60)
def get_kpis():
    """Get main KPIs - includes all 6 document types"""
    total = client.query("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT toString(CNDT_Business_FK), toString(CNDT_Metadata_FK) FROM Fact_CNDT_Expiry WHERE Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(CND_RFB_Business_FK), toString(CND_RFB_Metadata_FK) FROM Fact_CND_RFB_Expiry WHERE Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Business_FK), toString(Certificate_Metadata_FK) FROM Fact_CRF_FGTS_Expiry WHERE Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Establishment_FK), toString(Professional_FK) FROM Fact_CREMESP_Expiry WHERE Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Party_FK), NFTS_Document_ID FROM Fact_NFTS_Expiry WHERE Due_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Rental_Parties_FK), toString(Rental_Fact_PK) FROM Fact_Rental_Contract_Expiry WHERE End_Time_FK > 0
        )
    """).result_rows[0][0]
    
    expired = client.query("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT toString(CNDT_Business_FK), toString(CNDT_Metadata_FK) FROM Fact_CNDT_Expiry WHERE Days_Remaining_Validity < 0 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(CND_RFB_Business_FK), toString(CND_RFB_Metadata_FK) FROM Fact_CND_RFB_Expiry WHERE Days_Remaining_Validity < 0 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Business_FK), toString(Certificate_Metadata_FK) FROM Fact_CRF_FGTS_Expiry WHERE Days_Remaining_Validity < 0 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Establishment_FK), toString(Professional_FK) FROM Fact_CREMESP_Expiry WHERE Days_Remaining_Validity < 0 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Party_FK), NFTS_Document_ID FROM Fact_NFTS_Expiry WHERE Days_Remaining_Validity < 0 AND Due_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Rental_Parties_FK), toString(Rental_Fact_PK) FROM Fact_Rental_Contract_Expiry WHERE Days_Remaining_Validity < 0 AND End_Time_FK > 0
        )
    """).result_rows[0][0]
    
    critical = client.query("""
        SELECT COUNT(*) FROM (
            SELECT DISTINCT toString(CNDT_Business_FK), toString(CNDT_Metadata_FK) FROM Fact_CNDT_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(CND_RFB_Business_FK), toString(CND_RFB_Metadata_FK) FROM Fact_CND_RFB_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Business_FK), toString(Certificate_Metadata_FK) FROM Fact_CRF_FGTS_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Establishment_FK), toString(Professional_FK) FROM Fact_CREMESP_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30 AND Expiry_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Party_FK), NFTS_Document_ID FROM Fact_NFTS_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30 AND Due_Time_FK > 0
            UNION ALL SELECT DISTINCT toString(Rental_Parties_FK), toString(Rental_Fact_PK) FROM Fact_Rental_Contract_Expiry WHERE Days_Remaining_Validity BETWEEN 0 AND 30 AND End_Time_FK > 0
        )
    """).result_rows[0][0]
    
    valid = total - expired - critical
    
    return {
        'total': total,
        'expired': expired,
        'critical': critical,
        'valid': valid
    }

def get_status_class(days):
    if days < 0:
        return "expired"
    elif days <= 30:
        return "critical"
    return "ok"

def get_status_label(days):
    if days < 0:
        return "EXPIRED"
    elif days <= 30:
        return "CRITICAL"
    return "VALID"

# ============================================================================
# HEADER
# ============================================================================
st.markdown('''
<div class="main-header">
    <div class="logo-container">
        <span class="logo-text">NEXUS</span>
        <div class="logo-divider"></div>
        <span class="logo-subtitle">Document Timeline</span>
    </div>
    <div class="connection-indicator">
        <div class="connection-dot"></div>
        <span>ClickHouse Connected</span>
    </div>
</div>
''', unsafe_allow_html=True)

# ============================================================================
# KPI CARDS
# ============================================================================
kpis = get_kpis()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f'''
    <div class="metric-card">
        <p class="metric-label">Total Documents
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">Total Documents</span><br>
                    Total number of tracked documents across all types: CNDT, CND RFB, CRF FGTS, CREMESP, NFTS and Rental Contracts.
                </span>
            </span>
        </p>
        <p class="metric-value" style="color: #111827;">{kpis['total']}</p>
    </div>
    ''', unsafe_allow_html=True)

with col2:
    st.markdown(f'''
    <div class="metric-card danger">
        <p class="metric-label">Expired
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">Expired Documents</span><br>
                    Documents with negative remaining days. These require immediate attention: certificates need renewal, invoices are overdue, or contracts have ended.
                </span>
            </span>
        </p>
        <p class="metric-value" style="color: #ef4444;">{kpis['expired']}</p>
    </div>
    ''', unsafe_allow_html=True)

with col3:
    st.markdown(f'''
    <div class="metric-card warning">
        <p class="metric-label">Critical (30 days)
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">Critical Documents</span><br>
                    Documents expiring within 30 days. Action recommended: start renewal process for certificates, schedule payments for invoices, or negotiate contract extensions.
                </span>
            </span>
        </p>
        <p class="metric-value" style="color: #ed6e18;">{kpis['critical']}</p>
    </div>
    ''', unsafe_allow_html=True)

with col4:
    st.markdown(f'''
    <div class="metric-card success">
        <p class="metric-label">Valid
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">Valid Documents</span><br>
                    Documents with more than 30 days until expiration. These are in good standing and don't require immediate action.
                </span>
            </span>
        </p>
        <p class="metric-value" style="color: #10b981;">{kpis['valid']}</p>
    </div>
    ''', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# FILTERS
# ============================================================================
col_filter1, col_filter2, col_filter3, col_filter4 = st.columns([3, 1.5, 1.5, 1])

with col_filter1:
    companies = ["All Companies"] + get_all_companies()
    selected_company = st.selectbox(
        "🏢 Filter by Company",
        companies,
        index=0,
        label_visibility="collapsed",
        placeholder="Select a company..."
    )

with col_filter2:
    years = ["All Years"] + [str(y) for y in get_available_years()]
    selected_year = st.selectbox(
        "📅 Year",
        years,
        index=0,
        label_visibility="collapsed"
    )

with col_filter3:
    months = ["All Months"] + [str(m) for m in range(1, 13)]
    month_names = {
        "All Months": "All Months",
        "1": "Jan", "2": "Feb", "3": "Mar", "4": "Apr",
        "5": "May", "6": "Jun", "7": "Jul", "8": "Aug",
        "9": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"
    }
    selected_month = st.selectbox(
        "📆 Month",
        months,
        index=0,
        label_visibility="collapsed",
        format_func=lambda x: month_names.get(x, x)
    )

with col_filter4:
    if st.button("Refresh", use_container_width=True):
        st.cache_data.clear()
        st.experimental_rerun()

# ============================================================================
# GET FILTERED DATA
# ============================================================================
df_timeline = get_timeline_data(
    company_filter=selected_company if selected_company != "All Companies" else None,
    month_filter=selected_month if selected_month != "All Months" else None,
    year_filter=selected_year if selected_year != "All Years" else None
)

# ============================================================================
# TIMELINE CHART
# ============================================================================
st.markdown('''<p class="section-header">Document Expiry Timeline
    <span class="info-tooltip">i
        <span class="tooltip-text">
            <span class="tooltip-title">Timeline Chart</span><br>
            Each point represents a document. X-axis shows expiry date, Y-axis groups by document type.<br><br>
            <b>Colors:</b> 🔴 Expired | 🟡 Critical (&lt;30 days) | 🟢 Valid
        </span>
    </span>
</p>''', unsafe_allow_html=True)

if not df_timeline.empty:
    # Prepare data for timeline
    df_timeline['Status_Label'] = df_timeline['Days_Remaining'].apply(get_status_label)
    df_timeline['Expiry_Date'] = pd.to_datetime(df_timeline['Expiry_Date'])
    
    # Create scatter timeline chart (each document as a point)
    fig = go.Figure()
    
    colors = {'EXPIRED': '#ef4444', 'CRITICAL': '#ed6e18', 'VALID': '#10b981'}
    
    for status in ['EXPIRED', 'CRITICAL', 'VALID']:
        df_status = df_timeline[df_timeline['Status_Label'] == status]
        if not df_status.empty:
            fig.add_trace(go.Scatter(
                x=df_status['Expiry_Date'],
                y=df_status['Doc_Type'],
                mode='markers',
                name=status,
                marker=dict(
                      color=colors[status],
                    size=12,
                    symbol='circle',
                    line=dict(width=1, color='rgba(255,255,255,0.3)')
                ),
                hovertemplate=(
                    f'<b>{status}</b><br>'
                    'Company: %{customdata[0]}<br>'
                    'Document: %{customdata[1]}<br>'
                    'Expiry: %{x|%Y-%m-%d}<br>'
                    'Days: %{customdata[2]}<extra></extra>'
                ),
                customdata=df_status[['Company', 'Document_ID', 'Days_Remaining']].values
            ))
    
    fig.update_layout(
        height=350,
        paper_bgcolor='#ffffff',
        plot_bgcolor='#ffffff',
        font=dict(color='#111827'),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1,
            font=dict(size=11, color='#111827')
        ),
        xaxis=dict(
            title='',
            showgrid=True,
            gridcolor='rgba(43,50,121,0.1)',
            tickformat='%b %Y',
            tickfont=dict(size=10, color='#111827')
        ),
        yaxis=dict(
            title='',
            showgrid=False,
            tickfont=dict(size=11, color='#111827'),
            categoryorder='array',
            categoryarray=['RENTAL', 'NFTS', 'CREMESP', 'CRF_FGTS', 'CND_RFB', 'CNDT']
        ),
        margin=dict(l=80, r=20, t=40, b=40),
        hovermode='closest'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # DOCUMENT TYPE LEGEND WITH INFO TOOLTIPS
    # ========================================================================
    st.markdown('''
    <div style="display: flex; flex-wrap: wrap; gap: 20px; padding: 14px 20px; background: #ffffff; border-radius: 10px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.12); border: 1px solid #e5e7eb;">
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 12px; height: 12px; background: #10b981; border-radius: 50%; box-shadow: 0 0 0 2px rgba(16,185,129,0.2);"></span>
            <span style="color: #1f2937; font-size: 13px; font-weight: 600;">CNDT</span>
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">CNDT - Certidão Negativa de Débitos Trabalhistas</span><br>
                    <b>Expiry Date:</b> Certificate validity end date<br><br>
                    This document proves the company has no labor debts. Typically valid for 180 days. Must be renewed before expiration to participate in bids and contracts.
                </span>
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 12px; height: 12px; background: #ed6e18; border-radius: 50%; box-shadow: 0 0 0 2px rgba(237,110,24,0.2);"></span>
            <span style="color: #1f2937; font-size: 13px; font-weight: 600;">CND_RFB</span>
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">CND RFB - Certidão Negativa de Débitos Federais</span><br>
                    <b>Expiry Date:</b> Certificate validity end date<br><br>
                    Federal tax clearance certificate from Receita Federal. Valid for 180 days. Required for government contracts and certain financial operations.
                </span>
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 12px; height: 12px; background: #2b3279; border-radius: 50%; box-shadow: 0 0 0 2px rgba(43,50,121,0.2);"></span>
            <span style="color: #1f2937; font-size: 13px; font-weight: 600;">CRF_FGTS</span>
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">CRF FGTS - Certificado de Regularidade do FGTS</span><br>
                    <b>Expiry Date:</b> Certificate validity end date<br><br>
                    Proves compliance with FGTS (employee severance fund) obligations. Valid for only 30 days. Frequent renewal required.
                </span>
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 12px; height: 12px; background: #8b5cf6; border-radius: 50%; box-shadow: 0 0 0 2px rgba(139,92,246,0.2);"></span>
            <span style="color: #1f2937; font-size: 13px; font-weight: 600;">CREMESP</span>
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">CREMESP - Conselho Regional de Medicina</span><br>
                    <b>Expiry Date:</b> Annual registration renewal date<br><br>
                    Medical professional registration with São Paulo Medical Council. Must be renewed annually to maintain active status.
                </span>
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 12px; height: 12px; background: #ec4899; border-radius: 50%; box-shadow: 0 0 0 2px rgba(236,72,153,0.2);"></span>
            <span style="color: #1f2937; font-size: 13px; font-weight: 600;">NFTS</span>
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">NFTS - Nota Fiscal de Serviços Tomados</span><br>
                    <b>Expiry Date:</b> Payment due date<br><br>
                    Service invoice received from suppliers. The date shown is the <b>payment deadline</b>. Negative days mean the invoice is overdue.
                </span>
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 12px; height: 12px; background: #06b6d4; border-radius: 50%; box-shadow: 0 0 0 2px rgba(6,182,212,0.2);"></span>
            <span style="color: #1f2937; font-size: 13px; font-weight: 600;">RENTAL</span>
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">RENTAL - Contrato de Aluguel</span><br>
                    <b>Expiry Date:</b> Contract end date<br><br>
                    Rental/lease contract for properties. The date shown is when the <b>contract ends</b>. Plan renewals or relocations before this date.
                </span>
            </span>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # ========================================================================
    # DOCUMENT TYPE BREAKDOWN (FULL WIDTH) + STATUS PIE (SIDE)
    # ========================================================================
    col_chart1, col_chart2 = st.columns([3, 1])
    
    with col_chart1:
        st.markdown('''<p class="section-header">By Document Type
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">Document Types</span><br>
                    <b>CNDT:</b> Labor Debt Certificate<br>
                    <b>CND RFB:</b> Federal Tax Certificate<br>
                    <b>CRF FGTS:</b> FGTS Regularity Certificate<br>
                    <b>CREMESP:</b> Medical Council Registration<br>
                    <b>NFTS:</b> Service Invoice (due date)<br>
                    <b>RENTAL:</b> Rental Contract (end date)
                </span>
            </span>
        </p>''', unsafe_allow_html=True)
        
        type_counts = df_timeline['Doc_Type'].value_counts().reset_index()
        type_counts.columns = ['Type', 'Count']
        
        type_colors = {
            'CRF_FGTS': '#2b3279',
            'CNDT': '#10b981',
            'CND_RFB': '#ed6e18',
            'CREMESP': '#8b5cf6',
            'NFTS': '#ec4899',
            'RENTAL': '#06b6d4'
        }
        colors = [type_colors.get(t, '#6b7280') for t in type_counts['Type']]
        
        fig = go.Figure(data=[
            go.Bar(
                x=type_counts['Type'],
                y=type_counts['Count'],
                marker_color=colors,
                text=type_counts['Count'],
                textposition='outside',
                textfont=dict(size=14, color='#111827'),
                hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
            )
        ])
        fig.update_layout(
            height=350,
            paper_bgcolor='#ffffff',
            plot_bgcolor='#ffffff',
            font=dict(color='#111827'),
            showlegend=False,
            xaxis=dict(title='', showgrid=False, tickfont=dict(size=12, color='#111827')),
            yaxis=dict(title='', showgrid=True, gridcolor='rgba(43,50,121,0.1)'),
            margin=dict(l=40, r=20, t=30, b=50)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col_chart2:
        st.markdown('''<p class="section-header">Status
            <span class="info-tooltip">i
                <span class="tooltip-text">
                    <span class="tooltip-title">Status Distribution</span><br>
                    <b>EXPIRED:</b> Days remaining &lt; 0<br>
                    <b>CRITICAL:</b> 0-30 days remaining<br>
                    <b>VALID:</b> &gt;30 days remaining<br><br>
                    The pie chart shows the proportion of documents in each status category.
                </span>
            </span>
        </p>''', unsafe_allow_html=True)
        
        status_counts = df_timeline['Status_Label'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        
        status_colors = {'EXPIRED': '#ef4444', 'CRITICAL': '#ed6e18', 'VALID': '#10b981'}
        
        fig = go.Figure(data=[
            go.Pie(
                labels=status_counts['Status'],
                values=status_counts['Count'],
                hole=0.5,
                marker_colors=[status_colors.get(s, '#6b7280') for s in status_counts['Status']],
                textinfo='percent',
                textfont=dict(size=10, color='white'),
                hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>'
            )
        ])
        fig.update_layout(
            height=350,
            paper_bgcolor='#ffffff',
            plot_bgcolor='#ffffff',
            font=dict(color='#111827'),
            showlegend=True,
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=-0.15,
                xanchor='center',
                x=0.5,
                font=dict(size=10, color='#111827')
            ),
            margin=dict(l=10, r=10, t=30, b=50)
        )
        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No documents found for the selected filters.")

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("<br>", unsafe_allow_html=True)
st.divider()
st.markdown(f'''
<p style="color: #374151; font-size: 0.8rem; text-align: center;">
    NEXUS Dashboard v2 | Connected to db_Nexus_3 | Last update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
</p>
''', unsafe_allow_html=True)
