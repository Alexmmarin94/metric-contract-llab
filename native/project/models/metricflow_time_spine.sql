select cast(day as date) as date_day
from generate_series(date '2026-08-01', date '2026-10-31', interval 1 day) as dates(day)
