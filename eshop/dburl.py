"""Builds the Supabase database URL from simple .env values."""
import os
from urllib.parse import quote_plus


def build_database_url():
    # 1) A full DATABASE_URL (e.g. set on Vercel) wins, unless it is the unusable direct host / a placeholder
    url = os.environ.get('DATABASE_URL', '').strip()
    if url.startswith(('postgres://', 'postgresql://')) and 'PASTE' not in url and '[' not in url:
        return url

    # 2) Otherwise build the Session pooler URL (IPv4 compatible) from parts
    ref = os.environ.get('SUPABASE_PROJECT_REF', '').strip()
    password = os.environ.get('SUPABASE_DB_PASSWORD', '')
    region = os.environ.get('SUPABASE_REGION', 'ap-southeast-1').strip()
    prefix = os.environ.get('SUPABASE_POOLER_PREFIX', 'aws-0').strip()
    port = os.environ.get('SUPABASE_POOLER_PORT', '5432').strip()
    if ref and password:
        return (f'postgresql://postgres.{ref}:{quote_plus(password)}'
                f'@{prefix}-{region}.pooler.supabase.com:{port}/postgres')

    return ''  # empty -> settings falls back to SQLite
