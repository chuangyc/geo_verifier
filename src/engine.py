import math
from typing import Dict, Any, List, Optional, Tuple, Set
from src.models import Building, City
from src.spatial_index import CitySpatialIndex
from src.dsl_parser import (
    AstNode, RuleNode, PropertyAccess, FunctionCall,
    Literal, BinaryOp, parse_rule
)

class EvaluationError(Exception):
    pass

class RuleViolation:
    """Represents a pair of buildings violating a specific rule."""
    def __init__(self, rule: RuleNode, b1: Building, b2: Building, reason: str):
        self.rule = rule
        self.b1 = b1
        self.b2 = b2
        self.reason = reason

def evaluate_ast(node: AstNode, env: Dict[str, Building]) -> Any:
    """Evaluates an AST node given a variable environment of buildings."""
    if isinstance(node, Literal):
        return node.value
        
    elif isinstance(node, PropertyAccess):
        if node.var_name not in env:
            raise EvaluationError(f"Undefined variable: {node.var_name}")
        b = env[node.var_name]
        try:
            val = getattr(b, node.prop_name)
            return val
        except AttributeError:
            # Handle missing arbitrary properties safely
            return None
            
    elif isinstance(node, FunctionCall):
        if node.func_name == "distance":
            if node.args[0] not in env or node.args[1] not in env:
                raise EvaluationError("Distance function arguments must be defined variables (e.g. A, B).")
            b1 = env[node.args[0]]
            b2 = env[node.args[1]]
            return math.hypot(b1.x - b2.x, b1.y - b2.y)
        else:
            raise EvaluationError(f"Unknown function: {node.func_name}")
            
    elif isinstance(node, BinaryOp):
        left_val = evaluate_ast(node.left, env)
        right_val = evaluate_ast(node.right, env)
        
        if node.op in ("&&", "and"):
            return bool(left_val) and bool(right_val)
        elif node.op in ("||", "or"):
            return bool(left_val) or bool(right_val)
            
        if left_val is None or right_val is None:
            # If a property was missing, comparison returns False safely.
            # e.g. checking color == color where one is missing
            return False
            
        try:
            if node.op == "==": return left_val == right_val
            elif node.op == "!=": return left_val != right_val
            elif node.op == ">": return left_val > right_val
            elif node.op == "<": return left_val < right_val
            elif node.op == ">=": return left_val >= right_val
            elif node.op == "<=": return left_val <= right_val
            else:
                raise EvaluationError(f"Unknown operator: {node.op}")
        except TypeError:
            # Handled heterogeneous comparison (e.g. string vs float)
            return False
            
    return False

def extract_proximity_radius(node: AstNode, is_negated: bool) -> Optional[float]:
    """
    Analyzes AST to find proximity conditions (distance < R).
    is_negated is True if the node is in the `then` clause (a violation means false constraint).
    """
    if isinstance(node, BinaryOp):
        # distance(A, B) OP Literal
        if isinstance(node.left, FunctionCall) and node.left.func_name == 'distance' and isinstance(node.right, Literal):
            val = float(node.right.value)
            if is_negated:
                if node.op in ('>', '>=', '!='): return val
            else:
                if node.op in ('<', '<=', '=='): return val
                
        # Literal OP distance(A, B)
        if isinstance(node.right, FunctionCall) and node.right.func_name == 'distance' and isinstance(node.left, Literal):
            val = float(node.left.value)
            if is_negated:
                if node.op in ('<', '<=', '!='): return val
            else:
                if node.op in ('>', '>=', '=='): return val
                
        # Recurse
        l_rad = extract_proximity_radius(node.left, is_negated)
        r_rad = extract_proximity_radius(node.right, is_negated)
        if l_rad is not None and r_rad is not None:
            return max(l_rad, r_rad) # worst-case bound
        return l_rad or r_rad
        
    return None

class RuleEngine:
    def __init__(self, city: City):
        self.city = city
        self.index = CitySpatialIndex(city)
        # Use simple variable names for pairwise rules
        self.var1 = 'A'
        self.var2 = 'B'

    def evaluate_rule(self, rule_str: str) -> List[RuleViolation]:
        """Evaluates a DSL string against the city and returns a list of violations."""
        try:
            rule = parse_rule(rule_str)
        except Exception as e:
            raise ValueError(f"Failed to parse rule '{rule_str}': {e}")
            
        # Determine if we can optimize with KD-Tree
        r_cond = extract_proximity_radius(rule.condition, is_negated=False)
        r_cons = extract_proximity_radius(rule.constraint, is_negated=True)
        
        radius = None
        if r_cond is not None and r_cons is not None:
            radius = max(r_cond, r_cons)
        else:
            radius = r_cond or r_cons
            
        candidate_pairs: List[Tuple[Building, Building]] = []
        
        if radius is not None:
            candidate_pairs = self.index.find_pairs_within_distance(radius + 0.001)
        else:
            # Fallback to O(N^2) if no proximity constraint is found
            b = self.city.buildings
            n = len(b)
            for i in range(n):
                for j in range(i + 1, n):
                    candidate_pairs.append((b[i], b[j]))
                    
        violations = []
        for b1, b2 in candidate_pairs:
            # Pairings are bidirectional, evaluate A=b1, B=b2 and A=b2, B=b1
            self._check_pair(rule, b1, b2, violations)
            self._check_pair(rule, b2, b1, violations)
            
        return violations
        
    def _check_pair(self, rule: RuleNode, b1: Building, b2: Building, violations: List[RuleViolation]):
        env = {self.var1: b1, self.var2: b2}
        try:
            condition_met = evaluate_ast(rule.condition, env)
            if condition_met:
                constraint_met = evaluate_ast(rule.constraint, env)
                if not constraint_met:
                    msg = f"Rule violated: '{rule.raw}'"
                    violations.append(RuleViolation(rule, b1, b2, msg))
        except EvaluationError:
            pass # Skip if evaluation fails due to missing attributes
