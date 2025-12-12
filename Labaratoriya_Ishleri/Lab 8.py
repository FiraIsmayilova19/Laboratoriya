from pathlib import Path

project = Path("lab8_pipeline")
(project / "dags").mkdir(parents=True, exist_ok=True)

(project / "dags" / "lab8_end_to_end_pipeline.py").write_text(
    """
from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

bootstrap = "localhost:9092"
topic = "lab8_events"

with DAG(
    dag_id="lab8_end_to_end_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["lab8"],
) as dag:
    produce = BashOperator(
        task_id="produce_to_kafka",
        bash_command=f"""
python - << 'PY'
import json, time
from kafka import KafkaProducer
producer = KafkaProducer(
  bootstrap_servers="{bootstrap}",
  value_serializer=lambda v: json.dumps(v).encode("utf-8")
)
for i in range(1, 21):
  producer.send("{topic}", {{"id": i, "value": i*i, "ts": int(time.time())}})
producer.flush()
producer.close()
print("produced 20 messages")
PY
""",
    )

    spark_job = BashOperator(
        task_id="spark_consume_and_aggregate",
        bash_command=f"""
spark-submit - << 'PY'
import json
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, sum as Fsum, count as Fcount
from pyspark.sql.types import StructType, StructField, LongType

spark = SparkSession.builder.appName("lab8_spark_kafka").getOrCreate()

schema = StructType([
  StructField("id", LongType(), True),
  StructField("value", LongType(), True),
  StructField("ts", LongType(), True),
])

df = (
  spark.read
    .format("kafka")
    .option("kafka.bootstrap.servers", "{bootstrap}")
    .option("subscribe", "{topic}")
    .option("startingOffsets", "earliest")
    .option("endingOffsets", "latest")
    .load()
)

parsed = (
  df.selectExpr("CAST(value AS STRING) AS json_str")
    .select(from_json(col("json_str"), schema).alias("d"))
    .select("d.*")
)

agg = parsed.agg(
  Fcount("*").alias("n_messages"),
  Fsum("value").alias("sum_value"),
)

out = "/tmp/lab8_result"
agg.coalesce(1).write.mode("overwrite").json(out)

print("written:", out)
spark.stop()
PY
""",
    )

    check = BashOperator(
        task_id="check_result",
        bash_command="""
ls -lah /tmp/lab8_result && echo '---' && cat /tmp/lab8_result/*.json
""",
    )

    produce >> spark_job >> check
""".lstrip(),
    encoding="utf-8"
)

print(str(project / "dags" / "lab8_end_to_end_pipeline.py"))
print((project / "dags" / "lab8_end_to_end_pipeline.py").read_text(encoding="utf-8"))
