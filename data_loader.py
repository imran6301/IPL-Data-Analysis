import pandas as pd
from constants import TEAM_ALIASES
import streamlit as st
import numpy as np

@st.cache_data
def load_data(filepath="IPL.csv"):
    """Load and preprocess IPL data with validation"""
    try:
        # Load data
        df = pd.read_csv(filepath, low_memory=False)
    except FileNotFoundError:
        st.error(f"Data file {filepath} not found. Please ensure the file exists in the project directory.")
        return pd.DataFrame()  # Return empty dataframe if file not found
    except pd.errors.EmptyDataError:
        st.error(f"Data file {filepath} is empty.")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading data file: {str(e)}")
        return pd.DataFrame()
    
    # Validate required columns exist
    required_columns = ['batting_team', 'bowling_team', 'toss_winner', 'match_won_by', 'date', 'over', 'runs_batter', 'runs_total', 'valid_ball']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        st.error(f"Missing required columns in data: {missing_columns}")
        return df  # Return dataframe even with missing columns but warn user
    
    # Apply team aliases
    for col in ['batting_team', 'bowling_team', 'toss_winner', 'match_won_by']:
        if col in df.columns:
            df[col] = df[col].replace(TEAM_ALIASES)
    
    # Convert date column with error handling
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        # Remove rows with invalid dates
        df = df.dropna(subset=['date'])
    
    # Create additional features with error handling
    if 'runs_batter' in df.columns:
        df['runs_batter'] = pd.to_numeric(df['runs_batter'], errors='coerce')
        df['is_boundary'] = df['runs_batter'] >= 4
    else:
        df['is_boundary'] = False  # Default value if column doesn't exist
    
    if all(col in df.columns for col in ['runs_total', 'valid_ball']):
        df['runs_total'] = pd.to_numeric(df['runs_total'], errors='coerce')
        df['valid_ball'] = pd.to_numeric(df['valid_ball'], errors='coerce')
        df['is_dot'] = (df['runs_total'] == 0) & (df['valid_ball'] == 1)
    else:
        df['is_dot'] = False  # Default value if columns don't exist
    
    if 'wicket_kind' in df.columns:
        df['is_wicket'] = df['wicket_kind'].notna()
    else:
        df['is_wicket'] = False # Default value if column doesn't exist

    # Create missing columns for stats calculations
    import numpy as np
    df['bowler_wicket'] = np.where(df['is_wicket'] & df['bowler'].notna(), 1, 0)
    df['player_out'] = np.where(df['is_wicket'] & df['batter'].notna(), 1, 0)
    df['balls_faced'] = np.where(df['batter'].notna() & (df['valid_ball'] == 1), 1, 0)
    df['runs_bowler'] = np.where(df['bowler'].notna(), df['runs_total'], 0)
    
    if 'over' in df.columns:
        df['over'] = pd.to_numeric(df['over'], errors='coerce')
        df['phase'] = df['over'].apply(lambda x: 'Powerplay' if x <= 6 else ('Death' if x >= 16 else 'Middle'))
    else:
        df['phase'] = 'Unknown'  # Default value if column doesn't exist
    
    # Data cleaning: remove rows with critical missing values
    df = df.dropna(subset=['match_id', 'batter', 'bowler'], how='all')
    
    return df
