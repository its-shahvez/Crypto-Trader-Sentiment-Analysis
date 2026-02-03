import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

print("--- PROCESSING STARTED ---")

# --- 1. Load Data ---
try:
    print("Loading data files...")
    df_trades = pd.read_csv('data/historical_data.csv')
    df_sentiment = pd.read_csv('data/fear_greed_index.csv')
    print("Files Loaded Successfully.")
except FileNotFoundError:
    print("ERROR: Files not found. Please check the 'data' folder.")
    exit()

# --- 2. Data Cleaning & Renaming ---
print("Cleaning data...")

# 1. Column Names se extra spaces hatana
df_trades.columns = df_trades.columns.str.strip()
df_sentiment.columns = df_sentiment.columns.str.strip()

# 2. Columns Rename karna (Taaki code crash na ho)
# 'Closed PnL' ko 'closedPnL' banayenge
if 'Closed PnL' in df_trades.columns:
    df_trades.rename(columns={'Closed PnL': 'closedPnL'}, inplace=True)

# 'Timestamp IST' ya 'Timestamp' ko 'trade_date' banayenge
if 'Timestamp IST' in df_trades.columns:
    df_trades.rename(columns={'Timestamp IST': 'trade_date'}, inplace=True)
elif 'Timestamp' in df_trades.columns:
    df_trades.rename(columns={'Timestamp': 'trade_date'}, inplace=True)

print(f"Columns after renaming: {df_trades.columns.tolist()}")

# --- 3. Date Formatting (Crucial Step) ---
print("Formatting Dates...")

# Trade Data Date Fix
# Hum 'coerce' use kar rahe hain taaki agar koi ghalat value ho toh wo NaT ban jaye (error na de)
df_trades['trade_date'] = pd.to_datetime(df_trades['trade_date'], dayfirst=True, errors='coerce')
df_trades['date_only'] = df_trades['trade_date'].dt.date.astype(str)

# Sentiment Data Date Fix
df_sentiment['date'] = pd.to_datetime(df_sentiment['date'], errors='coerce').dt.date.astype(str)

# Debugging: Check karo ki dates kaisi dikh rahi hain (Top 3)
print(f"Trade Dates Example: {df_trades['date_only'].head(3).tolist()}")
print(f"Sentiment Dates Example: {df_sentiment['date'].head(3).tolist()}")

# --- 4. Merging Data ---
print("Merging Trade Data with Market Sentiment...")
merged_data = pd.merge(left=df_trades, right=df_sentiment, left_on='date_only', right_on='date', how='inner')

if merged_data.empty:
    print(" WARNING: Data merge resulted in 0 rows.")
    print("Check karo ki upar print hui dates match ho rahi hain ya nahi.")
else:
    print(f"Data Merged Successfully. Total Trades Analyzed: {len(merged_data)}")

# --- 5. Insights Generation ---
if not merged_data.empty:
    try:
        # Insight 1: PnL by Sentiment
        sentiment_pnl = merged_data.groupby('classification')['closedPnL'].mean().sort_values()

        # Insight 2: Volume by Sentiment
        sentiment_volume = merged_data['classification'].value_counts()

        # --- 6. Generate Charts ---
        print("Generating Charts...")
        sns.set_style("whitegrid")

        # Chart 1
        plt.figure(figsize=(10, 6))
        colors = ['red' if x < 0 else 'green' for x in sentiment_pnl.values]
        sentiment_pnl.plot(kind='bar', color=colors)
        plt.title('Average Trader Profit/Loss (PnL) by Market Sentiment')
        plt.xlabel('Market Sentiment')
        plt.ylabel('Average PnL (USD)')
        plt.axhline(0, color='black', linewidth=0.8)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('pnl_chart.png')
        print("Chart 1 Saved: pnl_chart.png")

        # Chart 2
        plt.figure(figsize=(10, 6))
        sentiment_volume.plot(kind='pie', autopct='%1.1f%%', startangle=140, cmap='Pastel1')
        plt.title('Trading Activity Distribution by Sentiment')
        plt.ylabel('')
        plt.tight_layout()
        plt.savefig('volume_chart.png')
        print("Chart 2 Saved: volume_chart.png")

        print("\n--- TASK COMPLETED SUCCESSFULLY ")

    except KeyError as e:
        print(f"ERROR: Column missing during analysis: {e}")
    except Exception as e:
        print(f"ERROR: Something went wrong: {e}")
else:
    print("Skipping charts because merge resulted in empty data.")