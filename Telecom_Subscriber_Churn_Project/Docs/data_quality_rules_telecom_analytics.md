# Data Quality Rules – Telecom Subscriber Usage & Churn Analytics

## 1. Purpose

This document defines the data quality rules applied to the four telecom source datasets before using them for subscriber usage, revenue, customer support, and churn analytics.

The objective is to identify missing values, duplicate records, invalid dates, incorrect statuses, and invalid numerical values.

* **Bronze Layer:** Preserves the original source data.
* **Silver Layer:** Standardizes, validates, and separates records into valid and rejected datasets.

---

## 2. Source Datasets

| Source File | Bronze Table | Primary Key |
| :--- | :--- | :--- |
| `plans.csv` | `bronze_plans` | `plan_id` |
| `subscribers.csv` | `bronze_subscribers` | `subscriber_id` |
| `usage.csv` | `bronze_usage` | `usage_id` |
| `tickets.csv` | `bronze_tickets` | `ticket_id` |

---

## 3. Standardization Rules

| Field | Standardization Rule |
| :--- | :--- |
| All text fields | Remove leading and trailing spaces |
| `plan_name` | Convert to title case |
| `subscriber_name` | Convert to title case |
| `region` | Convert to title case |
| `plan_type` | Convert to uppercase |
| `gender` | Convert to uppercase |
| `subscriber_status` | Convert to uppercase |
| `churn_reason` | Convert to uppercase |
| `category` | Convert to uppercase |
| `priority` | Convert to uppercase |
| `ticket_status` | Convert to uppercase |
| Date columns | Convert to `DATE` using safe date conversion |
| Numerical columns | Convert to appropriate numeric types using safe casting |
| Invalid conversions | Convert to `NULL` and reject through validation |

> **Note:** Expected date format is `yyyy-MM-dd`.

---

## 4. Validation Rules

### 4.1 Plans Dataset

| Validation Rule | Rejection Reason Code |
| :--- | :--- |
| `plan_id` must not be empty | `MISSING_PLAN_ID` |
| `plan_name` must not be empty | `MISSING_PLAN_NAME` |
| `plan_type` must be `PREPAID` or `POSTPAID` | `INVALID_PLAN_TYPE` |
| `monthly_fee` must be greater than zero | `INVALID_MONTHLY_FEE` |
| `data_limit_gb` must be greater than zero | `INVALID_DATA_LIMIT` |
| `voice_limit_minutes` must not be negative | `INVALID_VOICE_LIMIT` |
| `contract_months` must not be negative | `INVALID_CONTRACT_MONTHS` |
| `plan_id` must be unique | `DUPLICATE_PLAN_ID` |

---

### 4.2 Subscribers Dataset

| Validation Rule | Rejection Reason Code |
| :--- | :--- |
| `subscriber_id` must not be empty | `MISSING_SUBSCRIBER_ID` |
| `subscriber_name` must not be empty | `MISSING_SUBSCRIBER_NAME` |
| `gender` must be `MALE`, `FEMALE`, or `OTHER` | `INVALID_GENDER` |
| `region` must not be empty | `MISSING_REGION` |
| `plan_id` must not be empty | `MISSING_PLAN_ID` |
| `activation_date` must be valid and not in the future | `INVALID_ACTIVATION_DATE` |
| `subscriber_status` must be `ACTIVE` or `CHURNED` | `INVALID_SUBSCRIBER_STATUS` |
| Status must match `churn_date` | `CHURN_STATUS_MISMATCH` |
| `churn_reason` must be empty or one of the five valid reasons | `INVALID_CHURN_REASON` |
| `subscriber_id` must be unique | `DUPLICATE_SUBSCRIBER_ID` |

#### Churn Status Validation

| Subscriber Status | Required Condition |
| :--- | :--- |
| `CHURNED` | `churn_date` must exist and be on or after `activation_date` |
| `ACTIVE` | `churn_date` must be empty |

