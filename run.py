import duckdb, re
db=duckdb.connect('zippto.duckdb')
for name,f in [('raw','orders'),('stores','stores'),('customers','customers'),('rider','cost_rider_by_hour'),('experiment','experiment_assignment')]:
    opt=", types={'created_at':'VARCHAR'}" if name=='raw' else ''
    db.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM read_csv_auto('data/{f}.csv'{opt})")
db.execute(open('sql/01_clean.sql').read())
for q in re.split(r'(?m)^-- ',open('sql/02_questions.sql').read())[1:]:
    label,sql=q.split('\n',1); print(label, db.execute(sql).fetchall())
