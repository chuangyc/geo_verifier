from lark import Lark, Transformer, v_args
from dataclasses import dataclass
from typing import Any, List, Union

@dataclass
class AstNode:
    pass

@dataclass
class PropertyAccess(AstNode):
    var_name: str
    prop_name: str

@dataclass
class FunctionCall(AstNode):
    func_name: str
    args: List[str]

@dataclass
class Literal(AstNode):
    value: Any

@dataclass
class BinaryOp(AstNode):
    op: str
    left: AstNode
    right: AstNode

@dataclass
class RuleNode(AstNode):
    raw: str
    condition: AstNode
    constraint: AstNode

dsl_grammar = """
    ?start: rule
    
    rule: "when" expr "then" expr
    
    ?expr: and_expr (OR_OP and_expr)*
    ?and_expr: compare_expr (AND_OP compare_expr)*
    
    ?compare_expr: value (COMPARE_OP value)?
    
    OR_OP: "||" | "or"
    AND_OP: "&&" | "and"
    COMPARE_OP: "==" | "!=" | ">=" | "<=" | ">" | "<"
    
    ?value: property_access
          | function_call
          | string_literal
          | number
    
    property_access: CNAME "." CNAME
    function_call: CNAME "(" CNAME "," CNAME ")"
    
    string_literal: /"[^"]*"/ | /'[^']*'/
    number: SIGNED_NUMBER
    
    %import common.CNAME
    %import common.SIGNED_NUMBER
    %import common.WS
    %ignore WS
"""

class ASTTransformer(Transformer):
    @v_args(inline=True)
    def rule(self, condition, constraint):
        return RuleNode(raw="", condition=condition, constraint=constraint)

    def expr(self, args):
        if len(args) == 1:
            return args[0]
        # Left-associative fold for OR
        node = args[0]
        i = 1
        while i < len(args):
            op = args[i].value
            right = args[i+1]
            node = BinaryOp(op=op, left=node, right=right)
            i += 2
        return node

    def and_expr(self, args):
        if len(args) == 1:
            return args[0]
        # Left-associative fold for AND
        node = args[0]
        i = 1
        while i < len(args):
            op = args[i].value
            right = args[i+1]
            node = BinaryOp(op=op, left=node, right=right)
            i += 2
        return node

    def compare_expr(self, args):
        if len(args) == 1:
            return args[0]
        return BinaryOp(op=args[1], left=args[0], right=args[2])

    @v_args(inline=True)
    def property_access(self, var_name, prop_name):
        return PropertyAccess(var_name=str(var_name), prop_name=str(prop_name))

    @v_args(inline=True)
    def function_call(self, func_name, arg1, arg2):
        return FunctionCall(func_name=str(func_name), args=[str(arg1), str(arg2)])

    @v_args(inline=True)
    def string_literal(self, s):
        # Remove surrounding quotes
        val = str(s)
        if val.startswith("'") and val.endswith("'"):
            val = val[1:-1]
        elif val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        return Literal(value=val)

    @v_args(inline=True)
    def number(self, n):
        # Convert to float
        return Literal(value=float(n))

# Shared parser instance
parser = Lark(dsl_grammar, start='start', parser='lalr')
transformer = ASTTransformer()

def parse_rule(rule_text: str) -> RuleNode:
    """
    Parses a DSL rule string into an executable AST.
    """
    tree = parser.parse(rule_text)
    ast = transformer.transform(tree)
    ast.raw = rule_text
    return ast
