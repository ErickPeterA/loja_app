"""CRUD de Produtos — tabela principal com Prompt.ask + choices de categorias."""
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import box
import database as db

console = Console()


def _tabela_produtos(registros):
    t = Table(box=box.ROUNDED, header_style="bold magenta", show_lines=True)
    t.add_column("ID",        style="dim",          width=5,  justify="right")
    t.add_column("Nome",      style="bold white",   width=22)
    t.add_column("Descrição", style="white",        width=26)
    t.add_column("Preço R$",  style="bold green",   width=11, justify="right")
    t.add_column("Estoque",   style="cyan",         width=9,  justify="right")
    t.add_column("Categoria", style="yellow",       width=14)
    t.add_column("Ativo",     style="green",        width=8,  justify="center")
    for p in registros:
        ativo  = "✔ Sim" if p["ativo"] else "✘ Não"
        estoque_style = "bold red" if p["estoque"] < 5 else "cyan"
        t.add_row(
            str(p["id"]), p["nome"], p.get("descricao","") or "—",
            f"{p['preco']:,.2f}", f"[{estoque_style}]{p['estoque']}[/{estoque_style}]",
            p.get("categoria_nome","—"), ativo
        )
    return t


def _choices_categorias():
    """Retorna lista de choices 'ID - Nome' e dict id→nome."""
    cats = db.cat_listar()
    choices = [f"{c['id']} - {c['nome']}" for c in cats]
    choices.append("0 - Sem categoria")
    mapa = {f"{c['id']} - {c['nome']}": c["id"] for c in cats}
    mapa["0 - Sem categoria"] = None
    return choices, mapa


# ── 1. Listar ──────────────────────────────────────────────────────────────────
def listar_produtos():
    console.print(Panel("[bold magenta]🛒 PRODUTOS CADASTRADOS[/bold magenta]", expand=False))
    prods = db.prod_listar()
    if not prods:
        console.print("[yellow]Nenhum produto cadastrado.[/yellow]")
        return
    console.print(_tabela_produtos(prods))
    total_val = sum(p["preco"] * p["estoque"] for p in prods)
    console.print(f"[dim]Total: {len(prods)} produto(s) · Valor em estoque: R$ {total_val:,.2f}[/dim]")


# ── 2. Criar ───────────────────────────────────────────────────────────────────
def criar_produto():
    console.print(Panel("[bold green]➕ NOVO PRODUTO[/bold green]", expand=False))

    nome = Prompt.ask("[cyan]Nome do produto[/cyan]").strip()
    if not nome:
        console.print("[red]Nome não pode ser vazio.[/red]")
        return

    descricao = Prompt.ask("[cyan]Descrição[/cyan]", default="").strip()

    # Preço com validação
    while True:
        try:
            preco = float(Prompt.ask("[cyan]Preço (R$)[/cyan]").replace(",", "."))
            if preco < 0:
                raise ValueError
            break
        except ValueError:
            console.print("[red]Informe um preço válido (ex: 29.90)[/red]")

    # Estoque com validação
    while True:
        try:
            estoque = int(Prompt.ask("[cyan]Estoque inicial[/cyan]", default="0"))
            if estoque < 0:
                raise ValueError
            break
        except ValueError:
            console.print("[red]Informe um número inteiro positivo.[/red]")

    # Categoria via Prompt.ask com choices ─────────────────────────────────────
    choices, mapa = _choices_categorias()
    if not choices:
        console.print("[yellow]Cadastre uma categoria primeiro.[/yellow]")
        return
    console.print("\n[bold yellow]Categorias disponíveis:[/bold yellow]")
    for ch in choices:
        console.print(f"  [dim]•[/dim] {ch}")
    cat_choice = Prompt.ask("\n[cyan]Selecione a categoria[/cyan]", choices=choices)
    categoria_id = mapa[cat_choice]

    ativo_str = Prompt.ask("[cyan]Ativo?[/cyan]", choices=["s", "n"], default="s")
    ativo = ativo_str.lower() == "s"

    prod = db.prod_criar(nome, descricao, preco, estoque, categoria_id, ativo)
    console.print(f"[bold green]✔ Produto '[white]{prod['nome']}[/white]' criado com ID {prod['id']}![/bold green]")


