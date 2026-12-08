select
    order_id,
    cast(order_date as date) as order_date,
    gross_minor,
    refund_minor,
    refund_posting_day
from (
    values
        (1, '2026-09-10', 10000, 2000, 20),
        (2, '2026-09-11', 10000, 5000, 33),
        (3, '2026-09-12', 10000, 0, null)
) as orders(order_id, order_date, gross_minor, refund_minor, refund_posting_day)
