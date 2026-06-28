# Loja System

Sistema de gestao de loja em Python para terminal, com modo demo em memoria e suporte a PostgreSQL no Neon.Tech.

## Como executar

```bash
pip install psycopg2-binary rich
python main.py
```

## Banco de dados

Por padrao o sistema usa dados em memoria:

```python
USE_DEMO_MODE = True
```

Para usar Neon, edite `database.py`, coloque sua `DATABASE_URL` e altere:

```python
USE_DEMO_MODE = False
```

As tabelas usadas sao:

- `categorias`: tabela auxiliar/relacionada
- `produtos`: tabela principal

## Funcoes do trabalho

1. CRUD de categorias: `crud_categorias.py`
2. CRUD de produtos com selecao de categoria via `Prompt.ask(..., choices=...)`: `crud_produtos.py`
3. Pesquisa avancada com varios filtros: `pesquisa.py`
4. Grafico comparativo agrupado por categoria: `graficos.py`
5. Pagina web com os produtos: `pagina_web.py`
6. Backup CSV/JSON: `backup.py`

## Arquivos principais

- `main.py`: menu principal
- `database.py`: camada de dados para modo demo ou Neon
- `demo_db.py`: dados em memoria para testes locais
- `crud_categorias.py`: CRUD da tabela auxiliar
- `crud_produtos.py`: CRUD da tabela principal
- `pesquisa.py`: pesquisa avancada
- `graficos.py`: gera `output/grafico_produtos_por_categoria.html`
- `pagina_web.py`: gera `output/catalogo_produtos.html`
- `backup.py`: gera arquivos CSV/JSON em `output`
