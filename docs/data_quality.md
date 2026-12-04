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