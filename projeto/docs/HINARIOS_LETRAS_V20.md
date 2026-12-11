# Hinários — leitura e importação de letras (V2.0, para revisão)

## Correção realizada

A implementação anterior de `AcervoLocal.detalheHino()` retornava **sempre `letra = null`**.
A V2.0 agora busca a letra associada ao índice, preserva as estrofes e permite ler textos longos com rolagem.

- Os **1.662 índices** são mantidos no sandbox privado: 640 Harpa, 581 Cantor e 441 HCC.
- Para testar o recurso antes de obter um corpus completo e juridicamente revisado, estão disponíveis **três exemplos históricos já existentes no protótipo v1.0**: Harpa 126, Cantor 30 e HCC 91.
- A existência desses exemplos **não configura homologação editorial ou jurídica da versão distribuída**.
- As outras **1.659 entradas ainda não receberam letras integrais**.
- O usuário pode carregar textos pelo seletor de documentos Android; o arquivo JSON é validado por número de hino, tamanho e duplicidade e gravado **exclusivamente no armazenamento privado do aparelho**.
- Nada é enviado ao backend/Gemini/SumUp durante a importação; a ação não consome créditos.
- O arquivo de letras pessoais não é incluído automaticamente em APKs nem no GitHub.

## Como importar os três exemplos históricos

1. Instale o APK quando o Android Studio compilar o projeto.
2. Copie para o aparelho o arquivo `dados_reservados/exemplos_letras_importacao_pessoal.json`.
3. Abra **Hinários → Importar letras deste aparelho (JSON)**.
4. Selecione o arquivo salvo no aparelho.
5. Procure os números **126 (Harpa), 30 (Cantor) e 91 (HCC)**. Abra cada um e verifique o texto integral, a rolagem e os créditos autorais.

Este pacote inclui o **índice preliminar de títulos/números somente para validação local** em `android/data/src/main/assets/indices_hinarios_referencia.json`. Esse arquivo está no `.gitignore` e não deve ser publicado automaticamente no GitHub ou em uma edição pública sem revisão de origem.

## Formato para receber letras de outras fontes

```json
[
  {
    "hinario": "HARPA",
    "numero": 126,
    "letra": "Texto integral da versão escolhida, com cada estrofe separada por duas quebras de linha.",
    "creditos": ["Autor: nome verificado", "Tradução: nome verificado"]
  }
]
```

Os códigos aceitos são `HARPA`, `CANTOR` e `HCC`; a numeração HCC preserva as lacunas das leituras bíblicas.
Para validar no Linux:

```bash
python ferramentas/validar_letras.py \
  --letras dados_reservados/exemplos_letras_importacao_pessoal.json \
  --indices android/data/src/main/assets/indices_hinarios_referencia.json
```

Se houver corpus próprio/fornecido pelo usuário em formato permitido, ele poderá ser convertido gradualmente em novos lotes de letras sem refazer o aplicativo. Não presumir que a licença do código-fonte ou a gratuidade da aplicação conceda direitos para distribuir letras protegidas.

## Fonte de direitos e próxima validação

A Lei 9.610/1998, art. 29, exige autorização para reproduzir obras protegidas; gratuidade não equivale a permissão. Textos exatos em domínio público podem ser incluídos após verificação da autoria, tradução e edição, respeitando créditos. Antes de publicar os acervos, registrar direitos por versão e revisar especialmente o HCC e traduções recentes.

- https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html
- https://www.gov.br/cultura/pt-br/assuntos/direitos-autorais/perguntas-frequentes/perguntas-frequentes

## Situação da validação

- **122 testes Python aprovados; 1 ignorado; 2 avisos** na cópia local V2.0.
- **7 testes novos** verificam índices, três letras integrais no JSON pessoal, duplicidade, valores inválidos e ligações com a UI.
- O Android SDK e o emulador não estão disponíveis neste ambiente; **o APK ainda não foi compilado e a importação Android não foi executada em dispositivo**.
- O GitHub e a `main` não foram alterados.
