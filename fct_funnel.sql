-- models/marts/fct_funnel.sql
-- Aggregated conversion funnel by week and channel
-- Powers the Funnel Analysis view

with users as (
    select * from {{ ref('stg_users') }}
),

events as (
    select * from {{ ref('stg_events') }}
),

-- Count users at each lifecycle stage per week
weekly_funnel as (
    select
        u.signup_week                                                           as week_start,
        u.acquisition_channel,

        count(distinct u.user_id)                                               as total_signups,

        count(distinct case
            when u.lifecycle_stage in ('activated','trial','paid')
            then u.user_id end)                                                 as activated_users,

        count(distinct case
            when u.lifecycle_stage in ('trial','paid')
            then u.user_id end)                                                 as trial_users,

        count(distinct case
            when u.lifecycle_stage = 'paid'
            then u.user_id end)                                                 as paid_users,

        -- Time-to-convert percentiles
        {{ percentile_cont(0.5, 'u.days_to_convert') }}                        as p50_days_to_convert,
        {{ percentile_cont(0.9, 'u.days_to_convert') }}                        as p90_days_to_convert

    from users u
    group by 1, 2
),

with_rates as (
    select
        *,

        safe_divide(activated_users, total_signups)                             as signup_to_activation_rate,
        safe_divide(trial_users, activated_users)                               as activation_to_trial_rate,
        safe_divide(paid_users, trial_users)                                    as trial_to_paid_rate,
        safe_divide(paid_users, total_signups)                                  as overall_conversion_rate,

        -- WoW changes
        paid_users - lag(paid_users) over (
            partition by acquisition_channel
            order by week_start
        )                                                                       as paid_users_wow_delta

    from weekly_funnel
)

select * from with_rates
order by week_start desc, acquisition_channel
