# Data Reconciliation – Telecom Subscriber Usage & Churn Analytics

## 1. Purpose

This document validates that data moves correctly through all three layers of the Medallion Architecture:

$$\text{Source} \rightarrow \text{Bronze} \rightarrow \text{Silver (Valid + Rejected)} \rightarrow \text{Gold}$$

The objective is to ensure that:
* All source records are successfully ingested into Bronze.
* Every Bronze record is accounted for in Silver.
* Invalid records are properly identified and rejected.
* Valid records are used for Gold analytics.
* Gold business metrics match the corresponding Silver records.

## 2. Reconciliation Objectives

| No. | Reconciliation Check | Expected Result |
| :--- | :--- | :--- |
| 1 | $\text{Source row count} = \text{Bronze row count}$ | No records are lost during ingestion. |
| 2 | $\text{Bronze} = \text{Silver Valid} + \text{Silver Rejected}$ | Every record is accounted for. |
| 3 | Silver valid records meet validation rules | Only trusted records enter analytics. |
| 4 | $\text{Gold subscriber totals} = \text{Silver subscriber totals}$ | Subscriber counts match. |
| 5 | $\text{Gold churn totals} = \text{Silver churn totals}$ | Churn calculations match. |
| 6 | $\text{Gold usage totals} = \text{Silver usage totals}$ | Usage metrics match. |
| 7 | $\text{Gold revenue} = \text{Silver revenue}$ | Revenue calculations match. |
| 8 | $\text{Gold ticket totals} = \text{Silver ticket totals}$ | Support ticket counts match. |

## 3. Source to Bronze Reconciliation

The project contains four CSV source files.

| Source File | Expected Source Records | Bronze Table |
| :--- | :--- | :--- |
| `plans.csv` | 8 | `bronze_plans` |
| `subscribers.csv` | 910 | `bronze_subscribers` |
| `usage.csv` | 4,787 | `bronze_usage` |
| `tickets.csv` | 1,293 | `bronze_tickets` |
| **Total** | **6,998** | **4 Bronze tables** |

**Reconciliation Rule:**
$$\text{Source Records} = \text{Bronze Records}$$

### SQL Validation

```sql
SELECT COUNT(*) AS bronze_plans_count
FROM telecom.default.bronze_plans;

SELECT COUNT(*) AS bronze_subscribers_count
FROM telecom.default.bronze_subscribers;

SELECT COUNT(*) AS bronze_usage_count
FROM telecom.default.bronze_usage;

SELECT COUNT(*) AS bronze_tickets_count
FROM telecom.default.bronze_tickets;
```

**Expected Results:**
* `bronze_plans` = `8`
* `bronze_subscribers` = `910`
* `bronze_usage` = `4,787`
* `bronze_tickets` = `1,293`

## 4. Bronze to Silver Reconciliation

Each Bronze table is divided into valid records and rejected records.

**Reconciliation Formula:**
$$\text{Bronze Records} = \text{Silver Valid Records} + \text{Silver Rejected Records}$$

### 4.1 Expected Reconciliation Results

| Source | Bronze Records | Silver Valid | Silver Rejected |
| :--- | :--- | :--- | :--- |
| **Plans** | 8 | 5 | 3 |
| **Subscribers** | 910 | 857 | 53 |
| **Usage** | 4,787 | 4,693 | 94 |
| **Tickets** | 1,293 | 1,239 | 54 |
| **Total** | **6,998** | **6,794** | **204** |

### 4.2 SQL Validation

#### Plans
```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.bronze_plans) AS bronze_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_plans) AS valid_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_plans_rejected) AS rejected_count;
```

#### Subscribers
```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.bronze_subscribers) AS bronze_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_subscribers) AS valid_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_subscribers_rejected) AS rejected_count;
```

#### Usage
```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.bronze_usage) AS bronze_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_usage) AS valid_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_usage_rejected) AS rejected_count;
```

#### Tickets
```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.bronze_tickets) AS bronze_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_tickets) AS valid_count,

    (SELECT COUNT(*)
     FROM telecom.default.silver_tickets_rejected) AS rejected_count;
```

## 5. Data Quality Rejection Validation

The rejected records must contain appropriate validation reasons.

### Expected Rejection Counts

| Source | Rejection Reason | Expected Records |
| :--- | :--- | :--- |
| **Plans** | `DUPLICATE_PLAN_ID` | 2 |
| **Plans** | `INVALID_PLAN_TYPE` | 1 |
| **Subscribers** | `DUPLICATE_SUBSCRIBER_ID` | 23 |
| **Subscribers** | `CHURN_STATUS_MISMATCH` | 13 |
| **Subscribers** | `MISSING_SUBSCRIBER_NAME` | 4 |
| **Subscribers** | `INVALID_CHURN_REASON` | 4 |
| **Subscribers** | `INVALID_ACTIVATION_DATE` | 4 |
| **Subscribers** | `INVALID_SUBSCRIBER_STATUS` | 4 |
| **Subscribers** | `MISSING_PLAN_ID` | 3 |
| **Subscribers** | `INVALID_GENDER` | 3 |
| **Subscribers** | `MISSING_SUBSCRIBER_ID` | 3 |
| **Usage** | `DUPLICATE_USAGE_ID` | 60 |
| **Usage** | `INVALID_DATA_USED` | 8 |
| **Usage** | `INVALID_VOICE_MINUTES` | 7 |
| **Usage** | `MISSING_SUBSCRIBER_ID` | 7 |
| **Usage** | `INVALID_USAGE_MONTH` | 6 |
| **Usage** | `INVALID_DROPPED_CALLS` | 5 |
| **Usage** | `INVALID_BILL_AMOUNT` | 5 |
| **Tickets** | `DUPLICATE_TICKET_ID` | 24 |
| **Tickets** | `TICKET_STATUS_MISMATCH` | 9 |
| **Tickets** | `INVALID_CREATED_DATE` | 6 |
| **Tickets** | `MISSING_SUBSCRIBER_ID` | 6 |
| **Tickets** | `INVALID_CATEGORY` | 5 |
| **Tickets** | `INVALID_PRIORITY` | 4 |

