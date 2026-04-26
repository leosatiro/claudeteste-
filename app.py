import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import date, datetime

st.set_page_config(
    page_title="Dashboard de Ações 2025",
    page_icon="📈",
    layout="wide"
)

TICKERS = {
    "PETR4": "PETR4.SA",
    "ITUB4": "ITUB4.SA",
    "VALE3": "VALE3.SA",
}

CORES = {
    "PETR4": "#1f77b4",
    "ITUB4": "#ff7f0e",
    "VALE3": "#2ca02c",
}

NOMES = {
    "PETR4": "Petrobras",
    "ITUB4": "Itaú Unibanco",
    "VALE3": "Vale",
}

DATA_MIN = date(2025, 1, 2)
DATA_MAX = min(date.today(), date(2025, 12, 31))


@st.cache_data(ttl=3600)
def carregar_dados(start: date, end: date) -> pd.DataFrame:
    frames = {}
    for nome, ticker_sa in TICKERS.items():
        raw = yf.download(ticker_sa, start=start, end=end, auto_adjust=True, progress=False)
        frames[nome] = raw["Close"].squeeze()
    df = pd.DataFrame(frames)
    df.index = pd.to_datetime(df.index).date
    return df.dropna()


def calcular_retorno(df: pd.DataFrame) -> pd.DataFrame:
    primeiro = df.iloc[0]
    return ((df / primeiro) - 1) * 100


def card_delta(ticker: str, df: pd.DataFrame):
    preco_atual = df[ticker].iloc[-1]
    retorno = ((df[ticker].iloc[-1] / df[ticker].iloc[0]) - 1) * 100
    sinal = "+" if retorno >= 0 else ""
    cor = "normal" if retorno >= 0 else "inverse"
    st.metric(
        label=f"{ticker} — {NOMES[ticker]}",
        value=f"R$ {preco_atual:.2f}",
        delta=f"{sinal}{retorno:.2f}% desde jan/2025",
        delta_color=cor,
    )


# --- Sidebar ---
st.sidebar.title("Filtros")
st.sidebar.markdown("**Período de análise (2025)**")
data_inicio = st.sidebar.date_input("Data inicial", value=DATA_MIN, min_value=DATA_MIN, max_value=DATA_MAX, format="DD/MM/YYYY")
data_fim = st.sidebar.date_input("Data final", value=DATA_MAX, min_value=DATA_MIN, max_value=DATA_MAX, format="DD/MM/YYYY")

if data_inicio >= data_fim:
    st.sidebar.error("A data inicial deve ser anterior à data final.")
    st.stop()

# --- Carregamento ---
st.title("📈 Dashboard de Ações — 2025")
st.caption(f"Dados de {data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')} · Fonte: Yahoo Finance")

with st.spinner("Carregando cotações..."):
    df = carregar_dados(data_inicio, data_fim)

if df.empty:
    st.error("Nenhum dado encontrado para o período selecionado.")
    st.stop()

# --- Cards de resumo ---
st.subheader("Resumo")
col1, col2, col3 = st.columns(3)
with col1:
    card_delta("PETR4", df)
with col2:
    card_delta("ITUB4", df)
with col3:
    card_delta("VALE3", df)

st.divider()

# índice como DatetimeIndex para formatação correta no Plotly
x_datas = pd.to_datetime(df.index)

# --- Gráfico comparativo de preços ---
st.subheader("Cotações — Preço de Fechamento (R$)")
fig_preco = go.Figure()
for ticker in TICKERS:
    fig_preco.add_trace(go.Scatter(
        x=x_datas,
        y=df[ticker],
        name=f"{ticker} ({NOMES[ticker]})",
        line=dict(color=CORES[ticker], width=2),
        hovertemplate=f"<b>{ticker}</b><br>Data: %{{x|%d/%m/%Y}}<br>Preço: R$ %{{y:.2f}}<extra></extra>",
    ))
fig_preco.update_layout(
    xaxis_title="Data",
    yaxis_title="Preço (R$)",
    xaxis=dict(tickformat="%d/%m/%Y"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    hovermode="x unified",
    height=420,
    margin=dict(t=20, b=20),
)
st.plotly_chart(fig_preco, use_container_width=True)

st.divider()

# --- Gráfico de retorno percentual acumulado ---
st.subheader("Retorno Percentual Acumulado (%)")
df_retorno = calcular_retorno(df)
fig_retorno = go.Figure()
fig_retorno.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
for ticker in TICKERS:
    fig_retorno.add_trace(go.Scatter(
        x=x_datas,
        y=df_retorno[ticker],
        name=f"{ticker} ({NOMES[ticker]})",
        line=dict(color=CORES[ticker], width=2),
        hovertemplate=f"<b>{ticker}</b><br>Data: %{{x|%d/%m/%Y}}<br>Retorno: %{{y:.2f}}%<extra></extra>",
    ))
fig_retorno.update_layout(
    xaxis_title="Data",
    yaxis_title="Retorno acumulado (%)",
    xaxis=dict(tickformat="%d/%m/%Y"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    hovermode="x unified",
    height=420,
    margin=dict(t=20, b=20),
)
st.plotly_chart(fig_retorno, use_container_width=True)

st.divider()

# --- Tabela de cotações ---
st.subheader("Tabela de Cotações")

df_tabela = df.copy()
for ticker in TICKERS:
    df_tabela[f"{ticker}_var%"] = df_tabela[ticker].pct_change() * 100

df_tabela.index = pd.to_datetime(df_tabela.index).strftime("%d/%m/%Y")
df_tabela.index.name = "Data"
df_tabela = df_tabela.iloc[::-1]

col_config = {}
for ticker in TICKERS:
    col_config[ticker] = st.column_config.NumberColumn(
        label=f"{ticker} (R$)",
        format="R$ %.2f",
    )
    col_config[f"{ticker}_var%"] = st.column_config.NumberColumn(
        label=f"{ticker} Var%",
        format="%.2f%%",
    )

st.dataframe(df_tabela, column_config=col_config, use_container_width=True, height=400)

st.caption("Desenvolvido com Streamlit · Dados via Yahoo Finance (yfinance)")
