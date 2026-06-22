-- View: Delivery performance with all dimensions
CREATE OR REPLACE VIEW dashboard.delivery_performance AS
SELECT
    d.delivery_id, d.order_id, d.customer_id,
    d.depot_name, d.region,
    d.order_date, d.promised_date, d.actual_delivery_date,
    d.status,
    d.is_on_time,
    COALESCE(d.days_late, 0) AS days_late,
    CASE
        WHEN d.is_on_time THEN 'On Time'
        WHEN d.days_late <= 3 THEN '1-3 Days Late'
        WHEN d.days_late <= 7 THEN '4-7 Days Late'
        ELSE 'Over 7 Days Late'
    END AS late_band,
    TO_CHAR(d.actual_delivery_date, 'YYYY-MM') AS year_month
FROM processed.delivery_metrics d
WHERE d.actual_delivery_date IS NOT NULL;

-- View: Monthly depot summary for trend analysis
CREATE OR REPLACE VIEW dashboard.depot_monthly_summary AS
SELECT
    depot_name, region,
    TO_CHAR(actual_delivery_date, 'YYYY-MM') AS year_month,
    COUNT(*) AS total_deliveries,
    COUNT(CASE WHEN is_on_time THEN 1 END) AS on_time,
    COUNT(CASE WHEN NOT is_on_time THEN 1 END) AS late,
    ROUND(100.0 * COUNT(CASE WHEN is_on_time THEN 1 END) / NULLIF(COUNT(*), 0), 1) AS on_time_rate_pct
FROM processed.delivery_metrics
WHERE actual_delivery_date IS NOT NULL
GROUP BY 1, 2, 3;

-- View: Late band distribution
CREATE OR REPLACE VIEW dashboard.late_band_distribution AS
SELECT
    region, depot_name, late_band, COUNT(*) AS delivery_count
FROM (
    SELECT
        region, depot_name,
        CASE
            WHEN actual_delivery_date <= promised_date THEN 'On Time'
            WHEN actual_delivery_date <= promised_date + INTERVAL '3 days' THEN '1-3 Days Late'
            WHEN actual_delivery_date <= promised_date + INTERVAL '7 days' THEN '4-7 Days Late'
            ELSE 'Over 7 Days Late'
        END AS late_band
    FROM processed.delivery_metrics
    WHERE actual_delivery_date IS NOT NULL
) sub
GROUP BY 1, 2, 3;
