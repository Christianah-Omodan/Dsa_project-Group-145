# Failure demo and recovery

## What I did
1. Put a wrong password in `.env` (warehouse).
2. Ran `python src\main.py`.

## What happened
- The pipeline retried the connection 3 times, waiting 5 seconds between attempts.
- It then stopped with `PIPELINE FAILED` and exit code 1.
- The error was written to `logs/pipeline.log`.
- No watermark was advanced, so no data was lost.

## Recovery
1. Restored the correct password in `.env`.
2. Ran `python src\main.py` again.
3. All 7 tables loaded successfully and `pipeline_run_log` shows status `success`.
4. Duplicate checks passed (row counts equal distinct IDs).


  