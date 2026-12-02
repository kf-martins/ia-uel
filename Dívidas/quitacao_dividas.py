"""Executa os casos de quitacao e grava relatorio.txt e logs individuais."""

from pathlib import Path

from busca import run_search
from io_utils import configure_logger, load_test_cases, safe_label, write_solution_plan


BASE_DIR = Path(__file__).resolve().parent


class ReportOutput:
    """Escreve simultaneamente no relatorio e no console."""

    def __init__(self, report) -> None:
        self.report = report

    def write(self, text: str) -> None:
        self.report.write(text)
        self.report.flush()
        print(text, end="", flush=True)


def main() -> None:
    summary_rows = []
    with (BASE_DIR / "relatorio.txt").open("w", encoding="utf-8") as report:
        output = ReportOutput(report)
        output.write("=" * 95 + "\n")
        output.write("UNIVERSIDADE ESTADUAL DE LONDRINA - 2COP015: INTELIGENCIA ARTIFICIAL\n")
        output.write("TRABALHO I: OTIMIZACAO DE QUITACAO DE MULTIPLAS DIVIDAS (UCS vs. A*)\n")
        output.write("=" * 95 + "\n")

        for title, problem in load_test_cases(BASE_DIR / "casos_testes.json"):
            output.write(f"\n{'#' * 95}\n")
            output.write(
                f"{title} | Orcamento Mensal: R$ {problem.monthly_budget} | "
                f"Passo: R$ {problem.step_size}\n"
            )
            for debt in problem.debts:
                output.write(
                    f"  - {debt.name}: Saldo = R$ {debt.initial_balance}, "
                    f"Juros = {debt.monthly_rate * 100:.1f}% a.m., "
                    f"Minimo = R$ {debt.min_payment}, Multa = R$ {debt.late_fee}\n"
                )

            results = []
            label = safe_label(title)
            for use_heuristic, prefix in ((False, "ucs"), (True, "astar")):
                logger = configure_logger(BASE_DIR / f"log-{prefix}-{label}.txt")
                result = run_search(problem, use_heuristic, logger)
                for handler in logger.handlers:
                    handler.close()
                results.append(result)
                output.write(f"\n  [{result.algorithm}]\n")
                output.write(
                    f"    Custo Otimo: R$ {result.total_cost} | Meses: {result.months} | "
                    f"Nos Expandidos: {result.expanded_nodes} | Nos Gerados: {result.generated_nodes} | "
                    f"Fronteira Max.: {result.max_frontier_size}\n"
                )
                output.write(
                    f"    Tempo: {result.execution_time_ms:.2f} ms | "
                    f"Pico de Memoria: {result.peak_memory_kb:.2f} KB\n"
                )
                summary_rows.append((title.split(":")[0], result))

            write_solution_plan(output, problem, results[1])

        output.write(f"\n{'=' * 95}\nTABELA COMPARATIVA CONSOLIDADA (PARA RELATORIO)\n")
        output.write("=" * 95 + "\n")
        output.write(
            f"{'Caso':<10} | {'Estrategia':<33} | {'Custo':<8} | {'Expandidos':<10} | "
            f"{'Fronteira':<10} | {'Tempo (ms)':<10} | {'Memoria (KB)':<12}\n"
        )
        output.write("-" * 95 + "\n")
        for case_label, result in summary_rows:
            output.write(
                f"{case_label:<10} | {result.algorithm:<33} | R$ {result.total_cost:<5} | "
                f"{result.expanded_nodes:<10} | {result.max_frontier_size:<10} | "
                f"{result.execution_time_ms:<10.2f} | {result.peak_memory_kb:<12.2f}\n"
            )
        output.write("=" * 95 + "\n")


if __name__ == "__main__":
    main()
