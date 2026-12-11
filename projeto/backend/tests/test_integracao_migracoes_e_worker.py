"""Migração real Alembic para SQLite temporário e recuperação de gerações pendentes."""
from datetime import datetime, timezone
from pathlib import Path
import os
import sqlite3
import subprocess
import sys
from uuid import uuid4

from sqlalchemy import select
from app.contracts import ExtraGenerationRequest, Theme
from app.domain_service import PortalBusinessService
from app.editorial import extra_fallback
from app.storage import Generation, LedgerEntry, Wallet, make_session_factory
from app.worker import process_pending


class GeradorDeTeste:
    def __init__(self): self.calls=0
    def generate(self,theme,reference=None):
        self.calls+=1
        return extra_fallback(theme)


def test_alembic_aplica_migracao_e_preserva_integridade(tmp_path):
    backend=Path(__file__).resolve().parents[1]
    db=tmp_path/'migrada.db'
    env={**os.environ,'DATABASE_URL':'sqlite:///'+str(db),'APP_ENV':'test',
         'BILLING_MODE':'disabled','PROVIDER_MODE':'disabled'}
    cmd=[sys.executable,'-m','alembic','-c',str(backend/'alembic.ini'),'upgrade','head']
    process = subprocess.run(cmd[:-1] + ["0002"], cwd=backend, env=env,
                             capture_output=True, text=True, timeout=30)
    assert process.returncode == 0, process.stderr
    with sqlite3.connect(db) as con:
        con.execute("INSERT INTO wallets (identity_id, balance, reserved) VALUES ('legado', 5, 2)")
    for _ in range(2):
        process=subprocess.run(cmd,cwd=backend,env=env,capture_output=True,text=True,timeout=30)
        assert process.returncode==0,process.stderr
    with sqlite3.connect(db) as con:
        names={x[0] for x in con.execute('SELECT name FROM sqlite_master WHERE type="table"')}
        assert {'wallets','purchases','generations','credit_ledger','daily_cards','alembic_version'}<=names
        assert con.execute('SELECT version_num FROM alembic_version').fetchone()[0]=='0003'
        assert con.execute("SELECT balance, reserved, reversal_debt FROM wallets WHERE identity_id='legado'").fetchone() == (5, 2, 0)
        # Garante que o SGBD também recusa saldo negativo, independentemente da API.
        import pytest
        with pytest.raises(sqlite3.IntegrityError):
            con.execute('INSERT INTO wallets (identity_id,balance,reserved) VALUES (?,?,?)',('teste',-1,0))
        with pytest.raises(sqlite3.IntegrityError):
            con.execute("UPDATE wallets SET reversal_debt=-1 WHERE identity_id='legado'")


def test_worker_reprocessa_pendente_uma_vez(tmp_path):
    sessions=make_session_factory('sqlite:///'+str(tmp_path/'worker.db'),create_schema=True)
    with sessions() as db,db.begin(): db.add(Wallet(identity_id='usuario',balance=2,reserved=0))
    generator=GeradorDeTeste()
    service=PortalBusinessService(sessions,generator=generator,
        clock=lambda:datetime(2026,11,24,tzinfo=timezone.utc))
    generation=service.extra('usuario',uuid4(),ExtraGenerationRequest(theme=Theme.paz))
    assert generation.state=='PENDING'
    assert service.wallet('usuario').reserved==1
    assert process_pending(service)==1
    assert process_pending(service)==0
    assert generator.calls==1
    assert service.wallet('usuario').balance==1
    assert service.wallet('usuario').reserved==0
    with sessions() as db:
        assert len(db.scalars(select(LedgerEntry)).all())==1


def test_reinicio_servico_mantem_operacao_sem_duplicidade(tmp_path):
    url='sqlite:///'+str(tmp_path/'recovery.db')
    sessions=make_session_factory(url,create_schema=True)
    with sessions() as db,db.begin(): db.add(Wallet(identity_id='u',balance=1,reserved=0))
    gen1=GeradorDeTeste()
    service=PortalBusinessService(sessions,generator=gen1)
    key=uuid4()
    op=service.extra('u',key,ExtraGenerationRequest(theme=Theme.esperanca))
    sessions2=make_session_factory(url)
    restarted=PortalBusinessService(sessions2,generator=gen1)
    assert restarted.extra('u',key,ExtraGenerationRequest(theme=Theme.esperanca)).generation_id==op.generation_id
    assert process_pending(restarted)==1
    assert restarted.wallet('u').balance==0
    assert restarted.extra('u',key,ExtraGenerationRequest(theme=Theme.esperanca)).state=='SUCCEEDED'
    assert gen1.calls==1
