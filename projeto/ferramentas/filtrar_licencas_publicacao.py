#!/usr/bin/env python3
"""Filtra o acervo para avaliação editorial de publicação, nunca certifica direitos.

Só gera arquivo publicável de itens que têm status permitido, versão identificada,
evidência de direitos e aprovação humana registrada; não faz inferências jurídicas.
Não incorpora as letras ao projeto Android nem publica arquivos automaticamente.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

STATUS_LIBERADOS = {'dominio_publico', 'licenca_digital', 'titular_projeto'}
STATUS_CONHECIDOS = STATUS_LIBERADOS | {'pendente', 'nao_publicar'}


def filtrar(itens: list[dict]) -> tuple[list[dict], list[dict]]:
    if not isinstance(itens, list):
        raise ValueError('A entrada deve ser uma lista JSON')
    aprovados: list[dict] = []
    recusados: list[dict] = []
    usados: set[tuple[str, int]] = set()
    for index, item in enumerate(itens, 1):
        if not isinstance(item, dict):
            raise ValueError(f'Item {index} inválido')
        hinario, numero = item.get('hinario'), item.get('numero')
        if hinario not in {'HARPA','CANTOR','HCC'} or type(numero) is not int or numero < 1:
            raise ValueError(f'Identificação inválida no item {index}')
        ident = (hinario, numero)
        if ident in usados:
            raise ValueError(f'Item duplicado: {hinario} {numero}')
        usados.add(ident)
        status = item.get('status_direitos', 'pendente')
        if status not in STATUS_CONHECIDOS:
            raise ValueError(f'Status desconhecido no item {index}')
        motivo = None
        if status not in STATUS_LIBERADOS:
            motivo = 'direitos_pendentes_ou_restritos'
        else:
            # Exigências de publicação: NÃO inferir status a partir de título ou antiguidade.
            obrigatorios = ('titulo', 'letra', 'edicao_versao', 'evidencia_direitos', 'revisor', 'data_revisao')
            if any(not isinstance(item.get(k), str) or not item[k].strip() for k in obrigatorios):
                motivo = 'sem_prova_ou_revisao_humana'
            elif not isinstance(item['letra'], str) or len(item['letra'].strip()) < 8:
                motivo = 'letra_invalida'
            elif status == 'licenca_digital' and not item.get('termos_licenca'):
                motivo = 'faltam_condicoes_da_licenca'
            elif status == 'dominio_publico' and not item.get('autores_e_tradutores_verificados'):
                motivo = 'faltam_autores_e_tradutores'
        if motivo:
            recusados.append({'hinario': hinario, 'numero': numero, 'motivo': motivo})
        else:
            aprovados.append({
                'hinario': hinario,
                'numero': numero,
                'titulo': item['titulo'].strip(),
                'letra': item['letra'].strip(),
                'creditos': item.get('creditos', []),
            })
    return aprovados, recusados


def main() -> None:
    p = argparse.ArgumentParser(description='Filtra letras com revisão de direitos documentada')
    p.add_argument('--entrada', required=True, type=Path)
    p.add_argument('--saida', required=True, type=Path)
    p.add_argument('--relatorio', type=Path)
    args = p.parse_args()
    if args.entrada.stat().st_size > 20_000_000:
        raise ValueError('Arquivo excessivo')
    dados = json.loads(args.entrada.read_text(encoding='utf-8'))
    aprovados, recusados = filtrar(dados)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(aprovados, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    resumo = {'avaliados': len(dados), 'com_revisao_documentada': len(aprovados),
              'nao_incluidos': len(recusados),
              'motivos': dict(Counter(x['motivo'] for x in recusados))}
    if args.relatorio:
        args.relatorio.parent.mkdir(parents=True, exist_ok=True)
        args.relatorio.write_text(json.dumps({**resumo, 'pendencias': recusados}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(resumo, ensure_ascii=False))
    print('ATENÇÃO: filtro documental; não substitui conferência jurídica independente.')

if __name__ == '__main__':
    main()
