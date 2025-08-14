\
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Ambas Marcam - Filtro de Jogos", page_icon="⚽", layout="wide")

st.title("⚽ Ambas Marcam — Finder")
st.caption("Site simples que aplica as métricas do BTTS (Ambas Marcam) aos jogos do seu dataset (Google Sheets ou CSV).")

with st.sidebar:
    st.header("⚙️ Configurações")
    data_url = st.text_input(
        "URL do CSV (Google Sheets publicado ou CSV na web)",
        value=st.session_state.get("data_url", ""),
        help=(
            "Dica: no Google Sheets use: Arquivo → Compartilhar → Publicar na Web → CSV; "
            "ou compartilhe e troque '/edit' por '/export?format=csv'."
        ),
        placeholder="Cole aqui a URL .csv dos seus jogos"
    )
    uploaded_file = st.file_uploader("ou envie um CSV", type=["csv"])

    st.markdown("---")
    st.subheader("Parâmetros da Métrica")
    btts_min = st.slider("BTTS% mínimo de cada time", 40, 90, 60, step=1)
    media_threshold = st.slider("Média mínima (1) e (2)", 1.0, 2.5, 1.45, step=0.05,
                                help="Ambas as médias calculadas precisam ser ≥ este valor.")
    pl_min = st.number_input("PL1 + PL2 mínimo (opcional)", min_value=0, value=0,
                             help="Deixe 0 para ignorar.")
    st.markdown("---")
    default_date_filter = st.checkbox("Filtrar por data de hoje (se a coluna existir)", value=False)

# Helper to load data
@st.cache_data(show_spinner=True)
def load_data(url: str, file_buffer):
    if file_buffer is not None:
        df = pd.read_csv(file_buffer)
        return df
    if url:
        df = pd.read_csv(url)
        return df
    # fallback: sample data
    df = pd.read_csv("sample_data.csv")
    return df

df = load_data(data_url, uploaded_file)

# Normalize columns
rename_map = {
    'home':'mandante','away':'visitante','league':'liga','date':'data',
    'btts_home':'btts_mand','btts_away':'btts_vis',
    'g_for_home':'gm_casa','g_against_home':'gs_casa',
    'g_for_away':'gm_fora','g_against_away':'gs_fora',
    'pl1':'pl1','pl2':'pl2','odds_btts_yes':'odd_btts'
}
for k,v in rename_map.items():
    if k in df.columns and v not in df.columns:
        df[v] = df[k]

required_cols = ['mandante','visitante','btts_mand','btts_vis','gm_casa','gs_casa','gm_fora','gs_fora']
missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.error(f"Colunas faltando no dataset: {missing}. Veja o README para o formato esperado.")
    st.stop()

# Ensure numeric
for col in ['btts_mand','btts_vis','gm_casa','gs_casa','gm_fora','gs_fora','pl1','pl2','odd_btts']:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Metrics
df['media_1'] = (df['gm_casa'] + df['gs_fora']) / 2.0
df['media_2'] = (df['gm_fora'] + df['gs_casa']) / 2.0
df['BTTS_OK'] = (df['btts_mand'] >= btts_min) & (df['btts_vis'] >= btts_min)
df['MEDIA_OK'] = (df['media_1'] >= media_threshold) & (df['media_2'] >= media_threshold)
if 'pl1' in df.columns and 'pl2' in df.columns and pl_min > 0:
    df['PL_OK'] = (df['pl1'].fillna(0) + df['pl2'].fillna(0)) >= pl_min
else:
    df['PL_OK'] = True

df['PASSA'] = df['BTTS_OK'] & df['MEDIA_OK'] & df['PL_OK']

# Optional date filter
if default_date_filter and 'data' in df.columns:
    try:
        df['data'] = pd.to_datetime(df['data']).dt.date
        today = pd.Timestamp.today().date()
        df = df[df['data'] == today]
    except Exception:
        pass

# UI filters
cols = st.columns([2,2,2,2,2])
with cols[0]:
    liga_sel = st.multiselect("Ligas", sorted(df['liga'].dropna().unique().tolist()) if 'liga' in df.columns else [], default=[])
with cols[1]:
    min_odd = st.number_input("Odd mínima BTTS (se houver)", value=1.0, step=0.1)
with cols[2]:
    so_passa = st.checkbox("Mostrar só jogos que passam", value=True)

df_show = df.copy()
if liga_sel and 'liga' in df_show.columns:
    df_show = df_show[df_show['liga'].isin(liga_sel)]
if 'odd_btts' in df_show.columns and min_odd > 1.0:
    df_show = df_show[df_show['odd_btts'] >= min_odd]
if so_passa:
    df_show = df_show[df_show['PASSA']]

st.subheader("Resultados")
st.write(f"Jogos que passam: **{df_show.shape[0]}** de {df.shape[0]} analisados.")

show_cols = ['liga','data','mandante','visitante','btts_mand','btts_vis','gm_casa','gs_fora','gm_fora','gs_casa','media_1','media_2','odd_btts','pl1','pl2','PASSA']
show_cols = [c for c in show_cols if c in df_show.columns]
st.dataframe(df_show[show_cols], use_container_width=True)

st.download_button(
    "Baixar CSV filtrado",
    df_show.to_csv(index=False).encode("utf-8"),
    file_name="ambas_filtrado.csv",
    mime="text/csv"
)

st.markdown("""
**Legenda das métricas**
- `BTTS_OK`: ambos os times com BTTS% ≥ parâmetro
- `media_1 = (gols marcados em casa do mandante + gols sofridos fora do visitante) / 2`
- `media_2 = (gols marcados fora do visitante + gols sofridos em casa do mandante) / 2`
- `MEDIA_OK`: ambas as médias ≥ parâmetro
- `PL_OK`: (PL1 + PL2) ≥ mínimo (se informado)
""")
