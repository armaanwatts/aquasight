"""Hosting policy for the non-commercial public demonstration, never emergency use."""
import os


def serverless():
    return os.getenv('VERCEL') == '1' or os.getenv('AQUASIGHT_HOSTED_DEMO') == 'true'


def signing_key():
    value = os.getenv('AQUASIGHT_SESSION_SECRET', '')
    if serverless() and len(value.encode()) < 32:
        raise RuntimeError('AQUASIGHT_SESSION_SECRET must contain at least 32 bytes for hosted demo sessions')
    return value.encode() if value else None
