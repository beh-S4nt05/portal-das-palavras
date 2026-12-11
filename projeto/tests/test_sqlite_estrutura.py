import sqlite3
from pathlib import Path
import pytest

SQL=(Path(__file__).resolve().parents[1]/'database/android_schema_reference.sql').read_text('utf-8')

@pytest.fixture
def con():
    db=sqlite3.connect(':memory:')
    db.executescript(SQL)
    yield db
    db.close()

def test_tabelas_3fn_de_referencia(con):
    names={x[0] for x in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    assert len(names)==18
    assert {'notes','note_revisions','hymn_credits','bible_verses','wallet_cache'} <= names
    assert con.execute('PRAGMA foreign_keys').fetchone()[0] == 1

def test_nota_versoes_e_restricao_referencial(con):
    con.execute("INSERT INTO notes(id, current_revision, created_at, updated_at) VALUES ('n1', 1,'2026-11-19','2026-11-19')")
    con.execute("INSERT INTO note_revisions(note_id,revision_no,title_pt,body_pt,saved_at) VALUES ('n1',1,'Titulo','Texto','2026-11-19')")
    con.execute("UPDATE notes SET current_revision=2 WHERE id='n1'")
    con.execute("INSERT INTO note_revisions(note_id,revision_no,title_pt,body_pt,saved_at) VALUES ('n1',2,'Titulo','Texto revisado','2026-11-19')")
    assert con.execute("SELECT COUNT(*) FROM note_revisions WHERE note_id='n1'").fetchone()[0]==2
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO note_revisions(note_id,revision_no,title_pt,body_pt,saved_at) VALUES ('desconhecida',1,'x','y','2026')")
