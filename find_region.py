"""Finds your Supabase region automatically. Reads the password from .env."""
import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg2

load_dotenv(Path(__file__).resolve().parent / '.env', override=True)
ref = os.environ['SUPABASE_PROJECT_REF']
pw = os.environ.get('SUPABASE_DB_PASSWORD', '')
if not pw:
    raise SystemExit('X Fill SUPABASE_DB_PASSWORD in .env first.')
REGIONS = ["ap-southeast-1","ap-northeast-1","ap-northeast-2","ap-south-1","ap-southeast-2",
           "eu-central-1","eu-central-2","eu-west-1","eu-west-2","eu-west-3","eu-north-1",
           "us-east-1","us-east-2","us-west-1","us-west-2","ca-central-1","sa-east-1"]
for prefix in ("aws-0", "aws-1"):
    for r in REGIONS:
        host = f"{prefix}-{r}.pooler.supabase.com"
        try:
            psycopg2.connect(host=host, port=5432, dbname="postgres",
                             user=f"postgres.{ref}", password=pw, connect_timeout=6).close()
            print(f"\nFOUND!  Put these in .env:\nSUPABASE_REGION={r}\nSUPABASE_POOLER_PREFIX={prefix}")
            raise SystemExit
        except psycopg2.OperationalError as e:
            if 'password authentication failed' in str(e):
                print(f"\nRight region ({prefix}-{r}) but the PASSWORD is wrong.\n"
                      f"Put in .env:\nSUPABASE_REGION={r}\nSUPABASE_POOLER_PREFIX={prefix}\n"
                      "and reset the password in Supabase > Project Settings > Database.")
                raise SystemExit
            print('no:', host)
print('Nothing matched. Check that the project is not paused and the project ref is correct.')
