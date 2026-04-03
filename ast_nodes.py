class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class VarDecl(ASTNode):
    def __init__(self, name, var_type, expr, line, col):
        self.name = name
        self.var_type = var_type  # Can be a string like 'TYPE_INT' or 'TYPE_INT[]'
        self.expr = expr
        self.line = line
        self.col = col

class Assign(ASTNode):
    def __init__(self, name, expr, line, col):
        self.name = name
        self.expr = expr
        self.line = line
        self.col = col

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class IfElse(ASTNode):
    def __init__(self, condition, if_block, else_block, line, col):
        self.condition = condition
        self.if_block = if_block
        self.else_block = else_block
        self.line = line
        self.col = col

class WhileLoop(ASTNode):
    def __init__(self, condition, block, line, col):
        self.condition = condition
        self.block = block
        self.line = line
        self.col = col

class FuncDecl(ASTNode):
    def __init__(self, name, params, return_type, block, line, col):
        self.name = name
        self.params = params  # List of (name, type) tuples
        self.return_type = return_type
        self.block = block
        self.line = line
        self.col = col

class FuncCall(ASTNode):
    def __init__(self, name, args, line, col):
        self.name = name
        self.args = args # List of expressions
        self.line = line
        self.col = col

class ReturnStmt(ASTNode):
    def __init__(self, expr, line, col):
        self.expr = expr
        self.line = line
        self.col = col

class BinOp(ASTNode):
    def __init__(self, left, op, right, line, col):
        self.left = left
        self.op = op # TokenType
        self.right = right
        self.line = line
        self.col = col

class UnaryOp(ASTNode):
    def __init__(self, op, expr, line, col):
        self.op = op # TokenType
        self.expr = expr
        self.line = line
        self.col = col

class Literal(ASTNode):
    def __init__(self, value, lit_type, line, col):
        self.value = value
        self.lit_type = lit_type # TokenType.INT, FLOAT, BOOL, STRING
        self.line = line
        self.col = col

class ArrayLiteral(ASTNode):
    def __init__(self, elements, line, col):
        self.elements = elements
        self.line = line
        self.col = col

class Identifier(ASTNode):
    def __init__(self, name, line, col):
        self.name = name
        self.line = line
        self.col = col

class IndexExpr(ASTNode):
    def __init__(self, name, index_expr, line, col):
        self.name = name
        self.index_expr = index_expr
        self.line = line
        self.col = col

class IndexAssign(ASTNode):
    def __init__(self, name, index_expr, expr, line, col):
        self.name = name
        self.index_expr = index_expr
        self.expr = expr
        self.line = line
        self.col = col