#### Valid Churn Reasons
* `PRICE`
* `NETWORK_QUALITY`
* `COMPETITOR_OFFER`
* `POOR_SERVICE`
* `RELOCATION`

---

### 4.3 Usage Dataset

| Validation Rule | Rejection Reason Code |
| :--- | :--- |
| `usage_id` must not be empty | `MISSING_USAGE_ID` |
| `subscriber_id` must not be empty | `MISSING_SUBSCRIBER_ID` |
| `usage_month` must be a valid date | `INVALID_USAGE_MONTH` |
| `data_used_gb` must not be negative | `INVALID_DATA_USED` |
| `voice_minutes` must not be negative | `INVALID_VOICE_MINUTES` |
| `sms_count` must not be negative | `INVALID_SMS_COUNT` |
| `dropped_calls` must not be negative | `INVALID_DROPPED_CALLS` |
| `bill_amount` must not be negative | `INVALID_BILL_AMOUNT` |
| `usage_id` must be unique | `DUPLICATE_USAGE_ID` |

---

### 4.4 Tickets Dataset

| Validation Rule | Rejection Reason Code |
| :--- | :--- |
| `ticket_id` must not be empty | `MISSING_TICKET_ID` |
| `subscriber_id` must not be empty | `MISSING_SUBSCRIBER_ID` |
| `created_date` must be valid and not in the future | `INVALID_CREATED_DATE` |
| `category` must be `BILLING`, `NETWORK`, `DEVICE`, `PLAN_CHANGE`, or `OTHER` | `INVALID_CATEGORY` |
| `priority` must be `LOW`, `MEDIUM`, or `HIGH` | `INVALID_PRIORITY` |
| `ticket_status` must be `OPEN`, `RESOLVED`, or `ESCALATED` | `INVALID_TICKET_STATUS` |
| Status must match `resolution_hours` | `TICKET_STATUS_MISMATCH` |
| `ticket_id` must be unique | `DUPLICATE_TICKET_ID` |

#### Ticket Status Validation

| Ticket Status | Required Condition |
| :--- | :--- |
| `RESOLVED` | `resolution_hours` must exist and must not be negative |
| `OPEN` | `resolution_hours` must be empty |
| `ESCALATED` | `resolution_hours` must be empty |

---

## 5. Duplicate Handling

Duplicate records are identified using their business keys:
* `plan_id`
* `subscriber_id`
* `usage_id`
* `ticket_id`

> **Policy:** When a key appears more than once, **every occurrence is rejected**. No duplicate occurrence is silently retained.

---

## 6. Valid and Rejected Records

Each source dataset produces three Silver datasets:
1. **Validated staging table:** Contains all records with validation results.
2. **Valid table:** Contains records that pass all validation rules.
3. **Rejected table:** Contains records that fail one or more validation rules.

Rejected records contain the following metadata columns:
* `validation_reason`
* `record_status`
* `rejected_timestamp`

> If a record fails multiple rules, all applicable reason codes are stored in `validation_reason`, separated by semicolons (`;`).

---

## 7. Important Business Validation

* Active subscribers must not have a churn date.
* Churned subscribers must have a valid churn date.
* Resolved tickets must have a resolution time.
* Open and escalated tickets must not have a resolution time.
* Usage and billing values must not be negative.
* Invalid and duplicate records must not enter trusted analytics.

---

## 8. Acceptance Criteria

| Check | Expected Result |
| :--- | :--- |
| **Standardization** | Text values are cleaned and standardized |
| **Data types** | Dates and numeric columns have correct types |
| **Duplicate detection** | All duplicate-key occurrences are rejected |
| **Validation** | All invalid records are identified |
| **Rejection reasons** | Every rejected record has applicable reason codes |
| **Valid records** | Only records passing validation are retained |
| **Reconciliation** | $\text{Bronze} = \text{Silver Valid} + \text{Silver Rejected}$ |

> **Important:** Silver validation checks the format and business rules specified above. Referential integrity between subscriber and plan IDs is not enforced in Silver in this project; unmatched records are identified through Gold left joins and may appear under `UNKNOWN` groups.