import os
import subprocess
from pathlib import Path

def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip() or f"Command failed: {' '.join(cmd)}")
    return p.stdout.strip()

project = Path("lab5_dbt")
if project.exists():
    for root, dirs, files in os.walk(project, topdown=False):
        for f in files:
            Path(root, f).unlink()
        for d in dirs:
            Path(root, d).rmdir()
    project.rmdir()

run(["dbt", "init", "lab5_dbt", "--skip-profile-setup"])
os.chdir(project)

profiles_dir = Path.home() / ".dbt"
profiles_dir.mkdir(parents=True, exist_ok=True)

profiles_yml = profiles_dir / "profiles.yml"
profiles_yml.write_text(
    """
lab5_dbt:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: lab5.duckdb
      threads: 1
""".lstrip(),
    encoding="utf-8"
)

seeds_dir = Path("seeds")
seeds_dir.mkdir(exist_ok=True)
Path("seeds/students.csv").write_text(
    "id,name,hours,score\n1,Aysel,2,95\n2,Elvin,4,88\n3,Nigar,3,91\n4,Murad,6,78\n5,Leyla,5,84\n",
    encoding="utf-8"
)

Path("dbt_project.yml").write_text(
    """
name: 'lab5_dbt'
version: '1.0.0'
config-version: 2

profile: 'lab5_dbt'

model-paths: ["models"]
seed-paths: ["seeds"]
test-paths: ["tests"]

models:
  lab5_dbt:
    +materialized: view
""".lstrip(),
    encoding="utf-8"
)

models_dir = Path("models")
models_dir.mkdir(exist_ok=True)

models_schema = models_dir / "schema.yml"
models_schema.write_text(
    """
version: 2

models:
  - name: stg_students
    description: "Seed-dən gələn tələbə məlumatları"
    columns:
      - name: id
        tests:
          - not_null
          - unique
      - name: score
        tests:
          - not_null
""".lstrip(),
    encoding="utf-8"
)

Path("models/stg_students.sql").write_text(
    """
select
  cast(id as int) as id,
  trim(name) as name,
  cast(hours as double) as hours,
  cast(score as double) as score
from {{ ref('students') }}
""".lstrip(),
    encoding="utf-8"
)

Path("models/students_report.sql").write_text(
    """
select
  case
    when score >= 90 then 'A'
    when score >= 80 then 'B'
    when score >= 70 then 'C'
    else 'D'
  end as grade,
  count(*) as cnt,
  round(avg(score), 2) as avg_score,
  round(avg(hours), 2) as avg_hours
from {{ ref('stg_students') }}
group by 1
order by 1
""".lstrip(),
    encoding="utf-8"
)

run(["dbt", "seed"])
run(["dbt", "run"])
run(["dbt", "test"])

print(run(["dbt", "ls"]))
print(run(["dbt", "show", "--select", "students_report"]))
