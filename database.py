import psycopg2
import psycopg2.extras
from rich.console import Console

import demo_db

console = Console()

# Configuracao do banco Neon.Tech.
# Troque pela sua connection string e mude USE_DEMO_MODE para False.
DATABASE_URL = "postgresql://neondb_owner:npg_5rWIDJxU9pBs@ep-dawn-poetry-atdncz9s-pooler.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
USE_DEMO_MODE = False


def modo_atual():
    return "DEMO (dados em memoria)" if USE_DEMO_MODE else "NEON (PostgreSQL)"


def get_connection():
    if USE_DEMO_MODE:
        raise Exception("Modo DEMO ativo. Use as funcoes em memoria ou desative USE_DEMO_MODE.")
    return psycopg2.connect(DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)


def execute_query(query, params=None, fetch=False):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params or ())
        if fetch:
            result = cur.fetchall()
            conn.commit()
            return [dict(r) for r in result]
        conn.commit()
        return cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    queries = [
        """
        CREATE TABLE IF NOT EXISTS categorias (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(100) NOT NULL UNIQUE,
            descricao TEXT,
            ativo BOOLEAN DEFAULT TRUE,
            criado_em TIMESTAMP DEFAULT NOW()
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS produtos (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(150) NOT NULL,
            descricao TEXT,
            preco NUMERIC(10,2) NOT NULL,
            estoque INTEGER DEFAULT 0,
            categoria_id INTEGER REFERENCES categorias(id) ON DELETE SET NULL,
            ativo BOOLEAN DEFAULT TRUE,
            criado_em TIMESTAMP DEFAULT NOW()
        )
        """,
    ]
    for query in queries:
        execute_query(query)
    console.print("[green]Tabelas criadas/verificadas com sucesso![/green]")


def _row_or_none(rows):
    return rows[0] if rows else None


def cat_listar():
    if USE_DEMO_MODE:
        return demo_db.cat_listar()
    return execute_query(
        "SELECT id, nome, descricao, ativo, criado_em FROM categorias ORDER BY id",
        fetch=True,
    )


def cat_buscar(id_):
    if USE_DEMO_MODE:
        return demo_db.cat_buscar(id_)
    return _row_or_none(execute_query(
        "SELECT id, nome, descricao, ativo, criado_em FROM categorias WHERE id = %s",
        (id_,),
        fetch=True,
    ))


def cat_criar(nome, descricao="", ativo=True):
    if USE_DEMO_MODE:
        return demo_db.cat_criar(nome, descricao, ativo)
    return _row_or_none(execute_query(
        """
        INSERT INTO categorias (nome, descricao, ativo)
        VALUES (%s, %s, %s)
        RETURNING id, nome, descricao, ativo, criado_em
        """,
        (nome, descricao, ativo),
        fetch=True,
    ))


def cat_atualizar(id_, nome=None, descricao=None, ativo=None):
    if USE_DEMO_MODE:
        return demo_db.cat_atualizar(id_, nome=nome, descricao=descricao, ativo=ativo)
    return _row_or_none(execute_query(
        """
        UPDATE categorias
           SET nome = COALESCE(%s, nome),
               descricao = COALESCE(%s, descricao),
               ativo = COALESCE(%s, ativo)
         WHERE id = %s
        RETURNING id, nome, descricao, ativo, criado_em
        """,
        (nome, descricao, ativo, id_),
        fetch=True,
    ))


def cat_excluir(id_):
    if USE_DEMO_MODE:
        return demo_db.cat_excluir(id_)
    return execute_query("DELETE FROM categorias WHERE id = %s", (id_,)) > 0


def prod_listar():
    if USE_DEMO_MODE:
        return demo_db.prod_listar()
    return execute_query(
        """
        SELECT p.id, p.nome, p.descricao, p.preco::float AS preco, p.estoque,
               p.categoria_id, COALESCE(c.nome, 'Sem categoria') AS categoria_nome,
               p.ativo, p.criado_em
          FROM produtos p
          LEFT JOIN categorias c ON c.id = p.categoria_id
         ORDER BY p.id
        """,
        fetch=True,
    )


