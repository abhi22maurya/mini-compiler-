from ast_nodes import *
from lexer import TokenType

class SemanticError(Exception):
    def __init__(self, message, line, col):
        super().__init__(message)
        self.line = line
        self.col = col

class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {}
        self.parent = parent

    def define(self, name, type_info, line, col):
        if name in self.symbols:
            raise SemanticError(f"Duplicate declaration of '{name}'", line, col)
        self.symbols[name] = type_info

    def resolve(self, name, line, col):
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.resolve(name, line, col)
        raise SemanticError(f"Undefined symbol '{name}'", line, col)

class SemanticAnalyzer:
    def __init__(self):
        self.global_env = SymbolTable()
        self.current_env = self.global_env
        self.functions = {} # name -> (return_type, [param_types])
        
        # Built-in function print
        self.functions['print'] = (TokenType.TYPE_INT, [TokenType.TYPE_INT])
        self.global_env.define('print', 'FUNC', 0, 0)

    def analyze(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        if hasattr(node, 'line'):
            raise SemanticError(f"No visit_{type(node).__name__} method", node.line, node.col)
        raise Exception(f"No visit_{type(node).__name__} method")

    def visit_Program(self, node: Program):
        for stmt in node.statements:
            self.analyze(stmt)

    def visit_VarDecl(self, node: VarDecl):
        expr_type = self.analyze(node.expr)
        
        # Allow implicit float promotion
        if node.var_type == TokenType.TYPE_FLOAT and expr_type == TokenType.TYPE_INT:
            pass # Valid
        elif expr_type != node.var_type:
            raise SemanticError(f"Type mismatch. Expected {node.var_type}, got {expr_type}", node.line, node.col)
            
        self.current_env.define(node.name, node.var_type, node.line, node.col)

    def visit_Assign(self, node: Assign):
        var_type = self.current_env.resolve(node.name, node.line, node.col)
        expr_type = self.analyze(node.expr)
        
        if var_type == TokenType.TYPE_FLOAT and expr_type == TokenType.TYPE_INT:
            pass # Valid
        elif var_type != expr_type:
            raise SemanticError(f"Type mismatch. Expected {var_type}, got {expr_type}", node.line, node.col)
            
    def visit_IndexAssign(self, node: IndexAssign):
        arr_type = self.current_env.resolve(node.name, node.line, node.col)
        if not arr_type.endswith('[]'):
             raise SemanticError(f"'{node.name}' is not an array", node.line, node.col)
             
        idx_type = self.analyze(node.index_expr)
        if idx_type != TokenType.TYPE_INT:
            raise SemanticError(f"Array index must be an integer", node.line, node.col)
            
        expr_type = self.analyze(node.expr)
        base_type = arr_type[:-2]
        if expr_type != base_type:
             raise SemanticError(f"Type mismatch in array assignment. Expected {base_type}, got {expr_type}", node.line, node.col)

    def visit_Block(self, node: Block):
        previous_env = self.current_env
        self.current_env = SymbolTable(parent=previous_env)
        
        for stmt in node.statements:
            self.analyze(stmt)
            
        self.current_env = previous_env

    def visit_IfElse(self, node: IfElse):
        cond_type = self.analyze(node.condition)
        if cond_type != TokenType.TYPE_BOOL:
             raise SemanticError(f"If condition must be a boolean", node.line, node.col)
        self.analyze(node.if_block)
        if node.else_block:
            self.analyze(node.else_block)

    def visit_WhileLoop(self, node: WhileLoop):
        cond_type = self.analyze(node.condition)
        if cond_type != TokenType.TYPE_BOOL:
             raise SemanticError(f"While condition must be a boolean", node.line, node.col)
        self.analyze(node.block)

    def visit_FuncDecl(self, node: FuncDecl):
        if node.name in self.functions:
            raise SemanticError(f"Function '{node.name}' already defined", node.line, node.col)
            
        param_types = [p_type for _, p_type in node.params]
        self.functions[node.name] = (node.return_type, param_types)
        
        previous_env = self.current_env
        self.current_env = SymbolTable(parent=self.global_env) 
        
        for p_name, p_type in node.params:
            self.current_env.define(p_name, p_type, node.line, node.col)
            
        self.analyze(node.block)
        
        self.current_env = previous_env

    def visit_ReturnStmt(self, node: ReturnStmt):
        return self.analyze(node.expr)

    def visit_FuncCall(self, node: FuncCall):
        if node.name == 'print':
            self.analyze(node.args[0])
            return TokenType.TYPE_INT

        if node.name not in self.functions:
             raise SemanticError(f"Undefined function '{node.name}'", node.line, node.col)
             
        ret_type, expected_params = self.functions[node.name]
        
        if len(node.args) != len(expected_params):
             raise SemanticError(f"Function '{node.name}' expects {len(expected_params)} arguments, got {len(node.args)}", node.line, node.col)
             
        for i, arg in enumerate(node.args):
            arg_type = self.analyze(arg)
            expected_type = expected_params[i]
            if expected_type == TokenType.TYPE_FLOAT and arg_type == TokenType.TYPE_INT:
                pass
            elif arg_type != expected_type:
                 raise SemanticError(f"Argument type mismatch. Expected {expected_type}, got {arg_type}", node.line, node.col)
                 
        return ret_type

    def visit_BinOp(self, node: BinOp):
        left_t = self.analyze(node.left)
        right_t = self.analyze(node.right)
        
        # String concatenation
        if node.op == TokenType.PLUS and left_t == TokenType.TYPE_STRING and right_t == TokenType.TYPE_STRING:
             return TokenType.TYPE_STRING
             
        # Arithmetic ops
        if node.op in (TokenType.PLUS, TokenType.MINUS, TokenType.MUL, TokenType.DIV):
            if left_t not in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT) or right_t not in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT):
                raise SemanticError(f"Arithmetic operators require numeric operands", node.line, node.col)
            if left_t == TokenType.TYPE_FLOAT or right_t == TokenType.TYPE_FLOAT:
                return TokenType.TYPE_FLOAT
            return TokenType.TYPE_INT
            
        # Relational ops
        if node.op in (TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE, TokenType.EQ, TokenType.NEQ):
            return TokenType.TYPE_BOOL
            
        # Logical ops
        if node.op in (TokenType.AND, TokenType.OR):
            if left_t != TokenType.TYPE_BOOL or right_t != TokenType.TYPE_BOOL:
                raise SemanticError(f"Logical operators require boolean operands", node.line, node.col)
            return TokenType.TYPE_BOOL

        raise SemanticError(f"Unknown binop {node.op}", node.line, node.col)

    def visit_UnaryOp(self, node: UnaryOp):
        expr_t = self.analyze(node.expr)
        if node.op == TokenType.NOT:
            if expr_t != TokenType.TYPE_BOOL:
                raise SemanticError(f"Operator '!' requires boolean operand", node.line, node.col)
            return TokenType.TYPE_BOOL
        elif node.op == TokenType.MINUS:
            if expr_t not in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT):
                raise SemanticError(f"Operator '-' requires numeric operand", node.line, node.col)
            return expr_t

    def visit_Literal(self, node: Literal):
        return node.lit_type
        
    def visit_ArrayLiteral(self, node: ArrayLiteral):
        if len(node.elements) == 0:
            raise SemanticError(f"Empty arrays not supported", node.line, node.col)
            
        first_t = self.analyze(node.elements[0])
        for el in node.elements[1:]:
            t = self.analyze(el)
            if t != first_t:
                raise SemanticError(f"Mixed array types not supported. Expected {first_t}, got {t}", node.line, node.col)
        return f"{first_t}[]"

    def visit_Identifier(self, node: Identifier):
        return self.current_env.resolve(node.name, node.line, node.col)

    def visit_IndexExpr(self, node: IndexExpr):
        arr_t = self.current_env.resolve(node.name, node.line, node.col)
        if not arr_t.endswith('[]'):
             raise SemanticError(f"'{node.name}' is not an array", node.line, node.col)
             
        idx_t = self.analyze(node.index_expr)
        if idx_t != TokenType.TYPE_INT:
             raise SemanticError(f"Array index must be integer", node.line, node.col)
             
        return arr_t[:-2]
