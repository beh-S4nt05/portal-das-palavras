#!/usr/bin/env python3
"""Valida letras fornecidas pelo usuário para importação local ao Android.

Não obtém, baixa nem certifica direitos autorais e não publica a saída.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

GRUPOS = {"HARPA", "CANTOR", "HCC"}


def validar(entrada: Path, catalogo: Path) -> list[dict]:
    if entrada.stat().st_size > 5_000_000:
        raise ValueError("Arquivo de letras deve ter no máximo 5 MB")
    dados = json.loads(entrada.read_text('utf8'))
    indices = json.loads(catalogo.read_text('utf8'))
    if not isinstance(dados, list) or not (1 <= len(dados) <= 1662):
        raise ValueError("Esperada lista de 1 até 1662 letras")
    if not isinstance(indices, list):
        raise ValueError("Índice deve ser uma lista")
    keys = {(x['hinario'], x['numero']) for x in indices}
    resultado = []
    usados = set()
    for i, item in enumerate(dados, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Letra {i} inválida")
        hinario = item.get('hinario')
        numero = item.get('numero')
        texto = item.get('letra')
        creditos = item.get('creditos', [])
        if hinario not in GRUPOS or not isinstance(numero, int) or isinstance(numero, bool):
            raise ValueError(f"Identificador inválido para letra {i}")
        if (hinario, numero) not in keys:
            raise ValueError(f"Hino ausente do catálogo: {hinario}:{numero}")
        if (hinario, numero) in usados:
            raise ValueError(f"Hino duplicado: {hinario}:{numero}")
        usados.add((hinario, numero))
        if not isinstance(texto, str) or not (8 <= len(texto.strip()) <= 30_000):
            raise ValueError(f"Letra vazia ou excessiva: {hinario}:{numero}")
        if not isinstance(creditos, list) or len(creditos) > 12 or any(not isinstance(c, str) or len(c)>250 for c in creditos):
            raise ValueError(f"Créditos inválidos para {hinario}:{numero}")
        resultado.append({'hinario':hinario,'numero':numero,'letra':texto.strip(),'creditos':creditos})
    return resultado


def main() -> None:
    parser=argparse.ArgumentParser(description="Validar letras de hinos para uso pessoal no Android")
    parser.add_argument('--letras',type=Path,required=True)
    parser.add_argument('--indices',type=Path,required=True)
    parser.add_argument('--saida',type=Path,help='Salvar cópia validada para importação pessoal (não publicar)')
    args=parser.parse_args()
    validos=validar(args.letras,args.indices)
    print(f"{len(validos)} letras válidas para importação local")
    for grupo,quant in sorted(Counter(x['hinario'] for x in validos).items()):
        print(f"{grupo}: {quant}")
    if args.saida:
        args.saida.parent.mkdir(parents=True,exist_ok=True)
        args.saida.write_text(json.dumps(validos,ensure_ascii=False,indent=2),encoding='utf8')
        print(f"Arquivo pessoal pronto: {args.saida}")
    print('Validação estrutural concluída: este programa NÃO verifica licenças de distribuição.')

if __name__ == '__main__':
    main()
