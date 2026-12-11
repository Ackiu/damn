"""Run:  python check_db.py   (never prints your password)"""
import os, socket
from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / '.env', override=True)
from eshop.dburl import build_database_url

url = build_database_url()
if not url:
    raise SystemExit('X Open .env and fill SUPABASE_DB_PASSWORD (your database password).')
u = urlparse(url)
print('host:', u.hostname, '| port:', u.port, '| user:', u.username)
if u.hostname.startswith('db.'):
    raise SystemExit('X Direct host (IPv6 only). Use the pooler: remove DATABASE_URL from .env.')
try:
    socket.getaddrinfo(u.hostname, u.port, socket.AF_INET)
except socket.gaierror as e:
    raise SystemExit(f'X host does not resolve: {e}  -> check SUPABASE_REGION / prefix, or run find_region.py')
import psycopg2
try:
    psycopg2.connect(url, connect_timeout=10).close()
    print('OK connected to Supabase!  Now run: python manage.py migrate')
except Exception as e:
    m = str(e).strip()
    print('X', m)
    if 'Tenant or user not found' in m:
        print('-> wrong region. Run: python find_region.py')
    if 'password authentication failed' in m:
        print('-> wrong password. Supabase > Project Settings > Database > Reset database password')
