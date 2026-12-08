from pyspark import pipelines as dp


from pyspark.sql import functions as F


from telecom_silver_sdp import (
    add_duplicate_rule,
    add_rejection_metadata,
    add_validation,
    clean_text,
    to_date_safe,
    to_number_safe
)




@dp.materialized_view(name="silver_usage_validated")
def silver_usage_validated():


    df = spark.read.table("bronze_usage")


    df = clean_text(
        df,
        [
            "usage_id",
            "subscriber_id"
        ]
    )


    df = to_date_safe(df, "usage_month", "yyyy-MM-dd")


    for column_name in [
        "data_used_gb",
        "bill_amount"
    ]:


        df = to_number_safe(df, column_name, "double")


    for column_name in [
        "voice_minutes",
        "sms_count",
        "dropped_calls"
    ]:


        df = to_number_safe(df, column_name, "int")


    df = add_duplicate_rule(df, "usage_id")


    rules = [
        (
            F.col("usage_id").isNotNull() &
            (F.col("usage_id") != ""),
            "MISSING_USAGE_ID"
        ),
        (
            F.col("subscriber_id").isNotNull() &
            (F.col("subscriber_id") != ""),
            "MISSING_SUBSCRIBER_ID"
        ),
        (
            F.col("usage_month").isNotNull(),
            "INVALID_USAGE_MONTH"
        ),
        (
            F.col("data_used_gb").isNotNull() &
            (F.col("data_used_gb") >= 0),
            "INVALID_DATA_USED"
        ),
        (
            F.col("voice_minutes").isNotNull() &
            (F.col("voice_minutes") >= 0),
            "INVALID_VOICE_MINUTES"
        ),
        (
            F.col("sms_count").isNotNull() &
            (F.col("sms_count") >= 0),
            "INVALID_SMS_COUNT"
        ),
        (
            F.col("dropped_calls").isNotNull() &
            (F.col("dropped_calls") >= 0),
            "INVALID_DROPPED_CALLS"
        ),
        (
            F.col("bill_amount").isNotNull() &
            (F.col("bill_amount") >= 0),
            "INVALID_BILL_AMOUNT"
        ),
        (
            F.col("duplicate_count") == 1,
            "DUPLICATE_USAGE_ID"
        )
    ]


    return add_validation(df, rules)




@dp.materialized_view(name="silver_usage")
def silver_usage():


    return (
        spark.read.table("silver_usage_validated")
        .filter(F.col("record_status") == "VALID")
        .drop(
            "record_status",
            "validation_reason",
            "duplicate_count"
        )
    )




@dp.materialized_view(name="silver_usage_rejected")
def silver_usage_rejected():


    df = (
        spark.read.table("silver_usage_validated")
        .filter(F.col("record_status") == "REJECTED")
    )


    return add_rejection_metadata(df)
