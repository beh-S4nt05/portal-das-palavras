#!/usr/bin/env python3
"""Triagem local de arquivos de um pacote/clone Git. Não substitui gitleaks/SAST."""
from __future__ import annotations
from pathlib import Path
import re
import sys

IGNORED_DIRS={'.git','.venv','venv','.gradle','build','.idea','__pycache__','.pytest_cache','.mypy_cache','node_modules'}
BLOCKED_DIRS={'dados_reservados','prototipos','previews','preview','capturas','screenshots','backups'}
BLOCKED_EXACT={'google-services.json','local.properties','secrets.properties','indices_hinarios_referencia.json','indices_hinarios_aprovados.json','letras_hinos_aprovadas.json','biblia_licenciada.json'}
BLOCKED_EXT={'.zip','.apk','.aab','.db','.sqlite','.sqlite3','.pem','.key','.jks','.keystore','.p12','.pfx','.dump','.backup','.bak'}
SENSITIVE_PATTERNS={
 'chave_google_api':re.compile(r'AIza[A-Za-z0-9_-]{32,}'),
 'token_github':re.compile(r'(?:ghp_|github_pat_)[A-Za-z0-9_]{24,}'),
 'chave_sumup':re.compile(r'sup_sk_(?:test|live)_[A-Za-z0-9]{20,}'),
 'chave_privada':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
 'token_stripe':re.compile(r'sk_live_[A-Za-z0-9]{20,}'),
}
def scan(root:Path)->tuple[int,int]:
    errs=[];checked=0
    for p in sorted(root.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(root)
        if any(part in IGNORED_DIRS for part in rel.parts):continue
        name=p.name.lower()
        if (any(part in BLOCKED_DIRS for part in rel.parts) or name in BLOCKED_EXACT or p.suffix.lower() in BLOCKED_EXT or (name.startswith('.env') and name!='.env.example')):
            errs.append((rel.as_posix(),'arquivo bloqueado por política'));continue
        if p.stat().st_size>1_000_000:
            errs.append((rel.as_posix(),'arquivo grande para revisão manual'));continue
        checked+=1
        if p.suffix.lower() in {'.png','.jpg','.jpeg','.gif','.ico','.webp','.so','.jar','.class','.pdf'}:continue
        try: content=p.read_text(encoding='utf8')
        except (UnicodeDecodeError,OSError):continue
        for label,regex in SENSITIVE_PATTERNS.items():
            if regex.search(content):errs.append((rel.as_posix(),'possível segredo: '+label))
    if errs:
        for path,why in errs: print('BLOQUEADO:',path,'—',why)
    else:print('OK: sem arquivos bloqueados ou padrões comuns de credenciais detectados')
    print('Arquivos inspecionados:',checked,'| ocorrências:',len(errs))
    return checked,len(errs)
if __name__=='__main__':
    target=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
    if not target.is_dir():raise SystemExit('Diretório inexistente')
    _,issues=scan(target)
    raise SystemExit(1 if issues else 0)
