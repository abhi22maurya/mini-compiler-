from ast_nodes import *
from lexer import TokenType

class Instruction:
    def __init__(self, opcode, *operands):
        self.opcode = opcode
        self.operands = operands
        
    def __repr__(self):
        return f"{self.opcode} " + " ".join(map(str, self.operands))

class CodeGenerator:
    def __init__(self):
        self.instructions = []
        self.functions = {} 
        
    def generate(self, node):
        method_name = f'gen_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_gen)
        return visitor(node)

    def generic_gen(self, node):
        raise Exception(f"No gen_{type(node).__name__} method")

    def build(self, program_node):
        self.generate(program_node)
        return self.instructions, self.functions

    def emit(self, opcode, *operands):
        inst = Instruction(opcode, *operands)
        self.instructions.append(inst)
        return len(self.instructions) - 1

    def gen_Program(self, node: Program):
        for stmt in node.statements:
            self.generate(stmt)
        self.emit('HALT')

    def gen_VarDecl(self, node: VarDecl):
        self.generate(node.expr)
        self.emit('STORE', node.name)

    def gen_Assign(self, node: Assign):
        self.generate(node.expr)
        self.emit('STORE', node.name)
        
    def gen_IndexAssign(self, node: IndexAssign):
        self.generate(node.expr)
        self.generate(node.index_expr)
        self.emit('INDEX_STORE', node.name)

    def gen_Block(self, node: Block):
        for stmt in node.statements:
            self.generate(stmt)

    def gen_IfElse(self, node: IfElse):
        self.generate(node.condition)
        jump_if_false_idx = self.emit('JMP_IF_FALSE', -1) 
        
        self.generate(node.if_block)
        
        if node.else_block:
            jump_end_idx = self.emit('JMP', -1) 
            self.instructions[jump_if_false_idx].operands = (len(self.instructions),)
            self.generate(node.else_block)
            self.instructions[jump_end_idx].operands = (len(self.instructions),)
        else:
            self.instructions[jump_if_false_idx].operands = (len(self.instructions),)

    def gen_WhileLoop(self, node: WhileLoop):
        start_idx = len(self.instructions)
        self.generate(node.condition)
        
        jump_if_false_idx = self.emit('JMP_IF_FALSE', -1)
        self.generate(node.block)
        self.emit('JMP', start_idx)
        
        self.instructions[jump_if_false_idx].operands = (len(self.instructions),)

    def gen_FuncDecl(self, node: FuncDecl):
        jump_over = self.emit('JMP', -1)
        start_idx = len(self.instructions)
        
        for p_name, _ in reversed(node.params):
            self.emit('STORE', p_name)
            
        self.generate(node.block)
        
        self.emit('CONST', 0)
        self.emit('RETURN')
        
        self.functions[node.name] = start_idx
        self.instructions[jump_over].operands = (len(self.instructions),)

    def gen_ReturnStmt(self, node: ReturnStmt):
        self.generate(node.expr)
        self.emit('RETURN')

    def gen_FuncCall(self, node: FuncCall):
        if node.name == 'print':
            self.generate(node.args[0])
            self.emit('PRINT')
            self.emit('CONST', 0)
            return
            
        for arg in node.args:
            self.generate(arg)
        self.emit('CALL', node.name)

    def gen_BinOp(self, node: BinOp):
        self.generate(node.left)
        self.generate(node.right)
        
        op_map = {
            TokenType.PLUS: 'ADD',
            TokenType.MINUS: 'SUB',
            TokenType.MUL: 'MUL',
            TokenType.DIV: 'DIV',
            TokenType.EQ: 'EQ',
            TokenType.NEQ: 'NEQ',
            TokenType.LT: 'LT',
            TokenType.GT: 'GT',
            TokenType.LTE: 'LTE',
            TokenType.GTE: 'GTE',
            TokenType.AND: 'AND',
            TokenType.OR: 'OR'
        }
        self.emit(op_map[node.op])

    def gen_UnaryOp(self, node: UnaryOp):
        self.generate(node.expr)
        if node.op == TokenType.MINUS:
            self.emit('NEG')
        elif node.op == TokenType.NOT:
            self.emit('NOT')

    def gen_Literal(self, node: Literal):
        self.emit('CONST', node.value)
        
    def gen_ArrayLiteral(self, node: ArrayLiteral):
        for el in node.elements:
            self.generate(el)
        self.emit('BUILD_ARRAY', len(node.elements))

    def gen_Identifier(self, node: Identifier):
        self.emit('LOAD', node.name)
        
    def gen_IndexExpr(self, node: IndexExpr):
        self.generate(node.index_expr)
        self.emit('INDEX_LOAD', node.name)
