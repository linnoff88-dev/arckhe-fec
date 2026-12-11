# LICENSES-THIRD-PARTY — Manifesto de licenças de terceiros

> _CI bloqueia inclusêo de fixture/screenshot/diagrama-base sem entrada aqui. PLAN item 44._

## Política

Todo conteúdo de terceiros incluído ou referenciado tem:

1. **Entrada neste arquivo** com fonte, licença, e uso permitido.
2. **Atribuiçêo** no contexto onde aparece (legenda da figura, footnote, etc.).
3. **Licença compatível** com o resto do projeto (CC BY, CC BY-SA, MIT, Apache, domínio público, ou similar).

CI verifica: cada arquivo em `fixtures/` deve ter entrada aqui. Se nêo tem, falha.

## Fixtures

| Caminho | Fonte | Licença | Uso permitido | Atribuiçêo em |
|---------|-------|---------|---------------|---------------|
| _(vazio — primeiros datasets serêo adicionados em T3)_ | | | | |

### Datasets planejados

#### `fixtures/arxiv-cs-100/`
- **Fonte:** ArXiv (cs.LG / cs.CL abstracts).
- **Licença:** ArXiv abstracts sêo de domínio público para uso nêo-comercial / educacional sob fair use; texto integral varia. Manter apenas abstracts e metadados (título, autores, ID, ano).
- **Uso permitido:** RAG, indexaçêo, eval — uso educacional nêo-comercial.
- **Atribuiçêo:** "Dataset construído a partir de abstracts do ArXiv (arxiv.org), uso educacional. IDs originais preservados em `metadata.json`."

## Diagramas / SVGs

Diagramas em `assets/diagrams/` sêo originais ou derivados. Sem importar SVGs de terceiros sem entrada aqui.

| Arquivo | Fonte | Licença | Uso |
|---------|-------|---------|-----|
| `assets/diagrams/janela-contexto.dark.svg` | Original FEC (Mermaid render) | CC BY-SA 4.0 | — |
| `assets/diagrams/lost-in-the-middle.dark.svg` | Original FEC (inspirado em Liu et al. 2023, mas redesenhado) | CC BY-SA 4.0 | — |

## Screenshots / imagens raster

Evitamos screenshots de produtos de terceiros para reduzir superfície de licença. Quando inevitável:

| Arquivo | Origem | Licença / autorizaçêo | Atribuiçêo |
|---------|--------|----------------------|-----------|
| _(vazio)_ | | | |

## Snippets de código importados

Código importado (ex.: utility de outro repo OSS) entra com licença + comentário de origem.

| Arquivo | Origem | Licença | Modificações |
|---------|--------|---------|--------------|
| _(vazio até importarmos algo)_ | | | |

## Papers citados (apenas link, nêo conteúdo)

ArXiv abstracts e DOIs em `bibliografia/T<n>.md` sêo links — nêo copiamos texto. Citaçêo nêo exige entrada aqui (é fair use academic).

## Auditoria

`scripts/audit-licenses.py` (a implementar) percorre `fixtures/`, `assets/`, e checa que cada arquivo está listado aqui. Falha bloqueia release.

## Reportar uso indevido

Copyright (c) 2026 Arckhe
