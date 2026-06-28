"""
Banco de dados em memória para demonstração.
Simula o comportamento do PostgreSQL (Neon.Tech) sem precisar de conexão real.
Em produção, substitua as chamadas por execute_query() do database.py.
"""
from datetime import datetime

# ── Dados iniciais ─────────────────────────────────────────────────────────────
_categorias = [
    {"id": 1, "nome": "Eletrônicos",    "descricao": "Dispositivos eletrônicos em geral", "ativo": True,  "criado_em": "2024-01-10 08:00:00"},
    {"id": 2, "nome": "Roupas",         "descricao": "Vestuário masculino e feminino",    "ativo": True,  "criado_em": "2024-01-10 08:05:00"},
    {"id": 3, "nome": "Alimentos",      "descricao": "Produtos alimentícios",             "ativo": True,  "criado_em": "2024-01-10 08:10:00"},
    {"id": 4, "nome": "Livros",         "descricao": "Literatura e didáticos",            "ativo": True,  "criado_em": "2024-01-10 08:15:00"},
    {"id": 5, "nome": "Esportes",       "descricao": "Artigos esportivos",               "ativo": False, "criado_em": "2024-01-10 08:20:00"},
]

_produtos = [
    {"id": 1,  "nome": "Smartphone Samsung",  "descricao": "Galaxy A55, 128GB",        "preco": 1899.99, "estoque": 15, "categoria_id": 1, "ativo": True,  "criado_em": "2024-01-11 09:00:00"},
    {"id": 2,  "nome": "Notebook Dell",       "descricao": "Inspiron 15, i5, 8GB RAM", "preco": 3499.90, "estoque": 8,  "categoria_id": 1, "ativo": True,  "criado_em": "2024-01-11 09:10:00"},
    {"id": 3,  "nome": "Fone Bluetooth",      "descricao": "JBL Tune 510BT",           "preco": 249.90,  "estoque": 30, "categoria_id": 1, "ativo": True,  "criado_em": "2024-01-12 10:00:00"},
    {"id": 4,  "nome": "Camiseta Polo",       "descricao": "Algodão, tamanho M",        "preco": 79.90,   "estoque": 50, "categoria_id": 2, "ativo": True,  "criado_em": "2024-01-13 11:00:00"},
    {"id": 5,  "nome": "Calça Jeans",         "descricao": "Skinny, tamanho 42",        "preco": 149.90,  "estoque": 25, "categoria_id": 2, "ativo": True,  "criado_em": "2024-01-14 12:00:00"},
    {"id": 6,  "nome": "Tênis Nike",          "descricao": "Air Max, nº 42",            "preco": 399.90,  "estoque": 12, "categoria_id": 2, "ativo": True,  "criado_em": "2024-01-15 13:00:00"},
    {"id": 7,  "nome": "Arroz Tio João",      "descricao": "5kg, tipo 1",               "preco": 32.90,   "estoque": 100,"categoria_id": 3, "ativo": True,  "criado_em": "2024-01-16 08:00:00"},
    {"id": 8,  "nome": "Café Pilão",          "descricao": "500g, torrado e moído",     "preco": 24.90,   "estoque": 80, "categoria_id": 3, "ativo": True,  "criado_em": "2024-01-17 08:00:00"},
    {"id": 9,  "nome": "Python para Leigos",  "descricao": "Ed. 3, Wiley",              "preco": 89.90,   "estoque": 20, "categoria_id": 4, "ativo": True,  "criado_em": "2024-01-18 14:00:00"},
    {"id": 10, "nome": "Clean Code",          "descricao": "Robert C. Martin",          "preco": 119.90,  "estoque": 10, "categoria_id": 4, "ativo": True,  "criado_em": "2024-01-19 14:30:00"},
    {"id": 11, "nome": "Tablet Lenovo",       "descricao": "Tab M10, 4GB RAM",          "preco": 1299.00, "estoque": 5,  "categoria_id": 1, "ativo": False, "criado_em": "2024-01-20 09:00:00"},
    {"id": 12, "nome": "Jaqueta Couro",       "descricao": "Sintético, tamanho G",      "preco": 299.90,  "estoque": 7,  "categoria_id": 2, "ativo": True,  "criado_em": "2024-01-21 10:00:00"},
]

