# Databricks notebook source
# ILIA POC - simulação BI-12724 (PecaProduto / E-SALES)
# Curated: aplica o lote de staging com MERGE pela chave (insere novos, atualiza alterados)
# e só então avança o watermark. Tudo na pasta ilia/ dos containers do datalakeqa01.

# COMMAND ----------

dbutils.widgets.text("conta", "datalakeqa01")
dbutils.widgets.text("run_id", "")
dbutils.widgets.text("chave", "")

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

staging = caminho("02-staging", "esales/pecaproduto")
curated = caminho("03-curated", "esales/pecaproduto")
watermark_path = caminho("05-system", "watermark/esales_pecaproduto.json")

# COMMAND ----------

import json
from delta.tables import DeltaTable
from pyspark.sql import functions as F

lote = spark.read.format("delta").load(staging).filter(F.col("_run_id") == run_id)
qtd_lote = lote.count()

if qtd_lote == 0:
    dbutils.notebook.exit(json.dumps({"run_id": run_id, "lote": 0, "watermark": None}))

if not DeltaTable.isDeltaTable(spark, curated):
    lote.limit(0).write.format("delta").save(curated)

alvo = DeltaTable.forPath(spark, curated)
cond = " AND ".join(f"t.`{c}` = s.`{c}`" for c in chave)

# Só sobrescreve se a versão do lote for mais nova (reprocessar lote antigo não regride o dado).
(alvo.alias("t")
     .merge(lote.alias("s"), cond)
     .whenMatchedUpdateAll(condition="s._watermark >= t._watermark OR t._watermark IS NULL")
     .whenNotMatchedInsertAll()
     .execute())

# COMMAND ----------

# Validações mínimas: sem chave duplicada em curated.
dup = (spark.read.format("delta").load(curated)
       .groupBy(*chave).count().filter("count > 1").count())
if dup:
    raise ValueError(f"{dup} chaves duplicadas em curated após o lote {run_id}")

novo_wm = lote.agg(F.max("_watermark")).first()[0]

# Watermark avança só depois do MERGE com sucesso.
anterior = None
try:
    anterior = json.loads(dbutils.fs.head(watermark_path)).get("watermark")
except Exception:
    pass
wm = max([v for v in [anterior, str(novo_wm) if novo_wm else None] if v]) if (anterior or novo_wm) else None
dbutils.fs.put(watermark_path, json.dumps({"watermark": wm, "run_id": run_id}), overwrite=True)

dbutils.notebook.exit(json.dumps({"run_id": run_id, "lote": qtd_lote, "watermark": wm}))
