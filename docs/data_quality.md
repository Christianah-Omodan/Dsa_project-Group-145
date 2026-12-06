DATA QUALITY REPORT



SOURCES TABLES AND ROWS COUNT
Table	Rows
categories	8
customers	310
addresses	465
products	48
orders	1500
order_items	3651
payments	1583
 
          INTIAL OBSERVATION
.order_items is the largest table.
.categories and products are relatively small lookup tables.
.orders and payments are transaction tables.
.Further investigation is required to identify null values, duplicate records, inconsistent text values, and invalid data.





##### FINDINGS

Staging tables stay as raw copies of the source. Cleaning happens in the dbt `stg_*` models and marts. The models flag bad rows instead of deleting them, so nothing is lost.

| # | Table           | Problem           | Example         | Rows affected           | How it is handled |
|---|-------|---------|---------|---------------|-------------------|
| 1 | orders | Order with a total of 0 (or below) | order_id 13 | 15 | Kept in staging. Flagged with `has_nonpositive_total` in `stg_orders`. Revenue uses line-item `net_amount` instead of `total_amount`. |
| 2 | order_items | `updated_at` is in the future | 2026-12-13 | 15 | Kept in staging. The incremental bookmark for this table sits ahead of real time, noted as a known risk. |
| 3 | addresses | `postal_code` is missing | address_id 1 | 465 (every row) | Kept as null. The field is not used in the star schema. |
| 4 | order_items | Quantity of zero or below | - | 5 | Flagged with `has_valid_quantity` in `stg_order_items`. Revenue only counts rows where it is true. |
| 5 | customers | Missing email | - | 15 | Blank text is converted to null in `stg_customers` and the rows are kept. Duplicate emails are flagged with `has_duplicate_email`. |
| 6 | orders, order_items, payments, products | Money stored as floating point (`double precision`) | `total_amount`, `unit_price`, `amount` | all rows | Converted to `numeric` in the warehouse, because the dbt models need `round()`. |
| 7 | payments | Non-successful payments mixed in with successful ones | failed 217, refunded 59, pending 85, successful 1222 | 361 | Flagged with `is_successful` in `fact_payments`. |
| 8 | orders | Six distinct order statuses | completed 2324, shipped 377, processing 319, cancelled 285, pending 205, refunded 141 | 1,327 not completed | Only `completed` orders count toward revenue in the analysis queries. |
| 9 | orders | `complete` used as a spelling of `completed` | status = `complete` | 68 | `stg_orders` maps `complete` to `completed`, so both spellings are counted together. |
| 10 | orders | Order date is in the future | - | 6 | Kept in staging. Flagged with `is_future_dated` in `stg_orders`. |
| 11 | customers | Inconsistent name text (extra spaces or inconsistent capitalization) | - | 10 | `stg_customers` trims the text and applies `initcap`, so names are consistent. |