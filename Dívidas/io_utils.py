"""Entrada JSON, relatorio textual e configuracao de logs."""

import json
import logging
import re
from pathlib import Path
from typing import List, Tuple

from modelos import Debt, DebtPayoffProblem, SearchResult


def load_test_cases(path: Path) -> List[Tuple[str, DebtPayoffProblem]]:
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    cases = []
    for case in data["casos"]:
        debts = [Debt(**debt) for debt in case["dividas"]]
        cases.append((
            case["nome"],
            DebtPayoffProblem(debts, case["orcamento_mensal"], case["passo"]),
        ))
    return cases


def configure_logger(log_path: Path) -> logging.Logger:
    logger = logging.getLogger(str(log_path))
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def safe_label(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def write_solution_plan(report, problem: DebtPayoffProblem, result: SearchResult) -> None:
    report.write(
        f"\n  Plano Otimo de Quitacao ({result.months} meses | "
        f"Custo Total Juros+Multas: R$ {result.total_cost:.2f}):\n"
    )
    header = "  Mes | Saldos Iniciais (R$)      | Pagamentos Alocados (R$)  | Juros   | Multas  | Custo Acum."
    report.write(header + "\n  " + "-" * (len(header) - 2) + "\n")
    for month, (state, action, interest, fines, cumulative) in enumerate(result.path, 1):
        report.write(
            f"  {month:>3} | {str(list(state)).ljust(25)} | "
            f"{str(list(action)).ljust(25)} | R$ {interest:>4} | "
            f"R$ {fines:>4} | R$ {cumulative:>6}\n"
        )
    report.write(f"  Fim | {str(list(problem.goal_state)).ljust(25)} | Dividas 100% quitadas!\n")
