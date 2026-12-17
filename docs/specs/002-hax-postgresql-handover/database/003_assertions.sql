-- Run after schema + seed. All temporary rows roll back. Exceptions abort failures.
BEGIN;
DO $$
DECLARE n integer;
BEGIN
 SELECT count(*) INTO n FROM research.sample;
 IF n<>6 THEN RAISE EXCEPTION 'expected 6 synthetic samples, got %',n; END IF;
 SELECT count(*) INTO n FROM research.annotation;
 IF n<>42 THEN RAISE EXCEPTION 'expected 42 annotation cells, got %',n; END IF;
 SELECT count(*) INTO n FROM research.scenario;
 IF n<>26 THEN RAISE EXCEPTION 'expected 26 scenarios, got %',n; END IF;
 SELECT count(*) INTO n FROM research.sample WHERE NOT synthetic;
 IF n<>0 THEN RAISE EXCEPTION 'fixture must be synthetic'; END IF;
END $$;
INSERT INTO app.principal(id,subject) VALUES
 ('00000000-0000-0000-0000-000000000001','test:owner'),
 ('00000000-0000-0000-0000-000000000002','test:reviewer');
INSERT INTO app.preference(principal_id) VALUES ('00000000-0000-0000-0000-000000000001');
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM app.preference WHERE remember_presentation OR contribute_context)
 THEN RAISE EXCEPTION 'privacy preference default must be false'; END IF;
 UPDATE app.preference SET remember_presentation=true;
 IF EXISTS(SELECT 1 FROM app.preference WHERE contribute_context) THEN RAISE EXCEPTION 'remember must not enable contribution'; END IF;
END $$;
INSERT INTO app.model_bundle VALUES
 ('test-b3','B3','62-v1','ex-v1','cal-v1','local://fixture',repeat('a',64),'APPROVED','{}');
INSERT INTO app.knowledge_release VALUES
 ('test-kb','test-q',repeat('b',64),'PUBLISHED','00000000-0000-0000-0000-000000000001',
 '00000000-0000-0000-0000-000000000002','2099-01-01Z');
INSERT INTO app.snapshot VALUES
 ('00000000-0000-0000-0000-000000000003','00000000-0000-0000-0000-000000000001',
 'https://parcel.example','parcel.example',repeat('c',64),NULL,NULL,'2026-12-17Z','2099-01-01Z','{"url":true,"dom":false,"text":false}','parser-v1');
INSERT INTO app.assessment VALUES
 ('00000000-0000-0000-0000-000000000004','00000000-0000-0000-0000-000000000001',
 '00000000-0000-0000-0000-000000000003','00000000-0000-0000-0000-000000000005',
 'test-b3','test-kb','policy-v1',0.58,'B3','VERIFY',3,now());
INSERT INTO app.llm_reservation(assessment_id,owner_hash,status,prompt_version,model_version)
 VALUES('00000000-0000-0000-0000-000000000004',repeat('d',64),'RESERVED','p-v1','m-v1');
DO $$
DECLARE n integer;
BEGIN
 BEGIN
  UPDATE app.assessment SET p1=.88 WHERE id='00000000-0000-0000-0000-000000000004';
  RAISE EXCEPTION 'test failed: mutation allowed';
 EXCEPTION WHEN raise_exception THEN
  IF SQLERRM NOT LIKE 'immutable record:%' THEN RAISE; END IF;
 END;
 BEGIN
  PERFORM 1.01::app.probability;
  RAISE EXCEPTION 'test failed: invalid probability allowed';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  INSERT INTO app.evidence VALUES('00000000-0000-0000-0000-000000000004',
   '00000000-0000-0000-0000-000000000099','E01','HTML','h1[1]','masked',repeat('c',64));
  RAISE EXCEPTION 'test failed: foreign snapshot allowed';
 EXCEPTION WHEN foreign_key_violation THEN NULL; END;
 BEGIN
  INSERT INTO app.llm_reservation(assessment_id,owner_hash,status,prompt_version,model_version)
   VALUES('00000000-0000-0000-0000-000000000004',repeat('d',64),'RESERVED','p-v1','m-v1');
  RAISE EXCEPTION 'test failed: duplicate reservation allowed';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 UPDATE app.llm_reservation SET status='SENT',sent_count=1,sent_at=now()
  WHERE assessment_id='00000000-0000-0000-0000-000000000004' AND status='RESERVED' AND sent_count=0;
 GET DIAGNOSTICS n=ROW_COUNT;
 IF n<>1 THEN RAISE EXCEPTION 'first claim failed'; END IF;
 UPDATE app.llm_reservation SET status='SENT',sent_count=1,sent_at=now()
  WHERE assessment_id='00000000-0000-0000-0000-000000000004' AND status='RESERVED' AND sent_count=0;
 GET DIAGNOSTICS n=ROW_COUNT;
 IF n<>0 THEN RAISE EXCEPTION 'second send claim allowed'; END IF;
 DELETE FROM app.assessment WHERE id='00000000-0000-0000-0000-000000000004';
 SELECT count(*) INTO n FROM app.llm_reservation WHERE assessment_id='00000000-0000-0000-0000-000000000004';
 IF n<>1 THEN RAISE EXCEPTION 'deletion reset LLM budget'; END IF;
 BEGIN
  INSERT INTO app.knowledge_release VALUES('bad-self-review','q',repeat('b',64),'APPROVED',
   '00000000-0000-0000-0000-000000000001','00000000-0000-0000-0000-000000000001','2099-01-01Z');
  RAISE EXCEPTION 'test failed: self review allowed';
 EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
ROLLBACK;