def prod_buscar(id_):
    if USE_DEMO_MODE:
        return demo_db.prod_buscar(id_)
    return _row_or_none(execute_query(
        """
        SELECT p.id, p.nome, p.descricao, p.preco::float AS preco, p.estoque,
               p.categoria_id, COALESCE(c.nome, 'Sem categoria') AS categoria_nome,
               p.ativo, p.criado_em
          FROM produtos p
          LEFT JOIN categorias c ON c.id = p.categoria_id
         WHERE p.id = %s
        """,
        (id_,),
        fetch=True,
    ))


def prod_criar(nome, descricao, preco, estoque, categoria_id, ativo=True):
    if USE_DEMO_MODE:
        return demo_db.prod_criar(nome, descricao, preco, estoque, categoria_id, ativo)
    row = _row_or_none(execute_query(
        """
        INSERT INTO produtos (nome, descricao, preco, estoque, categoria_id, ativo)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id
        """,
        (nome, descricao, preco, estoque, categoria_id, ativo),
        fetch=True,
    ))
    return prod_buscar(row["id"])


def prod_atualizar(id_, **kwargs):
    if USE_DEMO_MODE:
        return demo_db.prod_atualizar(id_, **kwargs)
    atual = prod_buscar(id_)
    if not atual:
        return None
    campos = {
        "nome": kwargs.get("nome", atual["nome"]),
        "descricao": kwargs.get("descricao", atual["descricao"]),
        "preco": kwargs.get("preco", atual["preco"]),
        "estoque": kwargs.get("estoque", atual["estoque"]),
        "categoria_id": kwargs.get("categoria_id", atual["categoria_id"]),
        "ativo": kwargs.get("ativo", atual["ativo"]),
    }
    execute_query(
        """
        UPDATE produtos
           SET nome = %s, descricao = %s, preco = %s, estoque = %s,
               categoria_id = %s, ativo = %s
         WHERE id = %s
        """,
        (
            campos["nome"], campos["descricao"], campos["preco"],
            campos["estoque"], campos["categoria_id"], campos["ativo"], id_,
        ),
    )
    return prod_buscar(id_)


def prod_excluir(id_):
    if USE_DEMO_MODE:
        return demo_db.prod_excluir(id_)
    return execute_query("DELETE FROM produtos WHERE id = %s", (id_,)) > 0


def prod_pesquisar(nome=None, preco_min=None, preco_max=None,
                   categoria_id=None, ativo=None, estoque_min=None):
    if USE_DEMO_MODE:
        return demo_db.prod_pesquisar(nome, preco_min, preco_max, categoria_id, ativo, estoque_min)

    filtros = []
    params = []
    if nome:
        filtros.append("LOWER(p.nome) LIKE LOWER(%s)")
        params.append(f"%{nome}%")
    if preco_min is not None:
        filtros.append("p.preco >= %s")
        params.append(preco_min)
    if preco_max is not None:
        filtros.append("p.preco <= %s")
        params.append(preco_max)
    if categoria_id is not None:
        filtros.append("p.categoria_id = %s")
        params.append(categoria_id)
    if ativo is not None:
        filtros.append("p.ativo = %s")
        params.append(ativo)
    if estoque_min is not None:
        filtros.append("p.estoque >= %s")
        params.append(estoque_min)

    where = " WHERE " + " AND ".join(filtros) if filtros else ""
    return execute_query(
        f"""
        SELECT p.id, p.nome, p.descricao, p.preco::float AS preco, p.estoque,
               p.categoria_id, COALESCE(c.nome, 'Sem categoria') AS categoria_nome,
               p.ativo, p.criado_em
          FROM produtos p
          LEFT JOIN categorias c ON c.id = p.categoria_id
        {where}
         ORDER BY p.id
        """,
        tuple(params),
        fetch=True,
    )


def prod_por_categoria():
    if USE_DEMO_MODE:
        return demo_db.prod_por_categoria()
    rows = execute_query(
        """
        SELECT COALESCE(c.nome, 'Sem categoria') AS categoria,
               COUNT(p.id)::int AS quantidade,
               COALESCE(SUM(p.estoque), 0)::int AS estoque_total,
               COALESCE(SUM(p.preco * p.estoque), 0)::float AS valor_total
          FROM produtos p
          LEFT JOIN categorias c ON c.id = p.categoria_id
         GROUP BY COALESCE(c.nome, 'Sem categoria')
         ORDER BY categoria
        """,
        fetch=True,
    )
    return {
        r["categoria"]: {
            "quantidade": r["quantidade"],
            "estoque_total": r["estoque_total"],
            "valor_total": r["valor_total"],
        }
        for r in rows
    }
