BEGIN;
CREATE OR REPLACE VIEW historical_market_consensus AS
 SELECT id run,x->>'year' season,x->>'stage' stage,x->>'grade' quality,x->'models'->'I'->'p' proportional,x->'models'->'P'->'p' power
 FROM benchmark_runs CROSS JOIN LATERAL jsonb_array_elements(report->'rows') x WHERE x->'models' ? 'I';
CREATE OR REPLACE VIEW historical_accuracy_metrics AS
 SELECT id run,p.key stage,s.key model,s.value metrics FROM benchmark_runs
 CROSS JOIN LATERAL jsonb_each(report->'panels') p CROSS JOIN LATERAL jsonb_each(p.value->'stats') s;
CREATE OR REPLACE VIEW historical_feature_contributions AS
 SELECT id run,p.key stage,s.key variant,s.value delta FROM benchmark_runs
 CROSS JOIN LATERAL jsonb_each(report->'panels') p CROSS JOIN LATERAL jsonb_each(p.value->'contributions') s;
CREATE OR REPLACE VIEW historical_model_comparisons AS
 SELECT id run,p.key stage,p.value->'comparison' independent,p.value->'hybrid' hybrid
 FROM benchmark_runs CROSS JOIN LATERAL jsonb_each(report->'panels') p;
CREATE OR REPLACE VIEW historical_data_quality AS
 SELECT id run,x->>'year' season,x->>'stage' stage,x->>'grade' grade,x->>'age' age_hours,x->>'source' source
 FROM benchmark_runs CROSS JOIN LATERAL jsonb_array_elements(report->'rows') x;
CREATE OR REPLACE VIEW prospective_market_comparisons AS
 WITH implied AS (SELECT d.day,d.season,d.version,b->>'book' book,q.key team,(r->>'title')::float model_p,
 CASE WHEN q.value::float>0 THEN 100/(100+q.value::float) ELSE -q.value::float/(100-q.value::float) END raw
 FROM prospective_daily d CROSS JOIN LATERAL jsonb_array_elements(d.market) b CROSS JOIN LATERAL jsonb_each_text(b->'prices') q
 CROSS JOIN LATERAL jsonb_array_elements(data->'rows') r WHERE r->>'team'=q.key),
 normalized AS (SELECT *,raw/sum(raw) OVER(PARTITION BY season,day,version,book) market_p FROM implied)
 SELECT *,model_p-market_p gap FROM normalized;
COMMIT;
