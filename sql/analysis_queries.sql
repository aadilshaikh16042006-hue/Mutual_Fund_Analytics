
-- 1. Count schemes by category
SELECT category, COUNT(*) AS total_schemes
FROM dim_fund
GROUP BY category;

-- 2. Top 10 schemes by 1-year return
SELECT scheme_name, category, return_1yr_pct
FROM fact_performance
ORDER BY return_1yr_pct DESC
LIMIT 10;

-- 3. Average returns by category
SELECT category,
       ROUND(AVG(return_1yr_pct), 2) AS avg_1yr_return,
       ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return,
       ROUND(AVG(return_5yr_pct), 2) AS avg_5yr_return
FROM fact_performance
GROUP BY category;

-- 4. Top 10 schemes by Sharpe ratio
SELECT scheme_name, category, sharpe_ratio
FROM fact_performance
ORDER BY sharpe_ratio DESC
LIMIT 10;

-- 5. Transaction summary by type
SELECT transaction_type,
       COUNT(*) AS total_transactions,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY transaction_type;

-- 6. Monthly transaction amount
SELECT d.year, d.month,
       ROUND(SUM(t.amount_inr), 2) AS total_amount_inr
FROM fact_transactions t
JOIN dim_date d ON t.date_id = d.date_id
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- 7. Transactions by city tier
SELECT city_tier,
       COUNT(*) AS total_transactions,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY city_tier;

-- 8. KYC status analysis
SELECT kyc_status,
       COUNT(*) AS total_investors,
       ROUND(SUM(amount_inr), 2) AS total_transaction_amount
FROM fact_transactions
GROUP BY kyc_status;

-- 9. NAV history of top 5 schemes by 1-year return
SELECT f.scheme_name, d.full_date, n.nav
FROM fact_nav n
JOIN dim_fund f ON n.amfi_code = f.amfi_code
JOIN dim_date d ON n.date_id = d.date_id
WHERE n.amfi_code IN (
    SELECT amfi_code
    FROM fact_performance
    ORDER BY return_1yr_pct DESC
    LIMIT 5
)
ORDER BY f.scheme_name, d.full_date;

-- 10. Latest AUM by fund house
SELECT
    a.fund_house,
    ROUND(a.aum_crore, 2) AS latest_aum_crore,
    a.num_schemes
FROM fact_aum a
JOIN dim_date d ON a.date_id = d.date_id
WHERE d.full_date = (
    SELECT MAX(d2.full_date)
    FROM fact_aum a2
    JOIN dim_date d2 ON a2.date_id = d2.date_id
    WHERE a2.fund_house = a.fund_house
)
ORDER BY a.aum_crore DESC;
