# LateTrace — Data Quality Audit & Handling Rules

Audit script: `sql/data_quality.sql`

## 1. Table Row Counts
| Table | Row Count |
|---|---|
| `customers` | 99,441 |
| `sellers` | 3,095 |
| `orders` | 99,441 |
| `order_items` | 112,650 |
| `order_reviews` | 99,224 |

## 2. Eligibility & Missing Timestamps (Delivered Orders)
* **Total delivered orders:** 96,478
* **Missing `order_purchase_timestamp`:** 0
* **Missing `order_delivered_carrier_date`:** 2
* **Missing `order_delivered_customer_date`:** 8
* **Missing `order_estimated_delivery_date`:** 0
* **Final eligible delivered orders:** 96,469 (9 orders excluded; 1 order is missing both carrier and customer delivery dates)

**Handling Rule:** Exclude any order that is not `delivered` or is missing any of the 4 required timestamps. We never impute delivery dates because doing so would fabricate lateness.

## 3. Multiplicity (Double-Counting Risk)
| Table | Total Rows | Distinct `order_id` | Extra Rows if Joined Raw |
|---|---|---|---|
| `order_items` | 112,650 | 98,666 | 13,984 |
| `order_reviews` | 99,224 | 98,673 | 551 |

**Handling Rule:**
* Aggregate `order_items` to **1 row per `order_id`** (using `MAX(shipping_limit_date)`) before joining to `orders` for order-level delay attribution.
* Aggregate `order_reviews` to **1 row per `order_id`** (using `AVG(review_score)`) before joining to `orders`.

## 4. Impossible Dates (Among Eligible Delivered Orders)
* **Carrier handover before purchase (`carrier < purchase`):** 165
* **Delivered before carrier handover (`customer < carrier`):** 23
* **Delivered before purchase (`customer < purchase`):** 0

**Handling Rule:** Keep these rows in the eligible delivered set so our overall late-rate denominator stays consistent with the business rules (`96,469` orders), and flag them as known upstream carrier-scan / timestamp logging anomalies rather than silently deleting them.
