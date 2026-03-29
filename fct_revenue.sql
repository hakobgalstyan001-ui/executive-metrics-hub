-- models/marts/fct_revenue.sql
-- Daily revenue, MRR, and ARR — the growth KPI layer
-- Materialized as table, refreshed daily via Airflow

with orders as (
    select * from {{ ref('stg_orders') }}
    where is_paid = true
),

daily_revenue as (
    select
        date_trunc('day', created_at)                                         as revenue_date,
        acquisition_channel,
        plan_type,

        count(distinct order_id)                                               as num_orders,
        count(distinct user_id)                                                as num_paying_users,
        sum(amount_usd)                                                        as gross_revenue,
        avg(amount_usd)                                                        as avg_order_value,

        -- MRR logic: annual plans normalised to monthly
        sum(
            case
                when plan_type = 'annual'  then amount_usd / 12.0
                when plan_type = 'monthly' then amount_usd
                else 0
            end
        )                                                                      as mrr_contribution,

        sum(
            case
                when plan_type = 'annual'  then amount_usd
                when plan_type = 'monthly' then amount_usd * 12.0
                else 0
            end
        )                                                                      as arr_contribution

    from orders
    group by 1, 2, 3
),

with_rolling as (
    select
        *,
        sum(gross_revenue) over (
            partition by acquisition_channel
            order by revenue_date
            rows between 29 preceding and current row
        )                                                                       as rolling_30d_revenue,

        sum(mrr_contribution) over (
            order by revenue_date
            rows between unbounded preceding and current row
        )                                                                       as cumulative_mrr,

        -- WoW growth
        lag(gross_revenue, 7) over (
            partition by acquisition_channel
            order by revenue_date
        )                                                                       as revenue_7d_ago,

        gross_revenue - lag(gross_revenue, 7) over (
            partition by acquisition_channel
            order by revenue_date
        )                                                                       as wow_revenue_delta

    from daily_revenue
)

select
    *,
    case
        when revenue_7d_ago > 0
        then (wow_revenue_delta / revenue_7d_ago) * 100
        else null
    end                                                                         as wow_growth_pct
from with_rolling
order by revenue_date desc
