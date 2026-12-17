\set ON_ERROR_STOP on
BEGIN;
DO $$
DECLARE n int; v text; b int;
BEGIN
 SELECT id INTO v FROM benchmark_runs ORDER BY created DESC LIMIT 1;
 SELECT count(*) INTO n FROM historical_simulation_runs WHERE run=v AND model='D' AND stage IN ('10','25','41','60') AND trials=50000 AND training_end<season;
 IF n<>80 THEN RAISE EXCEPTION 'missing checkpoints'; END IF;
 SELECT count(*) INTO n FROM historical_team_snapshots WHERE run=v AND stage IN ('10','25','41','60');
 IF n<>2400 THEN RAISE EXCEPTION 'team count'; END IF;
 SELECT count(*) INTO n FROM historical_simulation_runs s WHERE run=v AND abs((SELECT sum((a->>5)::float) FROM jsonb_array_elements(s.payload->'values') a)-1)>1e-8;
 IF n<>0 THEN RAISE EXCEPTION 'title probability invariant'; END IF;
 SELECT count(*) INTO n FROM prospective_daily;
 IF n=0 THEN RAISE EXCEPTION 'prospective capture missing'; END IF;
 BEGIN
   UPDATE prospective_daily SET cutoff=0;
   RAISE EXCEPTION 'immutability missing';
 EXCEPTION WHEN raise_exception THEN
   IF SQLERRM<>'Append-only research records' THEN RAISE; END IF;
 END;
 BEGIN
   UPDATE historical_simulation_runs SET trials=1 WHERE run=v;
   RAISE EXCEPTION 'immutability missing';
 EXCEPTION WHEN raise_exception THEN
   IF SQLERRM<>'Append-only research records' THEN RAISE; END IF;
 END;
 RAISE NOTICE 'Verified % with 80 primary forecasts, 2400 team records, normalized predictions, prospective capture and write protection',v;
END $$;
ROLLBACK;
