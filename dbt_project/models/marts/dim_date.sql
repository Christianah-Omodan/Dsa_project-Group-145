with days as (
    select generate_series('2025-01-01'::date, '2027-12-31'::date, interval '1 day')::date as full_date
)
select
    to_char(full_date, 'YYYYMMDD')::int              as date_key,
    full_date,
    extract(year from full_date)::int                as year,
    extract(quarter from full_date)::int             as quarter,
    extract(month from full_date)::int               as month,
    trim(to_char(full_date, 'Month'))                as month_name,
    extract(isodow from full_date)::int              as day_of_week,
    (extract(isodow from full_date) in (6, 7))       as is_weekend
from days