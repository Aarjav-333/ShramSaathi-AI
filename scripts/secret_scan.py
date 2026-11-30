"""Scan tracked/staged source and every commit blob without printing secret values."""
import re
import subprocess
from pathlib import Path

PATTERNS=[rb'AIza[0-9A-Za-z_-]{30,}',rb'gh[pousr]_[A-Za-z0-9]{30,}',rb'sk-[A-Za-z0-9_-]{25,}',rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',rb'AKIA[0-9A-Z]{16}',rb'npg_[A-Za-z0-9]{12,}',rb'postgres(?:ql)?(?:\+psycopg)?://[^\s:/]+:[^\s@]+@']
def git(*args): return subprocess.check_output(['git',*args],stderr=subprocess.DEVNULL)
def main():
    findings=[];checked=0
    for name in git('ls-files','--cached','-z').decode().split('\0'):
        if not name: continue
        p=Path(name)
        if (p.name.startswith('.env') and p.name != '.env.example') or p.suffix in ('.db','.sqlite','.pem','.key') or any(part in p.parts for part in ('node_modules','.venv','.vercel','tmp','data','recordings')):
            findings.append(name+' (forbidden tracked artifact)')
        if p.is_file():
            checked+=1
            content=p.read_bytes()
            if any(re.search(pattern,content) for pattern in PATTERNS): findings.append(name+' (credential pattern)')
    try: objects=git('rev-list','--objects','--all').decode().splitlines()
    except subprocess.CalledProcessError: objects=[]
    historical=0
    for obj in objects:
        oid=obj.split()[0]
        if git('cat-file','-t',oid).strip()!=b'blob':continue
        historical+=1
        content=git('cat-file','-p',oid)
        if any(re.search(pattern,content) for pattern in PATTERNS):findings.append('history blob '+oid)
    print(f'Scanned {checked} tracked files and {historical} historical blobs. Findings: {len(findings)}')
    for item in findings:print(item)
    if findings:raise SystemExit(1)
if __name__=='__main__':main()
