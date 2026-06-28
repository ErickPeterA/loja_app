"""Backup dos dados da tabela principal em CSV e JSON (Função 6)."""
import csv
import json
import os
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
import database as db

console = Console()
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def _timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def gerar_backup():
    console.print(Panel(
        "[bold white]💾 BACKUP DE DADOS — TABELA DE PRODUTOS[/bold white]",
        border_style="white", expand=False,
    ))

    formato = Prompt.ask(
        "[cyan]Formato do backup[/cyan]",
        choices=["csv", "json", "ambos"],
        default="ambos",
    )

    tabela = Prompt.ask(
        "[cyan]Tabela para backup[/cyan]",
        choices=["produtos", "categorias", "ambas"],
        default="produtos",
    )

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    ts = _timestamp()
    arquivos = []

    if tabela in ("produtos", "ambas"):
        dados = db.prod_listar()
        if formato in ("csv", "ambos"):
            arq = _backup_csv(dados, f"backup_produtos_{ts}.csv",
                              ["id","nome","descricao","preco","estoque","categoria_nome","ativo","criado_em"])
            arquivos.append(arq)
        if formato in ("json", "ambos"):
            arq = _backup_json(dados, f"backup_produtos_{ts}.json")
            arquivos.append(arq)

    if tabela in ("categorias", "ambas"):
        dados = db.cat_listar()
        if formato in ("csv", "ambos"):
            arq = _backup_csv(dados, f"backup_categorias_{ts}.csv",
                              ["id","nome","descricao","ativo","criado_em"])
            arquivos.append(arq)
        if formato in ("json", "ambos"):
            arq = _backup_json(dados, f"backup_categorias_{ts}.json")
            arquivos.append(arq)

    console.print(f"\n[bold green]✔ Backup concluído![/bold green] {len(arquivos)} arquivo(s) gerado(s):\n")
    for arq in arquivos:
        tamanho = os.path.getsize(arq)
        console.print(f"  [green]→[/green] [white]{arq}[/white] [dim]({tamanho:,} bytes)[/dim]")


def _backup_csv(dados, nome_arq, campos):
    caminho = os.path.join(OUTPUT_DIR, nome_arq)
    with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        writer.writeheader()
        for row in dados:
            writer.writerow({k: row.get(k, "") for k in campos})
    console.print(f"[dim]  CSV gerado: {nome_arq} ({len(dados)} registros)[/dim]")
    return caminho


def _backup_json(dados, nome_arq):
    caminho = os.path.join(OUTPUT_DIR, nome_arq)
    payload = {
        "gerado_em":   datetime.now().isoformat(),
        "total":       len(dados),
        "dados":       dados,
    }
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
    console.print(f"[dim]  JSON gerado: {nome_arq} ({len(dados)} registros)[/dim]")
    return caminho
