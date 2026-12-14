# Databricks notebook source
# ILIA POC - simulação BI-12724 (PecaProduto / E-SALES)
# Staging: lê o lote da landing (Parquet gerado pelo ADF), tipa, deduplica e grava Delta em staging.
# Tudo na pasta ilia/ de cada container do datalakeqa01. Não lê nem escreve fora dela.

# COMMAND ----------

dbutils.widgets.text("conta", "datalakeqa01")  # só o lake de QA
dbutils.widgets.text("run_id", "")           # pipeline().RunId do ADF
dbutils.widgets.text("chave", "")            # colunas da chave, separadas por vírgula (lacuna 1)

conta = dbutils.widgets.get("conta").strip()
run_id = dbutils.widgets.get("run_id")
chave = [c.strip() for c in dbutils.widgets.get("chave").split(",") if c.strip()]

if not run_id or not chave:
    raise ValueError("run_id e chave são obrigatórios")
if conta != "datalakeqa01":
    raise ValueError("A simulação só pode usar o lake de QA (datalakeqa01)")

def caminho(container, rel):
    # Cada camada é um container; a simulação fica sempre na pasta ilia/ dele.
    return f"abfss://{container}@{conta}.dfs.core.windows.net/ilia/{rel}"

landing = caminho("01-landing", f"esales/pecaproduto/run_id={run_id}")
staging = caminho("02-staging", "esales/pecaproduto")

# COMMAND ----------

from pyspark.sql import functions as F, Window

df = spark.read.parquet(landing)
qtd_landing = df.count()

faltando = [c for c in chave + ["dataCriacaoObjeto", "dataAtualizacao"] if c not in df.columns]
if faltando:
    raise ValueError(f"Colunas ausentes no lote: {faltando}")

df = (df
      .withColumn("_watermark", F.coalesce(F.col("dataAtualizacao"), F.col("dataCriacaoObjeto")))
      .withColumn("_run_id", F.lit(run_id))
      .withColumn("_ingestao_utc", F.current_timestamp()))

# Deduplica dentro do lote: fica a versão mais recente de cada chave.
w = Window.partitionBy(*chave).orderBy(F.col("_watermark").desc_nulls_last())
df = df.withColumn("_rn", F.row_number().over(w)).filter("_rn = 1").drop("_rn")

nulos_chave = df.filter(" OR ".join(f"`{c}` IS NULL" for c in chave)).count()
if nulos_chave:
    raise ValueError(f"{nulos_chave} registros com chave nula no lote {run_id}")

# COMMAND ----------

# Idempotente: reexecutar o mesmo run_id substitui só a partição desse lote.
(df.write.format("delta")
   .mode("overwrite")
   .option("replaceWhere", f"_run_id = '{run_id}'")
   .partitionBy("_run_id")
   .save(staging))

dbutils.notebook.exit(str({"run_id": run_id, "landing": qtd_landing, "staging": df.count()}))
