# LateTrace — Requirements & Metric Definitions

## 1. Business Context
Olist connects Brazilian sellers with customers across multiple states. Late deliveries hurt customer trust and drive lower review scores. This project identifies **why** deliveries are late (seller handover vs. carrier transit) and **where** operations should act first.

## 2. Target Users
* **Operations Manager:** Needs to know whether to focus on seller SLA enforcement or carrier/regional logistics.
* **Seller Success Team:** Needs a ranked list of high-volume sellers repeatedly missing carrier handover deadlines.
* **Customer Experience (CX) Lead:** Needs to quantify how much late deliveries damage customer review scores.

## 3. Core Business Questions
1. **Overall Late Rate:** What percentage of eligible delivered orders arrive late?
2. **Monthly Trend:** Is the late rate improving or worsening month over month?
3. **Geographic Concentration:** Which customer states have the highest late rates and late order volumes?
4. **Root Cause Split:** Of all late orders, how many are caused by **Seller Delay** vs. **Transit Delay**?
5. **Worst Sellers:** Which high-volume sellers (30+ orders) miss their handover deadline most often?
6. **Customer Impact:** How do average review scores differ between on-time and late deliveries?

## 4. Scope & Inclusion Rules
An order is included in the analysis **only if**:
* `order_status = 'delivered'`
* All four key timestamps are present (non-null):
  1. `order_purchase_timestamp`
  2. `order_delivered_carrier_date`
  3. `order_delivered_customer_date`
  4. `order_estimated_delivery_date`

## 5. Exact Metric Definitions
* **Late Order:** `order_delivered_customer_date::date > order_estimated_delivery_date::date` (date-only comparison; time of day is ignored).
* **On-Time Order:** `order_delivered_customer_date::date <= order_estimated_delivery_date::date`.
* **Seller Delay:** A **late** order where `order_delivered_carrier_date > MAX(shipping_limit_date)` across all items in that order.
* **Transit Delay:** A **late** order where `order_delivered_carrier_date <= MAX(shipping_limit_date)` (the seller handed it off on time, so the delay happened in transit).
* **Double-Counting Prevention:** Both `order_items` (multiple items per order) and `order_reviews` (multiple reviews per order) must be aggregated to **1 row per `order_id`** before joining to `orders`.

## 6. Out of Scope
* Canceled, unavailable, or in-transit orders.
* Predictive machine learning models, web apps, or Docker containers.