# ── 3. Editar ──────────────────────────────────────────────────────────────────
def editar_produto():
    console.print(Panel("[bold yellow]✏️  EDITAR PRODUTO[/bold yellow]", expand=False))
    listar_produtos()

    prods = db.prod_listar()
    if not prods:
        return

    ids_validos = [str(p["id"]) for p in prods]
    id_str = Prompt.ask("\n[cyan]ID do produto para editar[/cyan]", choices=ids_validos)
    id_ = int(id_str)
    prod = db.prod_buscar(id_)

    console.print(f"\n[dim]Deixe em branco para manter o valor atual[/dim]")
    nome      = Prompt.ask(f"[cyan]Nome[/cyan]",      default=prod["nome"]).strip()
    descricao = Prompt.ask(f"[cyan]Descrição[/cyan]", default=prod["descricao"] or "").strip()

    while True:
        try:
            preco_str = Prompt.ask(f"[cyan]Preço (R$)[/cyan]", default=str(prod["preco"]))
            preco = float(preco_str.replace(",", "."))
            if preco < 0:
                raise ValueError
            break
        except ValueError:
            console.print("[red]Preço inválido.[/red]")

    while True:
        try:
            estoque = int(Prompt.ask(f"[cyan]Estoque[/cyan]", default=str(prod["estoque"])))
            if estoque < 0:
                raise ValueError
            break
        except ValueError:
            console.print("[red]Estoque inválido.[/red]")

    # Categoria via choices ────────────────────────────────────────────────────
    choices, mapa = _choices_categorias()
    cat_atual = f"{prod['categoria_id']} - {prod['categoria_nome']}" \
        if prod["categoria_id"] else "0 - Sem categoria"
    console.print("\n[bold yellow]Categorias disponíveis:[/bold yellow]")
    for ch in choices:
        console.print(f"  [dim]•[/dim] {ch}")
    cat_choice = Prompt.ask("\n[cyan]Categoria[/cyan]", choices=choices, default=cat_atual)
    categoria_id = mapa[cat_choice]

    ativo_str = Prompt.ask("[cyan]Ativo?[/cyan]", choices=["s", "n"],
                           default="s" if prod["ativo"] else "n")
    ativo = ativo_str.lower() == "s"

    db.prod_atualizar(id_, nome=nome, descricao=descricao, preco=preco,
                      estoque=estoque, categoria_id=categoria_id, ativo=ativo)
    console.print(f"[bold green]✔ Produto ID {id_} atualizado com sucesso![/bold green]")


# ── 4. Excluir ─────────────────────────────────────────────────────────────────
def excluir_produto():
    console.print(Panel("[bold red]🗑️  EXCLUIR PRODUTO[/bold red]", expand=False))
    listar_produtos()

    prods = db.prod_listar()
    if not prods:
        return

    ids_validos = [str(p["id"]) for p in prods]
    id_str = Prompt.ask("\n[cyan]ID do produto para excluir[/cyan]", choices=ids_validos)
    id_ = int(id_str)
    prod = db.prod_buscar(id_)

    if Confirm.ask(f"[red]Confirma exclusão de '[white]{prod['nome']}[/white]'?[/red]"):
        db.prod_excluir(id_)
        console.print(f"[bold green]✔ Produto excluído com sucesso![/bold green]")
    else:
        console.print("[dim]Operação cancelada.[/dim]")


# ── Menu de Produtos ───────────────────────────────────────────────────────────
def menu_produtos():
    while True:
        console.print()
        console.print(Panel(
            "[bold magenta]🛒 GERENCIAR PRODUTOS[/bold magenta]\n\n"
            "  [bold white]1[/bold white] · Listar produtos\n"
            "  [bold white]2[/bold white] · Cadastrar produto\n"
            "  [bold white]3[/bold white] · Editar produto\n"
            "  [bold white]4[/bold white] · Excluir produto\n"
            "  [bold white]0[/bold white] · Voltar ao menu principal",
            title="[magenta]Tabela Principal[/magenta]",
            border_style="magenta",
            width=50,
        ))
        op = Prompt.ask("[bold magenta]Opção[/bold magenta]", choices=["0","1","2","3","4"])
        console.print()

        if   op == "1": listar_produtos()
        elif op == "2": criar_produto()
        elif op == "3": editar_produto()
        elif op == "4": excluir_produto()
        elif op == "0": break

        if op != "0":
            Prompt.ask("\n[dim]Pressione Enter para continuar...[/dim]", default="")
