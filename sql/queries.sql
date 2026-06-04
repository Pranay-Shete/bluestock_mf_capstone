-- Top 5 funds by AUM
SELECT *
FROM fact_aum
ORDER BY aum_crore DESC
LIMIT 5;

-- Average NAV
SELECT AVG(nav)
FROM fact_nav;

-- Total SIP Amount
SELECT SUM(amount_inr)
FROM fact_transactions
WHERE transaction_type='Sip';

-- Transactions by State
SELECT state,
COUNT(*)
FROM fact_transactions
GROUP BY state;

-- Funds with expense ratio <1
SELECT scheme_name,
expense_ratio_pct
FROM fact_performance
WHERE expense_ratio_pct < 1;

-- Highest Sharpe Ratio
SELECT scheme_name,
sharpe_ratio
FROM fact_performance
ORDER BY sharpe_ratio DESC
LIMIT 10;

-- Average Return by Category
SELECT category,
AVG(return_3yr_pct)
FROM fact_performance
GROUP BY category;

-- Investor Count by Gender
SELECT gender,
COUNT(*)
FROM fact_transactions
GROUP BY gender;

-- City Tier Distribution
SELECT city_tier,
COUNT(*)
FROM fact_transactions
GROUP BY city_tier;

-- KYC Status Distribution
SELECT kyc_status,
COUNT(*)
FROM fact_transactions
GROUP BY kyc_status;