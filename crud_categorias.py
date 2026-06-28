"""CRUD de categorias: tabela auxiliar."""
from rich.console import Console
from rich.prompt import Confirm, Prompt

import database as db

console = Console()


def listar_categorias():
    console.print("[bold cyan]CATEGORIAS CADASTRADAS[/bold cyan]")
    cats = db.cat_listar()
    if not cats:
        console.print("[yellow]Nenhuma categoria cadastrada.[/yellow]")
        return

    for c in cats:
        ativo = "Sim" if c["ativo"] else "Nao"
        console.print(
            f"[cyan]{c['id']}[/cyan] - [white]{c['nome']}[/white] | "
            f"{c.get('descricao') or 'Sem descricao'} | Ativo: {ativo}"
        )
    console.print(f"[dim]Total: {len(cats)} categoria(s)[/dim]")


def criar_categoria():
    console.print("[bold green]NOVA CATEGORIA[/bold green]")
    nome = Prompt.ask("[cyan]Nome da categoria[/cyan]").strip()
    if not nome:
        console.print("[red]Nome nao pode ser vazio.[/red]")
        return

    existente = [c for c in db.cat_listar() if c["nome"].lower() == nome.lower()]
    if existente:
        console.print(f"[red]Ja existe uma categoria com o nome '{nome}'.[/red]")
        return

    descricao = Prompt.ask("[cyan]Descricao[/cyan]", default="").strip()
    ativo = Prompt.ask("[cyan]Ativo?[/cyan]", choices=["s", "n"], default="s") == "s"
    cat = db.cat_criar(nome, descricao, ativo)
    console.print(f"[bold green]Categoria criada: {cat['nome']} (ID {cat['id']})[/bold green]")


def editar_categoria():
    console.print("[bold yellow]EDITAR CATEGORIA[/bold yellow]")
    listar_categorias()
    cats = db.cat_listar()
    if not cats:
        return

    id_ = int(Prompt.ask("[cyan]ID da categoria[/cyan]", choices=[str(c["id"]) for c in cats]))
    cat = db.cat_buscar(id_)
    nome = Prompt.ask("[cyan]Nome[/cyan]", default=cat["nome"]).strip()
    descricao = Prompt.ask("[cyan]Descricao[/cyan]", default=cat["descricao"] or "").strip()
    ativo = Prompt.ask("[cyan]Ativo?[/cyan]", choices=["s", "n"],
                       default="s" if cat["ativo"] else "n") == "s"
    db.cat_atualizar(id_, nome=nome, descricao=descricao, ativo=ativo)
    console.print("[bold green]Categoria atualizada com sucesso.[/bold green]")


def excluir_categoria():
    console.print("[bold red]EXCLUIR CATEGORIA[/bold red]")
    listar_categorias()
    cats = db.cat_listar()
    if not cats:
        return

    id_ = int(Prompt.ask("[cyan]ID da categoria[/cyan]", choices=[str(c["id"]) for c in cats]))
    cat = db.cat_buscar(id_)
    vinculados = [p for p in db.prod_listar() if p["categoria_id"] == id_]
    if vinculados:
        console.print(f"[yellow]Atencao: {len(vinculados)} produto(s) usam essa categoria.[/yellow]")

    if Confirm.ask(f"[red]Excluir '{cat['nome']}'?[/red]"):
        db.cat_excluir(id_)
        console.print("[bold green]Categoria excluida com sucesso.[/bold green]")
    else:
        console.print("[dim]Operacao cancelada.[/dim]")


def menu_categorias():
    while True:
        console.print("\n[bold cyan]GERENCIAR CATEGORIAS[/bold cyan]")
        console.print("[white]1[/white] - Listar")
        console.print("[white]2[/white] - Cadastrar")
        console.print("[white]3[/white] - Editar")
        console.print("[white]4[/white] - Excluir")
        console.print("[dim]0[/dim] - Voltar")
        op = Prompt.ask("[bold cyan]Opcao[/bold cyan]", choices=["0", "1", "2", "3", "4"])
        console.print()

        if op == "1":
            listar_categorias()
        elif op == "2":
            criar_categoria()
        elif op == "3":
            editar_categoria()
        elif op == "4":
            excluir_categoria()
        elif op == "0":
            break

        if op != "0":
            Prompt.ask("[dim]Pressione Enter para continuar...[/dim]", default="")
