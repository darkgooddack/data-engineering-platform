
import os
import logging

from pyspark.sql import SparkSession
from pyspark.sql.functions import date_format


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


TABLES = {
    "customers": None,
    "geolocation": None,
    "orders": ["order_purchase_year", "order_purchase_month"],
    "order_items": None,
    "order_payments": None,
    "order_reviews": ["review_year", "review_month"],
    "products": None,
    "sellers": None,
    "category_translation": None,
}


def create_spark_session():
    return (
        SparkSession.builder
        .appName("PostgreSQL-to-SILO-Bronze")
        .config(
            "spark.hadoop.fs.s3a.endpoint",
            f"http://{os.environ['MINIO__ENDPOINT']}",
        )
        .config(
            "spark.hadoop.fs.s3a.access.key",
            os.environ["MINIO__ACCESS_KEY"],
        )
        .config(
            "spark.hadoop.fs.s3a.secret.key",
            os.environ["MINIO__SECRET_KEY"],
        )
        .config(
            "spark.hadoop.fs.s3a.path.style.access",
            "true",
        )
        .config(
            "spark.hadoop.fs.s3a.connection.ssl.enabled",
            "false",
        )
        .config(
            "spark.hadoop.fs.s3a.impl",
            "org.apache.hadoop.fs.s3a.S3AFileSystem",
        )
        .config(
            "spark.hadoop.fs.s3a.aws.credentials.provider",
            "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider",
        )
        .config(
            "spark.sql.parquet.compression.codec",
            "snappy",
        )
        .getOrCreate()
    )


def read_postgres_table(spark, table_name):
    jdbc_url = (
        f"jdbc:postgresql://"
        f"{os.environ['POSTGRES__HOST']}:"
        f"{os.environ.get('POSTGRES__PORT', '5432')}/"
        f"{os.environ['POSTGRES__DATABASE']}"
    )

    return (
        spark.read
        .format("jdbc")
        .option("url", jdbc_url)
        .option("dbtable", table_name)
        .option("user", os.environ["POSTGRES__USER"])
        .option("password", os.environ["POSTGRES__PASSWORD"])
        .option("driver", "org.postgresql.Driver")
        .option("fetchsize", "10000")
        .load()
    )


def prepare_partition_columns(df, table_name):
    if table_name == "orders":
        df = (
            df
            .withColumn(
                "order_purchase_year",
                date_format("order_purchase_timestamp", "yyyy"),
            )
            .withColumn(
                "order_purchase_month",
                date_format("order_purchase_timestamp", "MM"),
            )
        )

    elif table_name == "order_reviews":
        df = (
            df
            .withColumn(
                "review_year",
                date_format("review_creation_date", "yyyy"),
            )
            .withColumn(
                "review_month",
                date_format("review_creation_date", "MM"),
            )
        )

    return df


def write_bronze(df, table_name, partition_columns):
    bucket = os.environ.get("MINIO__BUCKET", "olist")
    output_path = f"s3a://{bucket}/bronze/{table_name}"

    writer = (
        df.write
        .mode("overwrite")
        .format("parquet")
        .option("compression", "snappy")
    )

    if partition_columns:
        writer = writer.partitionBy(*partition_columns)

    writer.save(output_path)

    logger.info(
        "Successfully written table %s to %s",
        table_name,
        output_path,
    )


def main():
    spark = create_spark_session()

    try:
        for table_name, partition_columns in TABLES.items():
            logger.info("Starting table: %s", table_name)

            df = read_postgres_table(spark, table_name)

            df = prepare_partition_columns(df, table_name)

            row_count = df.count()

            logger.info(
                "Table %s contains %s rows",
                table_name,
                row_count,
            )

            write_bronze(
                df,
                table_name,
                partition_columns,
            )

            logger.info("Finished table: %s", table_name)

        logger.info("All tables successfully loaded into Bronze.")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
