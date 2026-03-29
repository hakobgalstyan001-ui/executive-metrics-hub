-- models/staging/stg_orders.sql
-- Cleans and standardizes raw orders data

with source as (
    select * from {{ source('raw', 'orders') }}
),

renamed as (
    select
        order_id                                          as order_id,
        user_id                                           as user_id,
        created_at::timestamp                             as created_at,
        cast(amount_cents as numeric) / 100.0            as amount_usd,
        lower(trim(status))                               as status,
        lower(trim(plan_type))                            as plan_type,
        lower(trim(channel))                              as acquisition_channel,

        -- derived fields
        date_trunc('week',  created_at::timestamp)       as week_start,
        date_trunc('month', created_at::timestamp)       as month_start,

        -- flags
        case when lower(status) = 'paid' then true else false end as is_paid,
        case when lower(plan_type) = 'annual' then true else false end as is_annual

    from source
    where created_at is not null
      and amount_cents > 0
)

select * from renamed
