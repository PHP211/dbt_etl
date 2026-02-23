{{ config(
    materialized='table'
) }}

with date_spine as (

    select
        dateadd(day, seq4(), '2010-01-01') as date_day
    from table(generator(rowcount => 10000))

)

select
    cast(date_day as date)                 as date_key,
    year(date_day)                         as year,
    month(date_day)                        as month,
    day(date_day)                          as day,
    quarter(date_day)                      as quarter,

    to_char(date_day, 'YYYY-MM')           as year_month,
    to_char(date_day, 'YYYY-Q')            as year_quarter,

    dayofweek(date_day)                    as day_of_week,
    dayname(date_day)                      as day_name,

    case 
        when dayofweek(date_day) in (6,7) then true
        else false
    end as is_weekend

from date_spine
-- where date_day <= current_date()
