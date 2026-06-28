"""Pesquisa avançada de produtos — 2+ atributos de pesquisa (Função 3)."""
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich import box
import database as db

console = Console()


def pesquisa_avancada():
    console.print(Panel(
        "[bold blue]🔍 PESQUISA AVANÇADA DE PRODUTOS[/bold blue]\n"
        "[dim]Preencha os filtros desejados (Enter para ignorar um filtro)[/dim]",
        border_style="blue",
        width=60,
    ))

    # ── Filtro 1: Nome ────────────────────────────────────────────
    nome = Prompt.ask("[cyan]Nome contém[/cyan]", default="").strip() or None

    # ── Filtro 2: Faixa de preço ──────────────────────────────────
    preco_min = None
    preco_max = None
    faixa = Prompt.ask("[cyan]Faixa de preço? (s/n)[/cyan]", choices=["s","n"], default="n")
    if faixa == "s":
        while True:
            try:
                v = Prompt.ask("  [cyan]Preço mínimo (R$)[/cyan]", default="0")
                preco_min = float(v.replace(",", "."))
                break
            except ValueError:
                console.print("[red]Valor inválido.[/red]")
        while True:
            try:
                v = Prompt.ask("  [cyan]Preço máximo (R$)[/cyan]", default="99999")
                preco_max = float(v.replace(",", "."))
                break
            except ValueError:
                console.print("[red]Valor inválido.[/red]")

    # ── Filtro 3: Categoria ───────────────────────────────────────
    categoria_id = None
    cats = db.cat_listar()
    if cats:
        choices_cat = ["(qualquer)"] + [f"{c['id']} - {c['nome']}" for c in cats]
        console.print("\n[bold yellow]Filtrar por categoria:[/bold yellow]")
        for ch in choices_cat:
            console.print(f"  [dim]•[/dim] {ch}")
        cat_choice = Prompt.ask("\n[cyan]Categoria[/cyan]", choices=choices_cat,
                                default="(qualquer)")
        if cat_choice != "(qualquer)":
            categoria_id = int(cat_choice.split(" - ")[0])

    # ── Filtro 4: Situação (Ativo) ────────────────────────────────
    ativo_op = Prompt.ask(
        "[cyan]Situação[/cyan]",
        choices=["todos", "ativos", "inativos"],
        default="todos"
    )
    ativo = None if ativo_op == "todos" else (ativo_op == "ativos")

    # ── Filtro 5: Estoque mínimo ──────────────────────────────────
    estoque_min = None
    est_str = Prompt.ask("[cyan]Estoque mínimo[/cyan]", default="").strip()
    if est_str:
        try:
            estoque_min = int(est_str)
        except ValueError:
            console.print("[yellow]Valor de estoque ignorado.[/yellow]")

    # ── Executar pesquisa ─────────────────────────────────────────
    console.print()
    resultados = db.prod_pesquisar(
        nome=nome,
        preco_min=preco_min,
        preco_max=preco_max,
        categoria_id=categoria_id,
        ativo=ativo,
        estoque_min=estoque_min,
    )

    # ── Exibir resumo dos filtros ─────────────────────────────────
    filtros_ativos = []
    if nome:          filtros_ativos.append(f"Nome contém: '{nome}'")
    if preco_min is not None: filtros_ativos.append(f"Preço ≥ R$ {preco_min:,.2f}")
    if preco_max is not None: filtros_ativos.append(f"Preço ≤ R$ {preco_max:,.2f}")
    if categoria_id:  filtros_ativos.append(f"Categoria ID: {categoria_id}")
    if ativo is not None: filtros_ativos.append(f"Situação: {'Ativo' if ativo else 'Inativo'}")
    if estoque_min:   filtros_ativos.append(f"Estoque ≥ {estoque_min}")

    console.print(Panel(
        "  " + "\n  ".join(f"[yellow]→[/yellow] {f}" for f in filtros_ativos)
        if filtros_ativos else "  [dim]Nenhum filtro aplicado[/dim]",
        title="[blue]Filtros Aplicados[/blue]",
        border_style="blue",
    ))

    if not resultados:
        console.print("[yellow]Nenhum produto encontrado com os filtros informados.[/yellow]")
        return

    # ── Tabela de resultados ──────────────────────────────────────
    t = Table(box=box.ROUNDED, header_style="bold blue", show_lines=True)
    t.add_column("ID",        style="dim",        width=5, justify="right")
    t.add_column("Nome",      style="bold white", width=22)
    t.add_column("Preço R$",  style="bold green", width=11, justify="right")
    t.add_column("Estoque",   style="cyan",       width=9, justify="right")
    t.add_column("Categoria", style="yellow",     width=14)
    t.add_column("Ativo",     style="green",      width=8, justify="center")

    for p in resultados:
        ativo_s = "✔ Sim" if p["ativo"] else "✘ Não"
        t.add_row(str(p["id"]), p["nome"],
                  f"{p['preco']:,.2f}", str(p["estoque"]),
                  p.get("categoria_nome","—"), ativo_s)

    console.print(t)
    total_val = sum(p["preco"] * p["estoque"] for p in resultados)
    console.print(f"[dim]{len(resultados)} produto(s) encontrado(s) · "
                  f"Valor em estoque: R$ {total_val:,.2f}[/dim]")
