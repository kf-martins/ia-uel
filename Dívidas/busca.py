"""Implementacao das buscas UCS e A* com instrumentacao detalhada."""

import heapq
import itertools
import logging
import time
import tracemalloc
from typing import Dict, List, Tuple

from modelos import DebtPayoffProblem, SearchResult


def run_search(
    problem: DebtPayoffProblem,
    use_heuristic: bool,
    logger: logging.Logger,
) -> SearchResult:
    algorithm = "A* (Busca Informada)" if use_heuristic else "Custo Uniforme / UCS (Busca Cega)"
    logger.info("INICIO algoritmo=%s estado_inicial=%s", algorithm, problem.initial_state)
    tracemalloc.start()
    start_time = time.perf_counter()
    counter = itertools.count()
    initial_h = problem.heuristic(problem.initial_state) if use_heuristic else 0
    logger.info("Heuristica inicial h=%d", initial_h)
    frontier: List[Tuple[int, int, int, Tuple[int, ...], list]] = [
        (initial_h, 0, next(counter), problem.initial_state, [])
    ]
    best_g: Dict[Tuple[int, ...], int] = {problem.initial_state: 0}
    expanded_nodes = 0
    generated_nodes = 1
    max_frontier_size = 1

    while frontier:
        max_frontier_size = max(max_frontier_size, len(frontier))
        f_cost, g_cost, _, current_state, path = heapq.heappop(frontier)
        if g_cost > best_g.get(current_state, float("inf")):
            logger.info("DESCARTADO estado_obsoleto=%s g=%d", current_state, g_cost)
            continue
        expanded_nodes += 1
        logger.info(
            "EXPANSA #%d estado=%s g=%d h=%d f=%d fronteira=%d",
            expanded_nodes,
            current_state,
            g_cost,
            f_cost - g_cost,
            f_cost,
            len(frontier),
        )
        if problem.is_goal(current_state):
            result = _build_result(
                algorithm, True, g_cost, path, expanded_nodes, generated_nodes,
                max_frontier_size, start_time
            )
            logger.info("OBJETIVO encontrado custo=%d meses=%d", result.total_cost, result.months)
            tracemalloc.stop()
            return result

        actions = problem.generate_actions(current_state)
        logger.info("SUCESSORES estado=%s quantidade=%d", current_state, len(actions))
        for action in actions:
            next_state, interest, fines = problem.apply_action(current_state, action)
            step_cost = interest + fines
            new_g = g_cost + step_cost
            generated_nodes += 1
            heuristic_cost = problem.heuristic(next_state) if use_heuristic else 0
            logger.info(
                "SUCESSOR acao=%s proximo=%s juros=%d multas=%d custo_passo=%d g=%d h=%d f=%d",
                action, next_state, interest, fines, step_cost, new_g,
                heuristic_cost, new_g + heuristic_cost,
            )
            if new_g < best_g.get(next_state, float("inf")):
                best_g[next_state] = new_g
                heapq.heappush(
                    frontier,
                    (
                        new_g + heuristic_cost,
                        new_g,
                        next(counter),
                        next_state,
                        path + [(current_state, action, interest, fines, new_g)],
                    ),
                )
                logger.info("INSERIDO estado=%s fronteira=%d", next_state, len(frontier))
            else:
                logger.info("PODADO estado=%s motivo=custo_nao_melhor", next_state)

    result = _build_result(
        algorithm, False, -1, [], expanded_nodes, generated_nodes,
        max_frontier_size, start_time
    )
    logger.info("FALHA objetivo_nao_encontrado")
    tracemalloc.stop()
    return result


def _build_result(
    algorithm: str,
    found: bool,
    total_cost: int,
    path: list,
    expanded_nodes: int,
    generated_nodes: int,
    max_frontier_size: int,
    start_time: float,
) -> SearchResult:
    _, peak_memory = tracemalloc.get_traced_memory()
    return SearchResult(
        algorithm=algorithm,
        found=found,
        total_cost=total_cost,
        months=len(path),
        expanded_nodes=expanded_nodes,
        generated_nodes=generated_nodes,
        max_frontier_size=max_frontier_size,
        execution_time_ms=(time.perf_counter() - start_time) * 1000.0,
        peak_memory_kb=peak_memory / 1024.0,
        path=path,
    )
