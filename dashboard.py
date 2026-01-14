import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Set page config
st.set_page_config(page_title="NBA Analytics Dashboard", layout="wide", page_icon="🏀")

# Custom CSS for premium look
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1a1c24;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #30363d;
    }
    h1, h2, h3 {
        color: #ffffff;
    }
    </style>
    """, unsafe_allow_html=True)

TEAM_DATA_FILE = "nba_all_stats.csv"
PLAYER_DATA_FILE = "nba_player_all_stats.csv"

@st.cache_data(ttl=60)
def load_team_data():
    if not os.path.exists(TEAM_DATA_FILE):
        return pd.DataFrame()
    df = pd.read_csv(TEAM_DATA_FILE)
    if df.empty: return df
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
    if 'GameId' in df.columns and 'Points' in df.columns and 'TeamAbbr' in df.columns:
        scores = df[['GameId', 'TeamAbbr', 'Points']].copy()
        scores.columns = ['GameId', 'Opponent', 'PointsAllowed']
        df = pd.merge(df, scores, on=['GameId', 'Opponent'], how='left')
    return df

@st.cache_data(ttl=60)
def load_player_data():
    if not os.path.exists(PLAYER_DATA_FILE):
        return pd.DataFrame()
    df = pd.read_csv(PLAYER_DATA_FILE)
    if df.empty: return df
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
    return df

def render_team_analytics(df):
    if df.empty:
        st.warning("⚠️ Nessun dato team trovato.")
        return

    st.sidebar.header("Filtri Team")
    seasons = sorted(df['Season'].unique(), reverse=True)
    selected_season = st.sidebar.selectbox("Stagione (Team)", seasons, key="team_season")
    
    season_types = df['SeasonType'].dropna().unique()
    selected_type = st.sidebar.multiselect("Tipo Stagione (Team)", season_types, default=season_types, key="team_type")
    
    teams = sorted(df['TeamAbbr'].unique())
    selected_team = st.sidebar.selectbox("Squadra (Team)", teams, key="team_abbr")

    filtered_df = df[
        (df['Season'] == selected_season) & 
        (df['SeasonType'].isin(selected_type)) & 
        (df['TeamAbbr'] == selected_team)
    ].sort_values('Date')

    if not filtered_df.empty and 'PointsAllowed' in filtered_df.columns:
        initial_count = len(filtered_df)
        filtered_df = filtered_df.dropna(subset=['PointsAllowed'])
        if len(filtered_df) < initial_count:
            st.warning(f"⚠️ Nota: {initial_count - len(filtered_df)} partite non ancora visualizzate (dati avversario in caricamento).")

    if filtered_df.empty:
        st.info("Nessun dato completo disponibile per i filtri selezionati.")
        return

    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    avg_pts = filtered_df['Points'].mean()
    avg_allowed = filtered_df['PointsAllowed'].mean()
    wins = (filtered_df['Points'] > filtered_df['PointsAllowed']).sum()
    win_pct = (wins / len(filtered_df)) * 100
    col1.metric("Partite", len(filtered_df))
    col2.metric("Media Punti", f"{avg_pts:.1f}")
    col3.metric("Punti Subiti", f"{avg_allowed:.1f}")
    col4.metric("% Vittorie", f"{win_pct:.1f}%")

    # Trend Chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=filtered_df['Date'], y=filtered_df['Points'], name='Segnati', line=dict(color='#00d1ff')))
    fig.add_trace(go.Scatter(x=filtered_df['Date'], y=filtered_df['PointsAllowed'], name='Subiti', line=dict(color='#ff4b4b', dash='dot')))
    fig.update_layout(template="plotly_dark", title=f"Andamento Punti - {selected_team}")
    st.plotly_chart(fig, use_container_width=True)

    # Table
    st.dataframe(filtered_df.sort_values('Date', ascending=False), use_container_width=True)

def render_player_analytics(df):
    if df.empty:
        st.warning("⚠️ Nessun dato giocatore trovato. Lo scraper è in esecuzione...")
        return

    st.sidebar.header("Filtri Giocatore")
    seasons = sorted(df['Season'].unique(), reverse=True)
    selected_season = st.sidebar.selectbox("Stagione (Player)", seasons, key="player_season")
    
    teams = sorted(df[df['Season'] == selected_season]['TeamAbbr'].unique())
    selected_team = st.sidebar.selectbox("Squadra (Player)", teams, key="player_team")
    
    players = sorted(df[(df['Season'] == selected_season) & (df['TeamAbbr'] == selected_team)]['Name'].unique())
    selected_player = st.sidebar.selectbox("Giocatore", players, key="player_name")

    filtered_df = df[
        (df['Season'] == selected_season) & 
        (df['TeamAbbr'] == selected_team) & 
        (df['Name'] == selected_player)
    ].sort_values('Date')

    if filtered_df.empty:
        st.info("Nessun dato disponibile per il giocatore selezionato.")
        return

    # Player Metrics
    p_col1, p_col2, p_col3, p_col4 = st.columns(4)
    avg_pts = filtered_df['Points'].mean()
    total_games = len(filtered_df)
    
    # Advanced stats check
    avg_ts = 0
    if 'TsPct' in filtered_df.columns:
        avg_ts = filtered_df['TsPct'].mean() * 100

    p_col1.metric("Partite", total_games)
    p_col1.metric("Punti Media", f"{avg_pts:.1f}")
    p_col2.metric("True Shooting %", f"{avg_ts:.1f}%")
    
    if 'OffRtg' in filtered_df.columns:
        p_col3.metric("OffRtg", f"{filtered_df['OffRtg'].mean():.1f}")
    if 'DefRtg' in filtered_df.columns:
        p_col4.metric("DefRtg", f"{filtered_df['DefRtg'].mean():.1f}")

    # Player Trends
    st.subheader(f"Performance: {selected_player}")
    fig_p = px.line(filtered_df, x='Date', y='Points', title="Punti per partita", color_discrete_sequence=['#00d1ff'])
    fig_p.update_layout(template="plotly_dark")
    st.plotly_chart(fig_p, use_container_width=True)

    # shooting Breakdown
    accuracy_map = {
        'AtRimAccuracy': 'Al Ferro',
        'ShortMidRangeAccuracy': 'Mid-Range Corto',
        'LongMidRangeAccuracy': 'Mid-Range Lungo',
        'Arc3Accuracy': 'Tripla Frontale',
        'Corner3Accuracy': 'Tripla Angolo'
    }
    
    available_zones = [c for c in accuracy_map.keys() if c in filtered_df.columns]
    if available_zones:
        st.subheader("Accuratezza al Tiro per Zona")
        shooting_data = filtered_df[available_zones].mean().reset_index()
        shooting_data.columns = ['ID', 'Accuratezza']
        shooting_data['Zona'] = shooting_data['ID'].map(accuracy_map)
        shooting_data['Accuratezza'] = shooting_data['Accuratezza'] * 100
        
        fig_shoot = px.bar(shooting_data, x='Zona', y='Accuratezza', 
                           color='Accuratezza', text_auto='.1f',
                           color_continuous_scale='Blues', template="plotly_dark",
                           labels={'Accuratezza': 'Accuratezza (%)'})
        fig_shoot.update_layout(yaxis_range=[0, 100])
        st.plotly_chart(fig_shoot, use_container_width=True)

    st.dataframe(filtered_df.sort_values('Date', ascending=False), use_container_width=True)

def main():
    st.title("🏀 NBA Analytics Professional Dashboard")
    
    st.info("ℹ️ **Nota**: Gli scraper continuano a scaricare dati in tempo reale. I dati storici (2015-2026) verranno popolati progressivamente.")

    tab_team, tab_player = st.tabs(["📊 Team Analytics", "👤 Player Analytics"])

    with tab_team:
        team_df = load_team_data()
        render_team_analytics(team_df)
        
    with tab_player:
        player_df = load_player_data()
        render_player_analytics(player_df)

if __name__ == "__main__":
    main()
