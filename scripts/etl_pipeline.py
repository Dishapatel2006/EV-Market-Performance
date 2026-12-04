import sqlite3, os
import pandas as pd

def run_etl():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    train_df = pd.read_csv(os.path.join(base_dir, "data", "ev_market_train.csv"))
    test_df = pd.read_csv(os.path.join(base_dir, "data", "ev_market_test.csv"))

    def clean(df):
        df = df.copy()
        for col in ['battery_cycle_life', 'resale_value_pct_3yr', 'infotainment_screen_inch', 'annual_sales_units', 'customer_rating']:
            df[col] = df.groupby('category')[col].transform(lambda x: x.fillna(x.median()))
            df[col] = df[col].fillna(df[col].median())
        df['estimated_revenue_usd'] = (df['annual_sales_units'] * df['price_usd']).round(2)
        df['range_per_kwh'] = (df['range_km'] / df['battery_capacity_kwh']).round(2)
        df['price_per_km_range'] = (df['price_usd'] / df['range_km']).round(2)
        df['rating_tier'] = pd.cut(df['customer_rating'], bins=[0, 3.0, 4.0, 5.0], labels=['Low (<3.0)', 'Moderate (3.0-4.0)', 'High (>4.0)']).astype(str)
        df['range_segment'] = pd.cut(df['range_km'], bins=[0, 200, 400, 10000], labels=['Short Range (<200 km)', 'Mid Range (200-400 km)', 'Long Range (>400 km)']).astype(str)
        return df

    ct, ctest = clean(train_df), clean(test_df)
    ct.to_csv(os.path.join(base_dir, "data", "ev_market_cleaned.csv"), index=False)
    ctest.to_csv(os.path.join(base_dir, "data", "ev_market_test_cleaned.csv"), index=False)
    conn = sqlite3.connect(os.path.join(base_dir, "database", "ev_market.db"))
    ct.to_sql('ev_market_train', conn, if_exists='replace', index=False)
    conn.execute("VACUUM;")
    conn.close()
    print("Database rebuilt successfully.")

if __name__ == "__main__":
    run_etl()