_cat_seq = [6]   # próximo id de categoria
_prod_seq = [13]  # próximo id de produto


# ── Helpers ────────────────────────────────────────────────────────────────────
def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ══════════════════════════════════════════════════════════════════
#  CATEGORIAS
# ══════════════════════════════════════════════════════════════════
def cat_listar():
    return [c.copy() for c in _categorias]


def cat_buscar(id_):
    return next((c.copy() for c in _categorias if c["id"] == id_), None)


def cat_criar(nome, descricao="", ativo=True):
    novo = {"id": _cat_seq[0], "nome": nome, "descricao": descricao,
            "ativo": ativo, "criado_em": _now()}
    _cat_seq[0] += 1
    _categorias.append(novo)
    return novo


def cat_atualizar(id_, nome=None, descricao=None, ativo=None):
    for c in _categorias:
        if c["id"] == id_:
            if nome      is not None: c["nome"]      = nome
            if descricao is not None: c["descricao"] = descricao
            if ativo     is not None: c["ativo"]     = ativo
            return c.copy()
    return None


def cat_excluir(id_):
    for i, c in enumerate(_categorias):
        if c["id"] == id_:
            _categorias.pop(i)
            return True
    return False


# ══════════════════════════════════════════════════════════════════
#  PRODUTOS
# ══════════════════════════════════════════════════════════════════
def prod_listar():
    result = []
    for p in _produtos:
        item = p.copy()
        cat = cat_buscar(p["categoria_id"]) if p["categoria_id"] else None
        item["categoria_nome"] = cat["nome"] if cat else "—"
        result.append(item)
    return result


def prod_buscar(id_):
    p = next((p.copy() for p in _produtos if p["id"] == id_), None)
    if p:
        cat = cat_buscar(p["categoria_id"]) if p["categoria_id"] else None
        p["categoria_nome"] = cat["nome"] if cat else "—"
    return p


def prod_criar(nome, descricao, preco, estoque, categoria_id, ativo=True):
    novo = {"id": _prod_seq[0], "nome": nome, "descricao": descricao,
            "preco": float(preco), "estoque": int(estoque),
            "categoria_id": categoria_id, "ativo": ativo, "criado_em": _now()}
    _prod_seq[0] += 1
    _produtos.append(novo)
    return novo


def prod_atualizar(id_, **kwargs):
    for p in _produtos:
        if p["id"] == id_:
            for k, v in kwargs.items():
                if v is not None and k in p:
                    p[k] = v
            return p.copy()
    return None


def prod_excluir(id_):
    for i, p in enumerate(_produtos):
        if p["id"] == id_:
            _produtos.pop(i)
            return True
    return False


def prod_pesquisar(nome=None, preco_min=None, preco_max=None,
                   categoria_id=None, ativo=None, estoque_min=None):
    result = []
    for p in _produtos:
        if nome        and nome.lower() not in p["nome"].lower(): continue
        if preco_min   is not None and p["preco"]   < preco_min:   continue
        if preco_max   is not None and p["preco"]   > preco_max:   continue
        if categoria_id is not None and p["categoria_id"] != categoria_id: continue
        if ativo       is not None and p["ativo"]   != ativo:       continue
        if estoque_min is not None and p["estoque"] < estoque_min:  continue
        item = p.copy()
        cat = cat_buscar(p["categoria_id"]) if p["categoria_id"] else None
        item["categoria_nome"] = cat["nome"] if cat else "—"
        result.append(item)
    return result


def prod_por_categoria():
    """Agrupa total de produtos e valor em estoque por categoria."""
    grupos = {}
    for p in _produtos:
        cid = p["categoria_id"]
        cat = cat_buscar(cid) if cid else None
        nome_cat = cat["nome"] if cat else "Sem Categoria"
        if nome_cat not in grupos:
            grupos[nome_cat] = {"quantidade": 0, "valor_total": 0.0, "estoque_total": 0}
        grupos[nome_cat]["quantidade"]   += 1
        grupos[nome_cat]["valor_total"]  += p["preco"] * p["estoque"]
        grupos[nome_cat]["estoque_total"]+= p["estoque"]
    return grupos
