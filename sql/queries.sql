-- name: monthly_revenue_mom
WITH m AS (
  SELECT year_month, SUM(revenue) AS revenue, SUM(profit) AS profit
  FROM fact_sales GROUP BY year_month)
SELECT year_month, ROUND(revenue,0) AS revenue, ROUND(profit,0) AS profit,
       ROUND(100.0*(revenue - LAG(revenue) OVER (ORDER BY year_month))
             / LAG(revenue) OVER (ORDER BY year_month), 1) AS mom_growth_pct
FROM m ORDER BY year_month;

-- name: category_margin
SELECT category, ROUND(SUM(revenue),0) AS revenue,
       ROUND(100.0*SUM(profit)/SUM(revenue),1) AS margin_pct
FROM fact_sales GROUP BY category ORDER BY revenue DESC;

-- name: region_segment_revenue
SELECT region, segment, ROUND(SUM(revenue),0) AS revenue,
       COUNT(DISTINCT customer_id) AS customers
FROM fact_sales GROUP BY region, segment ORDER BY revenue DESC;

-- name: top_customers
SELECT customer_id, ROUND(SUM(revenue),0) AS revenue,
       RANK() OVER (ORDER BY SUM(revenue) DESC) AS revenue_rank
FROM fact_sales GROUP BY customer_id ORDER BY revenue_rank LIMIT 10;

-- name: top_category_per_region
SELECT region, category, revenue FROM (
  SELECT region, category, ROUND(SUM(revenue),0) AS revenue,
         ROW_NUMBER() OVER (PARTITION BY region ORDER BY SUM(revenue) DESC) AS rn
  FROM fact_sales GROUP BY region, category)
WHERE rn = 1;

-- name: repeat_customer_rate
SELECT ROUND(100.0*SUM(CASE WHEN n_orders>1 THEN 1 ELSE 0 END)/COUNT(*),1) AS repeat_rate_pct
FROM (SELECT customer_id, COUNT(DISTINCT order_id) AS n_orders
      FROM fact_sales GROUP BY customer_id);

-- name: discount_band_effect
SELECT CASE WHEN discount_pct=0 THEN '0%' WHEN discount_pct<=0.10 THEN '1-10%'
            ELSE '>10%' END AS discount_band,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(revenue)/COUNT(DISTINCT order_id),0) AS avg_order_value,
       ROUND(100.0*SUM(profit)/SUM(revenue),1) AS margin_pct
FROM (SELECT f.*, o.discount_pct FROM fact_sales f JOIN orders o USING(order_id))
GROUP BY discount_band ORDER BY discount_band;