> **Important:** A single record can fail multiple validation rules. Therefore, the sum of rejection reason counts can exceed the number of rejected records.

### SQL Validation Example

```sql
SELECT
    validation_reason,
    COUNT(*) AS rejected_records
FROM telecom.default.silver_subscribers_rejected
GROUP BY validation_reason
ORDER BY rejected_records DESC;
```
*Note: Repeat this validation query for the other three rejected tables.*

## 6. Silver to Gold Reconciliation

The Gold layer contains four analytics tables:

| Gold Table | Main Purpose |
| :--- | :--- |
| `gold_churn_summary` | Subscriber and churn analytics |
| `gold_usage_summary` | Usage and revenue analytics |
| `gold_ticket_summary` | Customer support analytics |
| `gold_churn_drivers` | Churn analysis by ticket and network bands |

### 6.1 Subscriber Reconciliation

**Expected:**
* Silver valid subscribers = `857`
* Gold churn summary total subscribers = `857`
* Gold churn drivers total subscribers = `857`

```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.silver_subscribers) AS silver_subscribers,

    (SELECT SUM(total_subscribers)
     FROM telecom.default.gold_churn_summary) AS gold_churn_summary,

    (SELECT SUM(total_subscribers)
     FROM telecom.default.gold_churn_drivers) AS gold_churn_drivers;
```

### 6.2 Churn Reconciliation

**Expected:** Churned subscribers = `152`

```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.silver_subscribers
     WHERE subscriber_status = 'CHURNED') AS silver_churned,

    (SELECT SUM(churned_subscribers)
     FROM telecom.default.gold_churn_summary) AS gold_churned;
```

### 6.3 Usage Reconciliation

**Expected:** Usage records = `4,693` subscriber-months

```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.silver_usage) AS silver_usage,

    (SELECT SUM(usage_subscribers)
     FROM telecom.default.gold_usage_summary) AS gold_usage;
```

### 6.4 Revenue Reconciliation

**Expected:** Total revenue = `₹2,695,923.73`

```sql
SELECT
    (SELECT ROUND(SUM(bill_amount), 2)
     FROM telecom.default.silver_usage) AS silver_revenue,

    (SELECT ROUND(SUM(total_revenue), 2)
     FROM telecom.default.gold_usage_summary) AS gold_revenue;
```

### 6.5 Ticket Reconciliation

**Expected:** Total tickets = `1,239`

```sql
SELECT
    (SELECT COUNT(*)
     FROM telecom.default.silver_tickets) AS silver_tickets,

    (SELECT SUM(total_tickets)
     FROM telecom.default.gold_ticket_summary) AS gold_tickets;
```

## 7. Gold Business Metric Validation

| Business Metric | Expected Value |
| :--- | :--- |
| **Total Subscribers** | 857 |
| **Active Subscribers** | 705 |
| **Churned Subscribers** | 152 |
| **Overall Churn Rate** | 17.74% |
| **Total Usage Records** | 4,693 |
| **Total Revenue** | ₹2,695,923.73 |
| **Overall ARPU** | ₹574.46 |
| **Total Data Usage** | 271,904.86 GB |
| **Total Dropped Calls** | 12,155 |
| **Total Support Tickets** | 1,239 |
| **Resolved Tickets** | 1,022 |
| **Open Tickets** | 102 |
| **Escalated Tickets** | 115 |

## 8. Final Reconciliation Summary

| Layer | Validation | Expected Result |
| :--- | :--- | :--- |
| **Source** | Four CSV files | 6,998 records |
| **Bronze** | Raw ingestion | 6,998 records |
| **Silver Valid** | Trusted records | 6,794 records |
| **Silver Rejected** | Rejected records | 204 records |
| **Silver Reconciliation** | Valid + Rejected | 6,998 records |
| **Gold Churn** | Subscriber reconciliation | 857 subscribers |
| **Gold Churn** | Churn reconciliation | 152 subscribers |
| **Gold Usage** | Usage reconciliation | 4,693 records |
| **Gold Revenue** | Revenue reconciliation | ₹2,695,923.73 |
| **Gold Tickets** | Ticket reconciliation | 1,239 tickets |

## 9. Acceptance Criteria

| Check | Expected Result |
| :--- | :--- |
| **Source to Bronze** | All source records are ingested |
| **Bronze to Silver** | Every record is classified as valid or rejected |
| **Data quality** | All applicable validation rules are applied |
| **Duplicate handling** | Every duplicate-key occurrence is rejected |
| **Rejection tracking** | Rejected records contain validation reasons |
| **Subscriber reconciliation** | 857 subscribers |
| **Churn reconciliation** | 152 churned subscribers |
| **Usage reconciliation** | 4,693 subscriber-months |
| **Revenue reconciliation** | ₹2,695,923.73 |
| **Ticket reconciliation** | 1,239 tickets |
| **Gold tables** | All four analytics tables exist |

## 10. Final Conclusion

The reconciliation process verifies the completeness and consistency of the Telecom Subscriber Usage & Churn Analytics pipeline.

All source records are accounted for across Bronze and Silver, and only validated Silver records are promoted to Gold analytics. The final Gold metrics match the corresponding Silver-level totals, ensuring reliable subscriber churn, usage, revenue, and customer support reporting.