from pathlib import Path

dags_dir = Path("dags")
dags_dir.mkdir(exist_ok=True)

dag_file = dags_dir / "lab6_simple_dag.py"
dag_file.write_text(
    """
from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

def extract(**context):
    data = "id,name,score\\n1,Aysel,95\\n2,Elvin,88\\n3,Nigar,91\\n"
    context["ti"].xcom_push(key="raw_csv", value=data)

def transform(**context):
    raw = context["ti"].xcom_pull(key="raw_csv", task_ids="extract")
    lines = raw.strip().split("\\n")
    header = lines[0]
    rows = lines[1:]
    cleaned = [header]
    for r in rows:
        parts = [p.strip() for p in r.split(",")]
        cleaned.append(",".join(parts))
    context["ti"].xcom_push(key="clean_csv", value="\\n".join(cleaned) + "\\n")

def load(**context):
    out_dir = "/tmp/lab6"
    out_path = f"{out_dir}/students_clean.csv"
    csv = context["ti"].xcom_pull(key="clean_csv", task_ids="transform")
    import os
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(csv)

with DAG(
    dag_id="lab6_simple_dag",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["lab6"],
) as dag:
    t1 = PythonOperator(
        task_id="extract",
        python_callable=extract,
    )

    t2 = PythonOperator(
        task_id="transform",
        python_callable=transform,
    )

    t3 = PythonOperator(
        task_id="load",
        python_callable=load,
    )

    t4 = BashOperator(
        task_id="check_output",
        bash_command="ls -lah /tmp/lab6 && echo '---' && cat /tmp/lab6/students_clean.csv",
    )

    t1 >> t2 >> t3 >> t4
""".lstrip(),
    encoding="utf-8"
)

print(str(dag_file))
print(dag_file.read_text(encoding="utf-8"))
