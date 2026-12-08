from pyspark import pipelines as dp


from pyspark.sql import functions as F


from telecom_silver_sdp import (
    add_duplicate_rule,
    add_rejection_metadata,
    add_validation,
    clean_text,
    to_number_safe
)




@dp.materialized_view(name="silver_plans_validated")
def silver_plans_validated():


    df = spark.read.table("bronze_plans")


    df = clean_text(
        df,
        [
            "plan_id",
            "plan_name",
            "plan_type"
        ]
    )


    df = (
        df
        .withColumn("plan_name", F.initcap("plan_name"))
        .withColumn("plan_type", F.upper("plan_type"))
    )


    for column_name in [
        "monthly_fee",
        "data_limit_gb"
    ]:


        df = to_number_safe(df, column_name, "double")


    for column_name in [
        "voice_limit_minutes",
        "contract_months"
    ]:


        df = to_number_safe(df, column_name, "int")


    df = add_duplicate_rule(df, "plan_id")


    rules = [
        (
            F.col("plan_id").isNotNull() &
            (F.col("plan_id") != ""),
            "MISSING_PLAN_ID"
        ),
        (
            F.col("plan_name").isNotNull() &
            (F.col("plan_name") != ""),
            "MISSING_PLAN_NAME"
        ),
        (
            F.col("plan_type").isin(
                "PREPAID",
                "POSTPAID"
            ),
            "INVALID_PLAN_TYPE"
        ),
        (
            F.col("monthly_fee").isNotNull() &
            (F.col("monthly_fee") > 0),
            "INVALID_MONTHLY_FEE"
        ),
        (
            F.col("data_limit_gb").isNotNull() &
            (F.col("data_limit_gb") > 0),
            "INVALID_DATA_LIMIT"
        ),
        (
            F.col("voice_limit_minutes").isNotNull() &
            (F.col("voice_limit_minutes") >= 0),
            "INVALID_VOICE_LIMIT"
        ),
        (
            F.col("contract_months").isNotNull() &
            (F.col("contract_months") >= 0),
            "INVALID_CONTRACT_MONTHS"
        ),
        (
            F.col("duplicate_count") == 1,
            "DUPLICATE_PLAN_ID"
        )
    ]


    return add_validation(df, rules)




@dp.materialized_view(name="silver_plans")
def silver_plans():


    return (
        spark.read.table("silver_plans_validated")
        .filter(F.col("record_status") == "VALID")
        .drop(
            "record_status",
            "validation_reason",
            "duplicate_count"
        )
    )




@dp.materialized_view(name="silver_plans_rejected")
def silver_plans_rejected():


    df = (
        spark.read.table("silver_plans_validated")
        .filter(F.col("record_status") == "REJECTED")
    )


    return add_rejection_metadata(df)
