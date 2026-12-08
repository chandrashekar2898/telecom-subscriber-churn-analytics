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




@dp.materialized_view(name="silver_tickets_validated")
def silver_tickets_validated():


    df = spark.read.table("bronze_tickets")


    df = clean_text(
        df,
        [
            "ticket_id",
            "subscriber_id",
            "category",
            "priority",
            "ticket_status"
        ]
    )


    df = (
        df
        .withColumn("category", F.upper("category"))
        .withColumn("priority", F.upper("priority"))
        .withColumn("ticket_status", F.upper("ticket_status"))
    )


    df = to_date_safe(df, "created_date", "yyyy-MM-dd")
    df = to_number_safe(df, "resolution_hours", "double")


    df = add_duplicate_rule(df, "ticket_id")


    rules = [
        (
            F.col("ticket_id").isNotNull() &
            (F.col("ticket_id") != ""),
            "MISSING_TICKET_ID"
        ),
        (
            F.col("subscriber_id").isNotNull() &
            (F.col("subscriber_id") != ""),
            "MISSING_SUBSCRIBER_ID"
        ),
        (
            F.col("created_date").isNotNull() &
            (F.col("created_date") <= F.current_date()),
            "INVALID_CREATED_DATE"
        ),
        (
            F.col("category").isin(
                "BILLING",
                "NETWORK",
                "DEVICE",
                "PLAN_CHANGE",
                "OTHER"
            ),
            "INVALID_CATEGORY"
        ),
        (
            F.col("priority").isin(
                "LOW",
                "MEDIUM",
                "HIGH"
            ),
            "INVALID_PRIORITY"
        ),
        (
            F.col("ticket_status").isin(
                "OPEN",
                "RESOLVED",
                "ESCALATED"
            ),
            "INVALID_TICKET_STATUS"
        ),
        (
            (
                (F.col("ticket_status") == "RESOLVED") &
                F.col("resolution_hours").isNotNull() &
                (F.col("resolution_hours") >= 0)
            ) |
            (
                F.col("ticket_status").isin(
                    "OPEN",
                    "ESCALATED"
                ) &
                F.col("resolution_hours").isNull()
            ),
            "TICKET_STATUS_MISMATCH"
        ),
        (
            F.col("duplicate_count") == 1,
            "DUPLICATE_TICKET_ID"
        )
    ]


    return add_validation(df, rules)




@dp.materialized_view(name="silver_tickets")
def silver_tickets():


    return (
        spark.read.table("silver_tickets_validated")
        .filter(F.col("record_status") == "VALID")
        .drop(
            "record_status",
            "validation_reason",
            "duplicate_count"
        )
    )




@dp.materialized_view(name="silver_tickets_rejected")
def silver_tickets_rejected():


    df = (
        spark.read.table("silver_tickets_validated")
        .filter(F.col("record_status") == "REJECTED")
    )


    return add_rejection_metadata(df)
