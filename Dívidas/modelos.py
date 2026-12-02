"""Modelos de dados e regras do problema de quitacao de dividas."""

from dataclasses import dataclass
import math
from typing import List, Tuple


@dataclass(frozen=True)
class Debt:
    name: str
    initial_balance: int
    monthly_rate: float
    min_payment: int
    late_fee: int


@dataclass
class SearchResult:
    algorithm: str
    found: bool
    total_cost: int
    months: int
    expanded_nodes: int
    generated_nodes: int
    max_frontier_size: int
    execution_time_ms: float
    peak_memory_kb: float
    path: List[Tuple[Tuple[int, ...], Tuple[int, ...], int, int, int]]


class DebtPayoffProblem:
    """Espaco de estados e operadores para uma instancia de dividas."""

    def __init__(self, debts: List[Debt], monthly_budget: int, step_size: int):
        self.debts = debts
        self.num_debts = len(debts)
        self.monthly_budget = monthly_budget
        self.step_size = step_size
        self.initial_state = tuple(debt.initial_balance for debt in debts)
        self.goal_state = tuple(0 for _ in debts)
        self.rates_desc_order = sorted(
            range(self.num_debts),
            key=lambda index: debts[index].monthly_rate,
            reverse=True,
        )

    def is_goal(self, state: Tuple[int, ...]) -> bool:
        return state == self.goal_state

    def generate_actions(self, state: Tuple[int, ...]) -> List[Tuple[int, ...]]:
        total_debt = sum(state)
        if total_debt == 0:
            return []
        if total_debt <= self.monthly_budget:
            return [state]

        actions: List[Tuple[int, ...]] = []
        allocation = [0] * self.num_debts

        def backtrack(debt_index: int, remaining_budget: int) -> None:
            balance = state[debt_index]
            if debt_index == self.num_debts - 1:
                payment = min(balance, remaining_budget)
                allocation[debt_index] = payment
                if sum(allocation) == self.monthly_budget:
                    actions.append(tuple(allocation))
                return
            if balance == 0 or remaining_budget == 0:
                allocation[debt_index] = 0
                backtrack(debt_index + 1, remaining_budget)
                return

            max_payment = min(balance, remaining_budget)
            candidates = set(range(0, max_payment + 1, self.step_size))
            if balance <= remaining_budget:
                candidates.add(balance)
            if remaining_budget <= balance:
                candidates.add(remaining_budget)
            for payment in sorted(candidates):
                allocation[debt_index] = payment
                backtrack(debt_index + 1, remaining_budget - payment)

        backtrack(0, self.monthly_budget)
        return actions

    def apply_action(
        self, state: Tuple[int, ...], action: Tuple[int, ...]
    ) -> Tuple[Tuple[int, ...], int, int]:
        next_balances = []
        total_interest = 0
        total_fines = 0
        for index, debt in enumerate(self.debts):
            balance = state[index]
            payment = action[index]
            if balance == 0:
                next_balances.append(0)
                continue
            required_min = min(balance, debt.min_payment)
            fine = debt.late_fee if payment < required_min else 0
            remaining = balance - payment
            interest = math.ceil(remaining * debt.monthly_rate) if remaining > 0 else 0
            next_balances.append(remaining + interest + fine)
            total_interest += interest
            total_fines += fine
        return tuple(next_balances), total_interest, total_fines

    def heuristic(self, state: Tuple[int, ...]) -> int:
        if state == self.goal_state:
            return 0
        active = [
            [state[index], self.debts[index].monthly_rate]
            for index in self.rates_desc_order
            if state[index] > 0
        ]
        estimated_interest = 0
        for _ in range(100):
            if not active:
                break
            budget = self.monthly_budget
            next_active = []
            for balance, rate in active:
                if budget > 0:
                    payment = min(balance, budget)
                    balance -= payment
                    budget -= payment
                if balance > 0:
                    interest = math.ceil(balance * rate)
                    estimated_interest += interest
                    next_active.append([balance + interest, rate])
            active = next_active
        return estimated_interest
