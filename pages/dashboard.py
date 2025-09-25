import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_loader import load_data
from utils import calculate_batting_stats, calculate_bowling_stats, get_team_win_loss
from common_components import apply_filters, create_metric_cards, create_top_performers_charts

# Load data
df = load_data()

# Check if data is empty
if df.empty:
    st.error("No data available. Please check the data file.")
    st.stop()

# Apply filters
filtered_df = apply_filters(df)

st.title("🏏 IPL Analysis Dashboard")

# Key metrics with enhanced styling
st.subheader("📊 Key Metrics")
create_metric_cards(filtered_df, df)

# Top performers with enhanced charts
st.subheader("🏆 Top Performers")
create_top_performers_charts(filtered_df)

# Season-wise analysis
st.subheader("📈 Season-wise Analysis")

col1, col2 = st.columns(2)

with col1:
    with st.container():
        st.markdown("**Match Count by Season**")
        season_counts = df.groupby('year')['match_id'].nunique().reset_index()
        season_counts = season_counts.sort_values('year')  # Ensure proper chronological order
        fig = px.line(
            season_counts,
            x='year',
            y='match_id',
            markers=True,
            title=None
        )
        fig.update_layout(height=300, xaxis_title="Year", yaxis_title="Matches")
        st.plotly_chart(fig, config={'displayModeBar': False})

with col2:
    with st.container():
        st.markdown("**Average Runs per Season**")
        season_runs = df.groupby('year')['runs_total'].mean().reset_index()
        season_runs = season_runs.sort_values('year')  # Ensure proper chronological order
        fig = px.line(
            season_runs,
            x='year',
            y='runs_total',
            markers=True,
            title=None
        )
        fig.update_layout(height=300, xaxis_title="Year", yaxis_title="Average Runs")
        st.plotly_chart(fig, config={'displayModeBar': False})

# Recent matches summary
st.subheader("🕐 Recent Activity")
recent_matches = df.sort_values('date', ascending=False).drop_duplicates('match_id').head(5)
recent_matches = recent_matches[['date', 'batting_team', 'bowling_team', 'match_won_by', 'venue']]

col1, col2 = st.columns([3, 1])
with col1:
    if not recent_matches.empty:
        st.dataframe(
            recent_matches,
            column_config={
                "date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
                "batting_team": "Batting Team",
                "bowling_team": "Bowling Team",
                "match_won_by": "Winner",
                "venue": "Venue"
            },
            hide_index=True
        )
    else:
        st.info("No recent matches available to display.")

with col2:
    # Export functionality
    st.markdown("### 📥 Export Data")

    if st.button("📊 Export Dashboard Data"):
        # Create summary data for export
        summary_data = {
            'Metric': ['Total Matches', 'Active Teams', 'Avg Runs/Match', 'Total Wickets'],
            'Value': [
                filtered_df['match_id'].nunique(),
                filtered_df['batting_team'].nunique(),
                f"{filtered_df['runs_total'].mean():.1f}",
                filtered_df['is_wicket'].sum()
            ]
        }

        summary_df = pd.DataFrame(summary_data)
        csv = summary_df.to_csv(index=False)
        st.download_button(
            label="📄 Download CSV",
            data=csv,
            file_name="dashboard_summary.csv",
            mime="text/csv"
        )

    if st.button("🏆 Export Top Performers"):
        top_batsmen = filtered_df.groupby('batter')['runs_batter'].sum().sort_values(ascending=False).head(10)
        top_bowlers = filtered_df.groupby('bowler')['bowler_wicket'].sum().sort_values(ascending=False).head(10)

        # Create Excel file with multiple sheets
        export_file = "top_performers.xlsx"
        with pd.ExcelWriter(export_file, engine='openpyxl') as writer:
            top_batsmen.to_frame('Runs').to_excel(writer, sheet_name='Top Batsmen')
            top_bowlers.to_frame('Wickets').to_excel(writer, sheet_name='Top Bowlers')

        with open(export_file, 'rb') as f:
            st.download_button(
                label="📊 Download Excel",
                data=f,
                file_name=export_file,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
