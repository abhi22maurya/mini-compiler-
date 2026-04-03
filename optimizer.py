from ast_nodes import *
from lexer import TokenType

class OptimizerType:
    # A simple pass visitor for the AST
    pass

class Optimizer:
    def __init__(self):
        pass

    def optimize(self, node):
        method_name = f'opt_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_opt)
        return visitor(node)

    def generic_opt(self, node):
        return node

    def opt_Program(self, node: Program):
        for i in range(len(node.statements)):
            node.statements[i] = self.optimize(node.statements[i])
        return node

    def opt_VarDecl(self, node: VarDecl):
        node.expr = self.optimize(node.expr)
        return node

    def opt_Assign(self, node: Assign):
        node.expr = self.optimize(node.expr)
        return node
        
    def opt_IndexAssign(self, node: IndexAssign):
        node.index_expr = self.optimize(node.index_expr)
        node.expr = self.optimize(node.expr)
        return node

    def opt_Block(self, node: Block):
        for i in range(len(node.statements)):
            node.statements[i] = self.optimize(node.statements[i])
        return node

    def opt_IfElse(self, node: IfElse):
        node.condition = self.optimize(node.condition)
        node.if_block = self.optimize(node.if_block)
        if node.else_block:
            node.else_block = self.optimize(node.else_block)
        return node

    def opt_WhileLoop(self, node: WhileLoop):
        node.condition = self.optimize(node.condition)
        node.block = self.optimize(node.block)
        return node

    def opt_FuncDecl(self, node: FuncDecl):
        node.block = self.optimize(node.block)
        return node
        
    def opt_ReturnStmt(self, node: ReturnStmt):
        node.expr = self.optimize(node.expr)
        return node
        
    def opt_FuncCall(self, node: FuncCall):
        for i in range(len(node.args)):
            node.args[i] = self.optimize(node.args[i])
        return node
        
    def opt_ArrayLiteral(self, node: ArrayLiteral):
        for i in range(len(node.elements)):
            node.elements[i] = self.optimize(node.elements[i])
        return node
        
    def opt_IndexExpr(self, node: IndexExpr):
        node.index_expr = self.optimize(node.index_expr)
        return node
        
    def opt_UnaryOp(self, node: UnaryOp):
        node.expr = self.optimize(node.expr)
        if isinstance(node.expr, Literal):
            if node.op == TokenType.MINUS and type(node.expr.value) in (int, float):
                return Literal(-node.expr.value, node.expr.lit_type, node.line, node.col)
            if node.op == TokenType.NOT and type(node.expr.value) == bool:
                return Literal(not node.expr.value, node.expr.lit_type, node.line, node.col)
        return node

    def opt_BinOp(self, node: BinOp):
        node.left = self.optimize(node.left)
        node.right = self.optimize(node.right)
        
        # Constant Folding
        if isinstance(node.left, Literal) and isinstance(node.right, Literal):
            # Only fold if they are numbers (for addition we can fold strings too!)
            if node.left.lit_type in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT) and \
               node.right.lit_type in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT):
                a = node.left.value
                b = node.right.value
                val = None
                if node.op == TokenType.PLUS: val = a + b
                elif node.op == TokenType.MINUS: val = a - b
                elif node.op == TokenType.MUL: val = a * b
                elif node.op == TokenType.DIV: 
                    if b != 0: val = a // b if type(a)==int and type(b)==int else a / b
                
                if val is not None:
                    res_type = TokenType.TYPE_FLOAT if type(val) == float else TokenType.TYPE_INT
                    # print(f"Optimizer: Folded {a} and {b} into {val}")
                    return Literal(val, res_type, node.line, node.col)
                    
            elif node.left.lit_type == TokenType.TYPE_STRING and node.right.lit_type == TokenType.TYPE_STRING:
                if node.op == TokenType.PLUS:
                    val = node.left.value + node.right.value
                    return Literal(val, TokenType.TYPE_STRING, node.line, node.col)
        return node
