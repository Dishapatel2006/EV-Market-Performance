-- ==============================================================================
-- Electric Vehicle Market Performance & Insights - SQL Operations Script
-- ==============================================================================

-- 1. Executive KPI Summary
SELECT 
    COUNT(DISTINCT manufacturer) AS total_manufacturers,
    COUNT(DISTINCT model_name) AS total_ev_models,
    ROUND(SUM(annual_sales_units) / 1000000.0, 2) AS total_annual_sales_millions,
    ROUND(AVG(customer_rating), 2) AS avg_customer_rating,
    ROUND(AVG(range_km), 2) AS avg_driving_range_km,
    ROUND(AVG(battery_capacity_kwh), 1) AS avg_battery_capacity_kwh
FROM ev_market_train;

-- 2. EV Category Performance & Distribution
SELECT 
    category,
    COUNT(*) AS vehicle_count,
    ROUND(SUM(annual_sales_units) / 1000000.0, 2) AS total_sales_millions,
    ROUND(AVG(customer_rating), 2) AS avg_customer_rating,
    ROUND(AVG(range_km), 2) AS avg_range_km
FROM ev_market_train
GROUP BY category
ORDER BY vehicle_count DESC;

-- 3. Top Manufacturers by Annual Sales Market Share
SELECT 
    manufacturer,
    COUNT(DISTINCT model_name) AS models_offered,
    ROUND(SUM(annual_sales_units) / 1000000.0, 2) AS annual_sales_millions,
    ROUND(AVG(customer_rating), 2) AS avg_rating
FROM ev_market_train
GROUP BY manufacturer
ORDER BY annual_sales_millions DESC
LIMIT 15;

-- 4. Annual EV Sales Trend by Model Year (2018 - 2026)
SELECT 
    model_year,
    ROUND(SUM(annual_sales_units) / 1000000.0, 2) AS annual_sales_millions,
    ROUND(AVG(range_km), 2) AS avg_driving_range_km
FROM ev_market_train
GROUP BY model_year
ORDER BY model_year ASC;

-- 5. Battery Technology Market Share
SELECT 
    battery_type,
    COUNT(*) AS model_records,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM ev_market_train), 2) AS market_share_pct,
    ROUND(AVG(range_km), 2) AS avg_range_km
FROM ev_market_train
GROUP BY battery_type
ORDER BY model_records DESC;

-- 6. Manufacturing Country Distribution
SELECT 
    manufacturing_country,
    COUNT(*) AS total_vehicles,
    ROUND(SUM(annual_sales_units) / 1000000.0, 2) AS annual_sales_millions,
    ROUND(AVG(customer_rating), 2) AS avg_customer_rating
FROM ev_market_train
GROUP BY manufacturing_country
ORDER BY total_vehicles DESC;
