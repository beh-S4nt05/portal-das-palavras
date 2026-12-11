#!/usr/bin/env python3
"""Valida claim exclusivo com dois workers e Gemini falso; sem tokens reais."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Lock
from uuid import uuid4
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'projeto'/'backend'))
from app.contracts import ExtraGenerationRequest, Theme
from app.editorial import extra_fallback
from app.domain_service import PortalBusinessService
from app.storage import Wallet,make_session_factory

class GeradorFalso:
    def __init__(self):
        self.started=Event();self.release=Event();self.calls=0;self.lock=Lock()
    def generate(self, theme, reference=None):
        with self.lock: self.calls+=1
        self.started.set()
        if not self.release.wait(4): raise AssertionError('Tempo excedido')
        return extra_fallback(theme)

with TemporaryDirectory() as tmp:
    sessions=make_session_factory('sqlite:///'+str(Path(tmp)/'demo.db'),create_schema=True)
    with sessions() as db,db.begin(): db.add(Wallet(identity_id='teste',balance=2,reserved=0))
    fake=GeradorFalso()
    a=PortalBusinessService(sessions,generator=fake)
    b=PortalBusinessService(sessions,generator=fake)
    op=a.extra('teste',uuid4(),ExtraGenerationRequest(theme=Theme.paz))
    with ThreadPoolExecutor(max_workers=2) as pool:
        first=pool.submit(a.process_generation,op.generation_id)
        assert fake.started.wait(4)
        second=pool.submit(b.process_generation,op.generation_id).result(timeout=4)
        fake.release.set()
        result=first.result(timeout=4)
    assert second.state=='PENDING' and result.state=='SUCCEEDED'
    assert fake.calls==1
    assert b.wallet('teste').balance==1 and b.wallet('teste').reserved==0
    print('Claim concorrente: 1 chamada simulada; 1 débito; saldo correto')
