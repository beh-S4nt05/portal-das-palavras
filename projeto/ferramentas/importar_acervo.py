#!/usr/bin/env python3
"""Audita e importa arquivos autorizados para a pasta assets do Android.

NÃO declara direitos sobre fontes de terceiros. Importação exige comprovação
manual e confirmação explícita. Arquivos de prova ficam fora do Git.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'android/data/src/main/assets'


def catalogo_validado(path):
    rows = json.loads(Path(path).read_text('utf-8'))
    assert isinstance(rows,list)
    expected={'HARPA':640,'CANTOR':581,'HCC':441}
    counts=Counter()
    pairs=set()
    clean=[]
    for row in rows:
        code=row['hinario'];n=row['numero'];title=row['titulo'].strip()
        assert code in expected and isinstance(n,int) and 1<=n<=640 and 1<=len(title)<=200
        assert (code,n) not in pairs
        pairs.add((code,n));counts[code]+=1
        clean.append({'hinario':code,'numero':n,'titulo':title})
    assert dict(counts)==expected, f'Contagem inconsistente: {dict(counts)}'
    return clean


def biblia_validada(path):
    data=json.loads(Path(path).read_text('utf-8'))
    assert isinstance(data,dict) and len(data)==66
    for codigo,capitulos in data.items():
        assert len(codigo) in (3,4) and isinstance(capitulos,dict)
        for numero,versos in capitulos.items():
            assert numero.isdigit() and int(numero)>0
            assert isinstance(versos,list) and all(isinstance(x,str) and x.strip() for x in versos)
    return data


def main():
    parser=argparse.ArgumentParser(description='Preparar conteúdos licenciados para uso local')
    parser.add_argument('tipo',choices=['hinarios','biblia'])
    parser.add_argument('--entrada',required=True,type=Path)
    parser.add_argument('--comprovante',type=Path,help='Arquivo local com comprovação da licença')
    parser.add_argument('--confirmar-direitos',action='store_true')
    args=parser.parse_args()
    data=catalogo_validado(args.entrada) if args.tipo=='hinarios' else biblia_validada(args.entrada)
    print(f'Estrutura aprovada: {len(data)} registros-raiz')
    if not args.confirmar_direitos or not args.comprovante or not args.comprovante.is_file():
        print('Importação bloqueada: é necessário conferir e documentar os direitos. Nenhum arquivo copiado.')
        return 2
    ASSETS.mkdir(parents=True,exist_ok=True)
    destino=ASSETS / ('indices_hinarios_aprovados.json' if args.tipo=='hinarios' else 'biblia_licenciada.json')
    if destino.exists():
        raise RuntimeError('Arquivo já existe; revisão manual obrigatória antes de substituir')
    destino.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Conteúdo importado SOMENTE para a cópia local: {destino}')
    return 0

if __name__=='__main__':
    sys.exit(main())
