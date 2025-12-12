from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression

spark = SparkSession.builder.appName("Lab4_SparkSQL_ML").getOrCreate()

data = [
    (1, "Aysel", 2.0, 95.0),
    (2, "Elvin", 4.0, 88.0),
    (3, "Nigar", 3.0, 91.0),
    (4, "Murad", 6.0, 78.0),
    (5, "Leyla", 5.0, 84.0),
    (6, "Kamran", 7.0, 73.0),
    (7, "Aynur", 8.0, 70.0),
    (8, "Orxan", 1.0, 97.0),
]
df = spark.createDataFrame(data, ["id", "name", "hours", "score"])

df.createOrReplaceTempView("students")

spark.sql("""
SELECT
  id, name, hours, score
FROM students
ORDER BY score DESC
""").show()

spark.sql("""
SELECT
  ROUND(AVG(score), 2) AS avg_score,
  MIN(score) AS min_score,
  MAX(score) AS max_score,
  COUNT(*) AS n
FROM students
""").show()

spark.sql("""
SELECT
  CASE
    WHEN score >= 90 THEN 'A'
    WHEN score >= 80 THEN 'B'
    WHEN score >= 70 THEN 'C'
    ELSE 'D'
  END AS grade,
  COUNT(*) AS cnt,
  ROUND(AVG(score), 2) AS avg_in_grade
FROM students
GROUP BY
  CASE
    WHEN score >= 90 THEN 'A'
    WHEN score >= 80 THEN 'B'
    WHEN score >= 70 THEN 'C'
    ELSE 'D'
  END
ORDER BY grade
""").show()

assembler = VectorAssembler(inputCols=["hours"], outputCol="features")
ml_df = assembler.transform(df).select(col("features"), col("score").alias("label"))

train, test = ml_df.randomSplit([0.8, 0.2], seed=42)

lr = LinearRegression(featuresCol="features", labelCol="label", maxIter=50, regParam=0.0, elasticNetParam=0.0)
model = lr.fit(train)

pred = model.transform(test)
pred.select("features", "label", "prediction").show()

print("coef:", model.coefficients)
print("intercept:", model.intercept)
print("rmse:", model.summary.rootMeanSquaredError)
print("r2:", model.summary.r2)

spark.stop()
