-- Q1: Monthly revenue vs previous month

with monthly as (
    select
        date_trunc('month', d.full_date)::date as month,
        sum(f.net_amount)                      as revenue
    from analytics.fact_order_items f
    join analytics.dim_date d on f.order_date_key = d.date_key
    where f.order_status = 'completed' and f.has_valid_quantity
    group by 1
)
select
    month,
    revenue,
    lag(revenue) over (order by month) as prev_month_revenue,
    round(100.0 * (revenue - lag(revenue) over (order by month))
          / nullif(lag(revenue) over (order by month), 0), 2) as pct_change
from monthly
order by month;


-- Interpretation: Monthly revenue grew from 285,475 in January to a peak of 7,491,610 in October,
-- then fell 33% in November. December (-96.6%) is only a few days old, so that drop is not a real decline.



-- Q2: Top 5 products by revenue within each category


with product_rev as (
    select p.category_name, p.product_name, sum(f.net_amount) as revenue
    from analytics.fact_order_items f
    join analytics.dim_product p on f.product_key = p.product_key
    where f.order_status = 'completed' and f.has_valid_quantity
    group by 1, 2
),
ranked as (
    select *, rank() over (partition by category_name order by revenue desc) as rnk
    from product_rev
)
select category_name, product_name, revenue, rnk
from ranked
where rnk <= 5
order by category_name, rnk;


-- Interpretation: Smart Watch (Electronics) is the top earner overall at about 3.3M, 
-- followed by Blender and Dinner Set (Home & Kitchen). Electronics and Home & Kitchen products dominate revenue, 
-- while Books & Stationery has the lowest leaders (best product about 431K).






-- Q3: Customer lifetime value with tiers




with clv as (
    select customer_key, sum(net_amount) as lifetime_value
    from analytics.fact_order_items
    where order_status = 'completed' and has_valid_quantity
    group by 1
),
bucketed as (
    select *, ntile(3) over (order by lifetime_value desc) as bucket
    from clv
)
select
    c.full_name,
    b.customer_key,
    b.lifetime_value,
    case b.bucket when 1 then 'Gold' when 2 then 'Silver' else 'Bronze' end as tier
from bucketed b
join analytics.dim_customer c on b.customer_key = c.customer_key
order by b.lifetime_value desc;

-- Interpretation: Customers are split into three equal groups by lifetime value.
-- Gold customers spent about 186,950 or more (top spender Halima Salami at 622,750),
-- Silver about 94,850 to 185,550, and Bronze under about 94,650, down to 5,700.



-- Q4: Payment success rate by method

select
    payment_method,
    count(*) as attempts,
    count(*) filter (where is_successful) as successes,
    round(100.0 * count(*) filter (where is_successful) / count(*), 2) as success_rate_pct
from analytics.fact_payments
group by 1
order by success_rate_pct desc;

-- Interpretation: Success rates are close across all five methods, from 75.3% (card) to 79.6% (pay on delivery).
-- Pay on delivery and bank transfer do slightly better, at roughly 79%, and card is the lowest at 75%.





-- Q5: New vs returning customers per month


with customer_months as (
    select distinct
        f.customer_key,
        date_trunc('month', d.full_date)::date as order_month
    from analytics.fact_order_items f
    join analytics.dim_date d on f.order_date_key = d.date_key
    where f.order_status = 'completed' and f.has_valid_quantity
),
first_month as (
    select customer_key, min(order_month) as first_month
    from customer_months
    group by 1
)
select
    cm.order_month,
    count(*) filter (where cm.order_month = fm.first_month) as new_customers,
    count(*) filter (where cm.order_month > fm.first_month) as returning_customers
from customer_months cm
join first_month fm on cm.customer_key = fm.customer_key
group by 1
order by 1;
-- Interpretation: New customers peaked in February (42) and slowed to 19 a month by October and November,
-- while returning customers kept growing, from 0 in January to 72 in October.
-- The customer base is shifting from mostly new buyers to mostly repeat buyers.