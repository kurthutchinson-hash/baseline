BEGIN;
CREATE TABLE IF NOT EXISTS benchmark_runs (
 id text PRIMARY KEY, created timestamptz NOT NULL DEFAULT now(), model_version text NOT NULL,
 input_hash text NOT NULL, trials int NOT NULL, provenance jsonb NOT NULL, report jsonb NOT NULL);
CREATE TABLE IF NOT EXISTS evaluation_checkpoints (
 run text REFERENCES benchmark_runs, season int, stage text, cutoff date NOT NULL, snapshot jsonb NOT NULL,
 PRIMARY KEY(run,season,stage));
CREATE TABLE IF NOT EXISTS historical_simulation_runs (
 run text, season int, stage text, model text, predicted timestamptz, training_start int, training_end int,
 trials integer, seed bigint, payload jsonb NOT NULL, PRIMARY KEY(run,season,stage,model),
 FOREIGN KEY(run,season,stage) REFERENCES evaluation_checkpoints, CHECK(training_end<season));
CREATE TABLE IF NOT EXISTS historical_actual_outcomes (
 run text REFERENCES benchmark_runs, season int, outcome jsonb, PRIMARY KEY(run,season));
CREATE TABLE IF NOT EXISTS historical_market_odds (
 run text REFERENCES benchmark_runs, board int, season int, team text, sportsbook text, market_type text,
 american numeric, decimal_odds numeric, implied double precision, normalized double precision, power double precision,
 source_url text, published timestamptz, effective timestamptz, retrieved timestamptz, source_day date, quality text,
 PRIMARY KEY(run,board,team));
CREATE OR REPLACE VIEW historical_team_snapshots AS
 SELECT run,season,stage,cutoff,t AS stats FROM evaluation_checkpoints CROSS JOIN LATERAL jsonb_array_elements(snapshot->'teams') t;
CREATE OR REPLACE VIEW historical_player_snapshots AS
 SELECT run,season,stage,cutoff,p AS stats FROM evaluation_checkpoints CROSS JOIN LATERAL jsonb_array_elements(snapshot->'players') p;
CREATE OR REPLACE VIEW historical_model_predictions AS
 SELECT run,season,stage,model,predicted,provenance->'teams'->>(i::int-1) team,
 v->0 wins,v->1 losses,v->2 conference_rank,v->3 playoffs,v->4 finals,v->5 title,
 1+(SELECT count(*) FROM jsonb_array_elements(payload->'values') q WHERE q->5>v->5) AS rank_low
 FROM historical_simulation_runs JOIN benchmark_runs ON id=run CROSS JOIN LATERAL jsonb_array_elements(payload->'values') WITH ORDINALITY z(v,i);
CREATE TABLE IF NOT EXISTS prospective_daily (
 season int, day date, captured timestamptz NOT NULL, cutoff int, version text, games int,
 data jsonb NOT NULL, availability jsonb, market jsonb, PRIMARY KEY(season,day,version));
CREATE TABLE IF NOT EXISTS prospective_checkpoints (
 season int, checkpoint int, version text, day date, PRIMARY KEY(season,checkpoint,version),
 FOREIGN KEY(season,day,version) REFERENCES prospective_daily(season,day,version));
CREATE OR REPLACE FUNCTION baseline_capture() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
 today date:=(now() AT TIME ZONE 'America/Chicago')::date;
 total int; prev int; k int; bid jsonb;
BEGIN
 IF NEW.cut < 20261001 OR NEW.cut > 20270630 THEN RETURN NEW; END IF;
 SELECT sum((r->>'gp')::int)/2 INTO total FROM jsonb_array_elements(NEW.payload->'rows') r;
 SELECT jsonb_agg(jsonb_build_object('book',book,'observed',observed,'prices',board)) INTO bid
 FROM (SELECT DISTINCT ON(book) book,observed,board FROM odds WHERE cut=NEW.cut AND observed<=now() ORDER BY book,observed DESC) latest;
 SELECT max(games) INTO prev FROM prospective_daily WHERE season=2027 AND version=NEW.version AND day<today;
 INSERT INTO prospective_daily VALUES(2027,today,now(),NEW.cut,NEW.version,total,NEW.payload,
 (SELECT jsonb_build_object('at',captured,'reports',payload) FROM feeds WHERE source='injuries' AND captured<=now() ORDER BY captured DESC LIMIT 1),bid)
 ON CONFLICT DO NOTHING;
 IF FOUND AND prev IS NOT NULL AND to_date(NEW.cut::text,'YYYYMMDD')=today-1 AND EXISTS
 (SELECT 1 FROM prospective_daily WHERE season=2027 AND version=NEW.version AND day=today-1) AND
 EXISTS(SELECT 1 FROM jobs WHERE name='scores' AND state='ok' AND (succeeded AT TIME ZONE 'America/Chicago')::date=today) THEN
 FOREACH k IN ARRAY ARRAY[10,25,41,60] LOOP
 IF prev<15*k AND total>=15*k THEN INSERT INTO prospective_checkpoints VALUES(2027,k,NEW.version,today) ON CONFLICT DO NOTHING; END IF;
 END LOOP;
 END IF;
 RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS baseline_daily_capture ON forecasts;
CREATE TRIGGER baseline_daily_capture AFTER INSERT OR UPDATE OF payload ON forecasts FOR EACH ROW EXECUTE FUNCTION baseline_capture();
CREATE OR REPLACE FUNCTION baseline_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Append-only research records'; END $$;
DO $$DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['benchmark_runs','evaluation_checkpoints','historical_simulation_runs','historical_actual_outcomes','historical_market_odds','prospective_daily','prospective_checkpoints'] LOOP
 EXECUTE format('DROP TRIGGER IF EXISTS preserve_study ON %I',t);
 EXECUTE format('CREATE TRIGGER preserve_study BEFORE UPDATE OR DELETE ON %I FOR EACH ROW EXECUTE FUNCTION baseline_immutable()',t);
 END LOOP;
END $$;
COMMIT;
