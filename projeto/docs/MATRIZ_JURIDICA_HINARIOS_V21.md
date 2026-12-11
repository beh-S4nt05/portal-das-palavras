# Matriz jurídica dos hinários — Portal das Palavras V2.1

**Revisão documental em 24/11/2026.** Referência: legislação brasileira; não substitui parecer jurídico sobre cada edição. Nenhuma das 1.662 versões foi automaticamente considerada em domínio público.

## Regra de classificação (por letra/versão exata)

| Caso | Condição | Decisão para distribuição pública |
| --- | --- | --- |
| Domínio público | Direitos patrimoniais expirados para autor e eventuais coautores **e** para tradutor/adaptador usado; fonte e versão identificadas | Publicar com autoria e integridade |
| Licença explícita | Documento identifica titular, versão, mídia digital, reprodução e distribuição, prazo/território quando aplicáveis | Publicar seguindo a licença |
| Obra original do projeto | Titularidade e eventuais contribuições de terceiros comprovadas | Publicar conforme titularidade |
| Excerto/citação | Art. 46 III/VIII: trecho necessário, proporcional, com atribuição e finalidade compatível | Analisar caso a caso; não substituir o hinário integral por citações |
| Obra ainda protegida sem licença | Reprodução integral ou tradução protegida sem fundamento jurídico aplicável | NÃO incluir no APK/servidor público |
| Fonte não verificada | Sem autoria, edição, versão ou data suficiente | Pendente: não afirmar domínio público |
| Importação pelo usuário | Arquivo fornecido pelo próprio leitor para consulta local, sem upload ou redistribuição | Oferecer ferramenta neutra; não garantir que qualquer importação ou cópia integral seja lícita |

## Base legal precisa

- **Art. 7º, I/V/XI**: letras e traduções/adaptações podem ser protegidas como obras intelectuais.
- **Art. 8º**: títulos e dados factuais isolados, em geral, não são protegidos como obra; obras criativas e marcas requerem avaliação própria.
- **Art. 24**: direitos morais, incluindo atribuição e integridade.
- **Art. 29, I/III/IV/VI/IX**: reprodução, adaptação, tradução, distribuição e armazenamento de obra protegida dependem normalmente de autorização.
- **Art. 33**: não se pode reproduzir obra protegida só para comentá-la ou anotá-la.
- **Arts. 41–42**: em regra, vida do autor + 70 anos, a partir de 1º de janeiro do ano seguinte ao óbito; em coautoria indivisível vale o último sobrevivente. Em 2026, autores falecidos até 1955 podem ter direitos patrimoniais expirados, ressalvadas outras regras e direitos sobre a versão efetiva.
- **Art. 43**: obras efetivamente anônimas/pseudônimas têm regra própria ligada à publicação; mudanças caso autor seja identificado.
- **Art. 45**: hipóteses adicionais de domínio público, que precisam de análise e evidência. 'Autor não identificado em um site' não basta para demonstrar autor desconhecido na acepção legal.
- **Art. 46 I(d), II, III, VI, VIII**: exceções específicas para acessibilidade, pequenos trechos para uso privado, citação fundamentada, execução musical familiar/didática e pequenos excertos em obras novas. Nenhuma delas autoriza automaticamente republicar os 1.662 textos completos.
- **Art. 47**: paráfrases/paródias com limites próprios, sem permissão para reproduzir letras integrais disfarçadas.

## O que NÃO constitui exceção legal geral

1. Ser aplicativo cristão ou de uso religioso.
2. Ser gratuito ou não vender a letra isoladamente.
3. Informar o nome do autor ou escrever 'sem fins lucrativos'.
4. Ter a letra disponível em um site/app concorrente.
5. Incluir um aviso nos Termos que transfira ao usuário toda responsabilidade pela cópia publicada pelo aplicativo.
6. Permitir importação local como se fosse licença para criar/distribuir cópias integrais.

## Por hinário (situação de evidências)

| Catálogo | Índices | Letras com licença/domínio público comprovados neste relatório | Estado |
| --- | ---: | ---: | --- |
| Harpa Cristã | 640 | Não auditadas individualmente | Pendente por versão |
| Cantor Cristão | 581 | Não auditadas individualmente | Pendente por versão |
| HCC | 441 | Não auditadas individualmente | Pendente por versão |

**Nota:** O total é de 1.662 hinos indexados, não de 1.662 letras autorizadas. Os 172 outros números do HCC correspondem a leituras e não são hinos.

## Registro de prova necessário para cada letra


a) hinário e número; b) título; c) texto/versão e edição; d) fonte e data de coleta; e) autor da letra; f) tradutor/adaptador; g) datas de morte de autores relevantes e provas, quando usadas para domínio público; h) licença e condições quando usadas; i) status de publicação; j) revisor/data.

Os casos 'domínio público', 'licença verificada', 'indefinido' e 'não redistribuir' devem ser registrados no acervo editorial antes de inserir letras no aplicativo público.

## Fontes públicas verificadas

- Lei 9.610/1998, texto atualizado da Câmara: https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html
- Orientações da Fundação Biblioteca Nacional: https://www.gov.br/bn/pt-br/atuacao/direitos-autorais-1/perguntas-frequentes-1/copy_of_orientacoes-gerais

**Nota profissional:** aconselhável revisar a análise com advogado especialista antes de lançar o catálogo integral em distribuição pública.

## Porta de revisão técnica antes de publicação

O utilitário `ferramentas/filtrar_licencas_publicacao.py` opera por **listas de versões** e só inclui registros com um dos três estados de direito autorizadores documentados (`dominio_publico`, `licenca_digital`, `titular_projeto`), evidência, edição exata e revisor. Um item `pendente` ou `nao_publicar` nunca entra na saída.

```bash
python ferramentas/filtrar_licencas_publicacao.py \
  --entrada dados_reservados/manifesto_direitos.json \
  --saida dados_reservados/letras_candidatas_revisadas.json \
  --relatorio dados_reservados/pendencias_direitos.json
```

**Importante:** o filtro verifica a presença e consistência dos dados declarados, não autentica documentos nem decide se a obra caiu em domínio público. Revisão humana/jurídica independente permanece obrigatória. A saída é um *candidato editorial*, não uma licença ou autorização automática para distribuição pública.

### Caminho legal adicional

O art. 14 permite **criar uma tradução própria de obra originária já em domínio público**, desde que não seja cópia de tradução ou adaptação protegida de terceiros. A tradução própria deve ter titularidade, atribuição e versão documentadas. Uma melodia ou letra original antiga não libera automaticamente a versão brasileira publicada por outra pessoa.
