#!/usr/bin/env python3
"""Delegação auditável Antigravity -> Codex CLI.

A extensão IDE e o CLI compartilham login, mas NÃO a mesma conversa.
O Codex atua em uma cópia sanitizada do workspace; nunca escreve diretamente
no projeto real. Implementações retornam um patch para revisão pelo Antigravity.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / '.agentes' / 'codex'
EXCLUDED_DIRS = {
    '.git', '.agentes', '.venv', '.venv-portal', 'venv', '__pycache__',
    '.pytest_cache', '.mypy_cache', '.gradle', '.idea', 'build', 'dist',
    'node_modules', '.next', '.codex', 'dados_reservados', 'capturas',
    'previews', 'preview', 'backups', 'prototipos', '.terraform',
}
EXCLUDED_FILES = {
    'local.properties', 'secrets.properties', 'google-services.json',
    'auth.json', 'credentials.json', 'biblia_licenciada.json',
    'letras_hinos_aprovadas.json', 'indices_hinarios_aprovados.json',
    'indices_hinarios_referencia.json',
}
EXCLUDED_EXTS = {
    '.key', '.pem', '.p12', '.pfx', '.keystore', '.jks', '.sqlite',
    '.sqlite3', '.db', '.db-wal', '.db-shm', '.dump', '.backup', '.zip',
    '.apk', '.aab', '.jar', '.class', '.png', '.jpg', '.jpeg', '.gif', '.pdf',
    '.webp', '.log', '.lockb', '.exe', '.bin', '.so', '.dll',
}
PATCH_EXTS = {
    '.py', '.kt', '.kts', '.md', '.toml', '.yaml', '.yml', '.json',
    '.sh', '.gradle', '.xml', '.txt', '.properties', '.cfg', '.ini',
}
SECRET_PATTERNS = [
    re.compile(rb'AIza[A-Za-z0-9_-]{32,}'),
    re.compile(rb'github_pat_[A-Za-z0-9_]{24,}'),
    re.compile(rb'ghp_[A-Za-z0-9_]{24,}'),
    re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    re.compile(rb'sup_sk_(?:test|live)_[A-Za-z0-9]{20,}'),
    re.compile(rb'(?i)(?:api_key|secret_key|access_token)\s*[:=]\s*[\"\']?[A-Za-z0-9_-]{28,}'),
]
JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'tarefa': {'type': 'string'},
        'decisao': {'type': 'string', 'enum': ['APROVAR', 'CORRIGIR', 'BLOQUEAR']},
        'resumo': {'type': 'string'},
        'achados': {
            'type': 'array',
            'items': {
                'type': 'object',
                'properties': {
                    'severidade': {'type': 'string', 'enum': ['critica', 'alta', 'media', 'baixa']},
                    'arquivo': {'type': 'string'},
                    'descricao': {'type': 'string'},
                    'correcao': {'type': 'string'},
                },
                'required': ['severidade', 'arquivo', 'descricao', 'correcao'],
                'additionalProperties': False,
            },
        },
        'testes_sugeridos': {'type': 'array', 'items': {'type': 'string'}},
        'proxima_acao': {'type': 'string'},
    },
    'required': ['tarefa', 'decisao', 'resumo', 'achados', 'testes_sugeridos', 'proxima_acao'],
    'additionalProperties': False,
}


def safe_rel(path: Path) -> bool:
    if any(part in EXCLUDED_DIRS or part.startswith('.venv') for part in path.parts):
        return False
    name = path.name.lower()
    if name in EXCLUDED_FILES or name.startswith('.env'):
        return False
    if path.suffix.lower() in EXCLUDED_EXTS:
        return False
    if name.startswith('id_rsa') or name.startswith('id_ed25519'):
        return False
    return True


def make_snapshot(source: Path, target: Path) -> dict[str, bytes]:
    """Copia somente arquivos regulares, com triagem de segredos e tamanho."""
    initial: dict[str, bytes] = {}
    total_bytes = 0
    for file in sorted(source.rglob('*')):
        if file.is_symlink() or not file.is_file():
            continue
        rel = file.relative_to(source)
        if not safe_rel(rel):
            continue
        size = file.stat().st_size
        if size > 1_000_000:
            continue
        total_bytes += size
        if total_bytes > 60_000_000:
            raise RuntimeError('Workspace excede limite de 60 MB para delegação')
        blob = file.read_bytes()
        if any(pattern.search(blob) for pattern in SECRET_PATTERNS):
            raise RuntimeError(f'Possível segredo no arquivo {rel}; delegação bloqueada')
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)
        initial[rel.as_posix()] = blob
    if not initial:
        raise RuntimeError('Não há arquivos seguros para o snapshot')
    return initial


def generated_changes(initial: dict[str, bytes], target: Path) -> tuple[list[str], str]:
    """Retorna patch textual revisável. Não altera o workspace de origem."""
    current: dict[str, bytes] = {}
    for file in sorted(target.rglob('*')):
        if file.is_symlink() or not file.is_file():
            continue
        rel = file.relative_to(target)
        if not safe_rel(rel):
            continue
        if file.stat().st_size > 1_000_000:
            continue
        current[rel.as_posix()] = file.read_bytes()
    paths = sorted(set(initial) | set(current))
    changed: list[str] = []
    patch: list[str] = []
    for path in paths:
        old = initial.get(path)
        new = current.get(path)
        if old == new:
            continue
        p = Path(path)
        # Não aceitar alterações em instruções de agentes nem em manifests.
        if p.name in {'AGENTS.md', 'MANIFESTO_SHA256.txt'}:
            continue
        if p.suffix.lower() not in PATCH_EXTS and p.name not in {'.gitignore', '.env.example'}:
            continue
        try:
            old_lines = (old or b'').decode('utf-8').splitlines(keepends=True)
            new_lines = (new or b'').decode('utf-8').splitlines(keepends=True)
        except UnicodeDecodeError:
            continue
        if new is not None and any(pattern.search(new) for pattern in SECRET_PATTERNS):
            raise RuntimeError(f'Possível segredo no resultado Codex: {path}')
        changed.append(path)
        patch += list(difflib.unified_diff(
            old_lines, new_lines,
            fromfile=f'a/{path}' if old is not None else '/dev/null',
            tofile=f'b/{path}' if new is not None else '/dev/null',
            n=3,
        ))
        if len(changed) > 40:
            raise RuntimeError('Muitos arquivos alterados: revisão manual obrigatória')
    return changed, ''.join(patch)


def cli_environment() -> dict[str, str]:
    # A autenticação Codex vem do login local compartilhado com a extensão.
    # Não herdar chave Gemini/SumUp/infraestrutura para o processo de revisão.
    blocked = re.compile(r'(?:KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|GEMINI|SUMUP|PAYPAL|DATABASE_URL|POSTGRES)', re.I)
    return {key: value for key, value in os.environ.items() if not blocked.search(key)}


def cmd_doctor(codex_bin: str) -> int:
    if not shutil.which(codex_bin) and not Path(codex_bin).is_file():
        print('BLOQUEADO: Codex CLI não encontrado. A extensão IDE isoladamente não expõe uma interface de comando.')
        print('O agente Antigravity pode instalar no usuário: npm install -g @openai/codex')
        return 2
    for args in (['--version'], ['login', 'status']):
        try:
            proc = subprocess.run([codex_bin, *args], capture_output=True, text=True,
                                  timeout=20, env=cli_environment())
        except (OSError, subprocess.TimeoutExpired) as exc:
            print('BLOQUEADO:', exc)
            return 2
        print(('OK' if proc.returncode == 0 else 'BLOQUEADO'), ': codex', ' '.join(args))
        if proc.returncode != 0:
            print('Autentique uma única vez com codex login (conta ChatGPT/OpenAI, não Gemini).')
            return 2
    return 0


def load_task(args: argparse.Namespace) -> str:
    if args.arquivo:
        path = Path(args.arquivo).resolve()
        if not path.is_file() or path.stat().st_size > 50_000:
            raise RuntimeError('Arquivo da tarefa ausente ou muito grande')
        message = path.read_text(encoding='utf-8')
    else:
        message = args.tarefa
    if not message or not message.strip():
        raise RuntimeError('É necessário informar --tarefa ou --arquivo')
    if len(message) > 50_000:
        raise RuntimeError('Tarefa excede limite de tamanho')
    return message.strip()


def run_task(args: argparse.Namespace) -> int:
    task = load_task(args)
    mode = args.comando
    if cmd_doctor(args.codex) != 0:
        return 2
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    run_id = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
    report_dir = OUTPUT_DIR / run_id
    report_dir.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='portal-codex-sandbox-') as temp:
        snap = Path(temp) / 'workspace'
        snap.mkdir()
        original = make_snapshot(ROOT, snap)
        schema_path = Path(temp) / 'schema.json'
        schema_path.write_text(json.dumps(JSON_SCHEMA, ensure_ascii=False), encoding='utf-8')
        result_path = Path(temp) / 'resposta.json'
        header = (
            'Você é o Codex, agente independente para o projeto Portal das Palavras. '
            'Trabalhe somente no snapshot isolado, sem segredos. '
            'Não envie push, não faça deploy, não realize cobranças nem chamadas Gemini reais. '
            'Mantenha pt-BR e o contrato existente. '\
            'Leia AGENTS.md e os documentos aplicáveis. '\
            'Não invente execução de testes. '\
        )
        if mode == 'revisar':
            header += (
                'Faça auditoria SOMENTE LEITURA. Não modifique arquivos. '\
                'Analise arquivos, testes e contratos; classifique achados com referências objetivas. '\
            )
        else:
            header += (
                'Implemente a tarefa NO SNAPSHOT isolado e rode testes possíveis. '\
                'Suas alterações serão exportadas como PATCH e NÃO serão aplicadas automaticamente. '\
                'Não altere AGENTS.md nem MANIFESTO_SHA256.txt. '\
            )
        prompt = header + '\nTAREFA RECEBIDA DO ANTIGRAVITY:\n' + task
        sandbox_mode = 'read-only' if mode == 'revisar' else 'workspace-write'
        cmd = [
            args.codex, 'exec', '-C', str(snap), '--skip-git-repo-check',
            '--ephemeral', '--sandbox', sandbox_mode,
            '--output-schema', str(schema_path),
            '--output-last-message', str(result_path), '-',
        ]
        (report_dir / 'tarefa.txt').write_text(task + '\n', encoding='utf-8')
        try:
            result = subprocess.run(cmd, input=prompt, text=True, capture_output=True,
                                    timeout=args.timeout, env=cli_environment())
        except subprocess.TimeoutExpired:
            (report_dir / 'erro.txt').write_text('Codex não terminou no prazo; nenhuma alteração aplicada\n', encoding='utf-8')
            print('BLOQUEADO: limite de tempo. Relatório:', report_dir)
            return 3
        except OSError as exc:
            (report_dir / 'erro.txt').write_text(str(exc), encoding='utf-8')
            print('BLOQUEADO:', exc)
            return 3
        (report_dir / 'log.stderr.txt').write_text(result.stderr[-30000:], encoding='utf-8')
        (report_dir / 'log.stdout.txt').write_text(result.stdout[-30000:], encoding='utf-8')
        if result.returncode != 0 or not result_path.exists():
            print('BLOQUEADO: Codex retornou falha. Logs:', report_dir)
            return 3
        try:
            payload = json.loads(result_path.read_text(encoding='utf-8'))
            if payload.get('decisao') not in ('APROVAR', 'CORRIGIR', 'BLOQUEAR'):
                raise ValueError('decisao inválida')
        except (ValueError, OSError) as exc:
            print('BLOQUEADO: resposta não estruturada:', exc)
            return 3
        (report_dir / 'resposta.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        modified: list[str] = []
        patch = ''
        if mode == 'implementar':
            modified, patch = generated_changes(original, snap)
            (report_dir / 'alteracoes.patch').write_text(patch, encoding='utf-8')
        summary = {
            'id': run_id,
            'modo': mode,
            'decisao_codex': payload['decisao'],
            'arquivos_alterados_no_snapshot': modified,
            'patch_gerado': bool(patch),
            'aplicado_no_projeto_real': False,
            'requer_revisao_antigravity': True,
        }
        (report_dir / 'resultado_execucao.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'relatorio': str(report_dir), **summary}, ensure_ascii=False, indent=2))
        return 0 if payload['decisao'] == 'APROVAR' else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Ponte segura Antigravity -> Codex CLI (não controla chat da extensão)')
    parser.add_argument('--codex', default=os.environ.get('PORTAL_CODEX_BIN', 'codex'), help='Binário da CLI')
    sub = parser.add_subparsers(dest='comando', required=True)
    sub.add_parser('diagnosticar', help='Confere CLI e autenticação')
    for name in ('revisar', 'implementar'):
        p = sub.add_parser(name, help='Envia tarefa ao Codex em snapshot isolado')
        group = p.add_mutually_exclusive_group(required=True)
        group.add_argument('--tarefa')
        group.add_argument('--arquivo')
        p.add_argument('--timeout', type=int, default=900)
    args = parser.parse_args(argv)
    try:
        if args.comando == 'diagnosticar':
            return cmd_doctor(args.codex)
        return run_task(args)
    except (RuntimeError, OSError) as exc:
        print('BLOQUEADO:', exc, file=sys.stderr)
        return 3


if __name__ == '__main__':
    raise SystemExit(main())
