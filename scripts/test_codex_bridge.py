#!/usr/bin/env python3
"""Testes locais da ponte sem autenticação nem chamadas reais ao Codex."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import textwrap
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('codex_bridge', HERE / 'codex_bridge.py')
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

class BridgeTest(unittest.TestCase):
    def test_segredos_e_artefatos_excluidos(self):
        from pathlib import Path
        self.assertFalse(bridge.safe_rel(Path('projeto/backend/.env')))
        self.assertFalse(bridge.safe_rel(Path('projeto/backend/.env.example')))
        self.assertFalse(bridge.safe_rel(Path('projeto/.venv/bin/python')))
        self.assertFalse(bridge.safe_rel(Path('.venv311/bin/python')))
        self.assertFalse(bridge.safe_rel(Path('projeto/data/private.key')))
        self.assertFalse(bridge.safe_rel(Path('projeto/android/app/build/output.apk')))
        self.assertTrue(bridge.safe_rel(Path('projeto/backend/app/main.py')))

    def test_snapshot_nao_copia_segredos(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'src'
            dst = Path(tmp) / 'snap'
            root.mkdir(); dst.mkdir()
            (root/'projeto').mkdir()
            (root/'projeto'/'app.py').write_text('print(1)\n')
            (root/'projeto'/'.env').write_text('DO_NOT_READ=1\n')
            (root/'projeto'/'password.key').write_text('sensitive')
            initial = bridge.make_snapshot(root, dst)
            self.assertEqual(set(initial), {'projeto/app.py'})
            self.assertFalse((dst/'projeto'/'.env').exists())

    def test_snapshot_rejeita_chave_google(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'src'; dst = Path(tmp)/'dst'
            root.mkdir(); dst.mkdir()
            (root/'main.py').write_text('AIza'+'A'*35)
            with self.assertRaises(RuntimeError):
                bridge.make_snapshot(root, dst)

    def test_patch_isolado(self):
        with tempfile.TemporaryDirectory() as tmp:
            snap=Path(tmp); (snap/'projeto').mkdir()
            path = snap/'projeto'/'main.py'
            path.write_text('print(2)\n')
            changed, diff=bridge.generated_changes({'projeto/main.py':b'print(1)\n'}, snap)
            self.assertEqual(changed,['projeto/main.py'])
            self.assertIn('-print(1)',diff)
            self.assertIn('+print(2)',diff)
            self.assertNotIn('+++ /dev/null',diff)

    def test_instrucoes_de_agente_nao_entram_no_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            snap=Path(tmp); (snap/'AGENTS.md').write_text('new')
            changed,diff=bridge.generated_changes({'AGENTS.md':b'old'},snap)
            self.assertEqual(changed,[]);self.assertEqual(diff,'')

    def test_ambiente_nao_herda_chaves_terceiros(self):
        with patch.dict(os.environ, {'GEMINI_API_KEY':'secret','SUMUP_API_KEY':'secret','PATH':'/usr/bin'}):
            env=bridge.cli_environment()
            self.assertNotIn('GEMINI_API_KEY',env)
            self.assertNotIn('SUMUP_API_KEY',env)
            self.assertIn('PATH',env)

    def test_execucao_com_cli_simulada_gera_relatorio_e_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'workspace'; (root/'scripts').mkdir(parents=True)
            (root/'projeto').mkdir()
            (root/'projeto'/'main.py').write_text('print(1)\n')
            cli=Path(tmp)/'fake_codex'
            cli.write_text(textwrap.dedent('''\
                #!/usr/bin/env python3
                import json, pathlib, sys
                args=sys.argv[1:]
                if args==['--version']:
                    print('codex-test 0'); sys.exit(0)
                if args==['login','status']:
                    sys.exit(0)
                out=pathlib.Path(args[args.index('--output-last-message')+1])
                cwd=pathlib.Path(args[args.index('-C')+1])
                if 'workspace-write' in args:
                    (cwd/'projeto'/'main.py').write_text('print(2)\\n')
                payload={'tarefa':'Teste','decisao':'APROVAR','resumo':'Teste simulado',
                  'achados':[],'testes_sugeridos':[],'proxima_acao':'Revisar patch'}
                out.write_text(json.dumps(payload))
                print(json.dumps(payload))
            '''))
            cli.chmod(0o700)
            prev_root, prev_out = bridge.ROOT, bridge.OUTPUT_DIR
            try:
                bridge.ROOT=root
                bridge.OUTPUT_DIR=root/'.agentes'/'codex'
                for mode in ['revisar','implementar']:
                    args=bridge.argparse.Namespace(codex=str(cli),comando=mode,
                        tarefa='Verifique idempotência', arquivo=None, timeout=10)
                    self.assertEqual(bridge.run_task(args),0)
                reports=sorted(bridge.OUTPUT_DIR.iterdir())
                self.assertEqual(len(reports),2)
                patches=[p/'alteracoes.patch' for p in reports if (p/'alteracoes.patch').exists()]
                self.assertEqual(len(patches),1)
                self.assertIn('+print(2)',patches[0].read_text())
                self.assertEqual((root/'projeto'/'main.py').read_text(),'print(1)\n')
            finally:
                bridge.ROOT=prev_root
                bridge.OUTPUT_DIR=prev_out

if __name__=='__main__':
    unittest.main(verbosity=2)
