import os, sqlite3
import pandas as pd
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "ev_market.db")
CSV_PATH = os.path.join(BASE_DIR, "data", "ev_market_cleaned.csv")

def load_data():
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM ev_market_train", conn)
        conn.close()
        return df
    return pd.read_csv(CSV_PATH)

DF = load_data()

@app.route("/")
def index():
    return render_template(
        "index.html",
        countries=["All"] + sorted(DF["manufacturing_country"].dropna().unique().tolist()),
        manufacturers=["All"] + sorted(DF["manufacturer"].dropna().unique().tolist()),
        categories=["All"] + sorted(DF["category"].dropna().unique().tolist())
    )

@app.route("/api/dashboard-data")
def dashboard_data():
    country = request.args.get("country", "All")
    mfg = request.args.get("manufacturer", "All")
    cat = request.args.get("category", "All")

    filtered = DF
    if country != "All":
        filtered = filtered[filtered["manufacturing_country"] == country]
    if mfg != "All":
        filtered = filtered[filtered["manufacturer"] == mfg]
    if cat != "All":
        filtered = filtered[filtered["category"] == cat]

    kpis = {
        "total_manufacturers": int(filtered["manufacturer"].nunique()),
        "total_models": int(filtered["model_name"].nunique()),
        "total_sales_m": round(float(filtered["annual_sales_units"].sum()) / 1_000_000, 1),
        "avg_rating": round(float(filtered["customer_rating"].mean()), 2) if len(filtered) else 0,
        "avg_range": round(float(filtered["range_km"].mean()), 2) if len(filtered) else 0,
        "avg_battery": round(float(filtered["battery_capacity_kwh"].mean()), 1) if len(filtered) else 0,
    }

    cat_counts = filtered.groupby("category")["vehicle_id"].count().sort_values(ascending=False).head(8)
    mfg_sales = (filtered.groupby("manufacturer")["annual_sales_units"].sum().sort_values(ascending=False).head(6) / 1_000_000).round(2)
    rating_cat = filtered.groupby("category").agg(records=("vehicle_id", "count"), avg_rating=("customer_rating", "mean")).sort_values(by="records", ascending=False)
    yearly = (filtered.groupby("model_year")["annual_sales_units"].sum().sort_index() / 1_000_000).round(2)
    bat = (filtered["battery_type"].value_counts(normalize=True) * 100).round(1)
    country_dist = filtered.groupby("manufacturing_country")["vehicle_id"].count().sort_values(ascending=False)

    return jsonify({
        "kpis": kpis,
        "category_chart": {"labels": cat_counts.index.tolist(), "values": cat_counts.values.tolist()},
        "manufacturer_chart": {"labels": mfg_sales.index.tolist(), "values": mfg_sales.values.tolist()},
        "treemap_chart": [{"category": i, "records": int(r["records"]), "avg_rating": round(float(r["avg_rating"]), 2)} for i, r in rating_cat.iterrows()],
        "yearly_chart": {"labels": [str(y) for y in yearly.index.tolist()], "values": yearly.values.tolist()},
        "battery_chart": {"labels": bat.index.tolist(), "values": bat.values.tolist()},
        "country_chart": {"labels": country_dist.index.tolist(), "vehicles": country_dist.values.tolist()}
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
