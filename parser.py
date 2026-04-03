from lexer import TokenType
from ast_nodes import *

class ParseError(Exception):
    def __init__(self, message, line, col):
        super().__init__(message)
        self.line = line
        self.col = col

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1] # Return EOF

    def consume(self, expected_type):
        tok = self.current_token()
        if tok.type == expected_type:
            self.pos += 1
            return tok
        raise ParseError(f"Expected {expected_type}, got {tok.type} '{tok.value}'", tok.line, tok.column)

    def parse_type(self):
        tok = self.current_token()
        if tok.type not in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT, TokenType.TYPE_BOOL, TokenType.TYPE_STRING):
            raise ParseError(f"Expected type, got {tok.type}", tok.line, tok.column)
        base_type = tok.type
        self.pos += 1
        
        # Check for array brackets
        if self.current_token().type == TokenType.LBRACKET:
            self.consume(TokenType.LBRACKET)
            self.consume(TokenType.RBRACKET)
            return f"{base_type}[]"
            
        return base_type

    def parse(self):
        statements = []
        while self.current_token().type != TokenType.EOF:
            statements.append(self.parse_statement())
        return Program(statements)

    def parse_statement(self):
        tok = self.current_token()
        if tok.type == TokenType.LET:
            return self.parse_var_decl()
        elif tok.type == TokenType.FN:
            return self.parse_func_decl()
        elif tok.type == TokenType.IF:
            return self.parse_if_stmt()
        elif tok.type == TokenType.WHILE:
            return self.parse_while_stmt()
        elif tok.type == TokenType.RETURN:
            return self.parse_return_stmt()
        elif tok.type == TokenType.LBRACE:
            return self.parse_block()
        else:
            if tok.type == TokenType.IDENTIFIER:
                next_tok = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else None
                if next_tok and next_tok.type == TokenType.ASSIGN:
                    return self.parse_assign_stmt()
                elif next_tok and next_tok.type == TokenType.LBRACKET:
                    # Could be index assignment arr[0] = 5;
                    return self.parse_index_assign_stmt()
                elif next_tok and next_tok.type == TokenType.LPAREN:
                    stmt = self.parse_expr()
                    self.consume(TokenType.SEMICOLON)
                    return stmt
            
            raise ParseError(f"Unexpected token {tok.type}", tok.line, tok.column)

    def parse_var_decl(self):
        tok = self.current_token()
        self.consume(TokenType.LET)
        name_tok = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.COLON)
        
        var_type = self.parse_type()
        
        self.consume(TokenType.ASSIGN)
        expr = self.parse_expr()
        self.consume(TokenType.SEMICOLON)
        
        return VarDecl(name_tok.value, var_type, expr, tok.line, tok.column)

    def parse_assign_stmt(self):
        name_tok = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.ASSIGN)
        expr = self.parse_expr()
        self.consume(TokenType.SEMICOLON)
        return Assign(name_tok.value, expr, name_tok.line, name_tok.column)
        
    def parse_index_assign_stmt(self):
        name_tok = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.LBRACKET)
        index_expr = self.parse_expr()
        self.consume(TokenType.RBRACKET)
        self.consume(TokenType.ASSIGN)
        expr = self.parse_expr()
        self.consume(TokenType.SEMICOLON)
        return IndexAssign(name_tok.value, index_expr, expr, name_tok.line, name_tok.column)

    def parse_return_stmt(self):
        tok = self.current_token()
        self.consume(TokenType.RETURN)
        expr = self.parse_expr()
        self.consume(TokenType.SEMICOLON)
        return ReturnStmt(expr, tok.line, tok.column)

    def parse_block(self):
        self.consume(TokenType.LBRACE)
        statements = []
        while self.current_token().type != TokenType.RBRACE and self.current_token().type != TokenType.EOF:
            statements.append(self.parse_statement())
        self.consume(TokenType.RBRACE)
        return Block(statements)

    def parse_if_stmt(self):
        tok = self.current_token()
        self.consume(TokenType.IF)
        self.consume(TokenType.LPAREN)
        condition = self.parse_expr()
        self.consume(TokenType.RPAREN)
        if_block = self.parse_block()
        
        else_block = None
        if self.current_token().type == TokenType.ELSE:
            self.consume(TokenType.ELSE)
            else_block = self.parse_block()
            
        return IfElse(condition, if_block, else_block, tok.line, tok.column)

    def parse_while_stmt(self):
        tok = self.current_token()
        self.consume(TokenType.WHILE)
        self.consume(TokenType.LPAREN)
        condition = self.parse_expr()
        self.consume(TokenType.RPAREN)
        block = self.parse_block()
        return WhileLoop(condition, block, tok.line, tok.column)

    def parse_func_decl(self):
        tok = self.current_token()
        self.consume(TokenType.FN)
        name_tok = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.LPAREN)
        
        params = []
        if self.current_token().type != TokenType.RPAREN:
            while True:
                p_name = self.consume(TokenType.IDENTIFIER).value
                self.consume(TokenType.COLON)
                p_type = self.parse_type()
                params.append((p_name, p_type))
                if self.current_token().type == TokenType.COMMA:
                    self.consume(TokenType.COMMA)
                else:
                    break
        self.consume(TokenType.RPAREN)
        
        self.consume(TokenType.COLON)
        r_type = self.parse_type()
        
        block = self.parse_block()
        return FuncDecl(name_tok.value, params, r_type, block, tok.line, tok.column)

    # --- EXPRESSIONS ---

    def parse_expr(self):
        return self.parse_logical_or()

    def parse_logical_or(self):
        node = self.parse_logical_and()
        while self.current_token().type == TokenType.OR:
            op_tok = self.current_token()
            self.pos += 1
            right = self.parse_logical_and()
            node = BinOp(node, op_tok.type, right, node.line, node.col)
        return node

    def parse_logical_and(self):
        node = self.parse_equality()
        while self.current_token().type == TokenType.AND:
            op_tok = self.current_token()
            self.pos += 1
            right = self.parse_equality()
            node = BinOp(node, op_tok.type, right, node.line, node.col)
        return node
        
    def parse_equality(self):
        node = self.parse_relational()
        while self.current_token().type in (TokenType.EQ, TokenType.NEQ):
            op_tok = self.current_token()
            self.pos += 1
            right = self.parse_relational()
            node = BinOp(node, op_tok.type, right, node.line, node.col)
        return node

    def parse_relational(self):
        node = self.parse_additive()
        while self.current_token().type in (TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE):
            op_tok = self.current_token()
            self.pos += 1
            right = self.parse_additive()
            node = BinOp(node, op_tok.type, right, node.line, node.col)
        return node

    def parse_additive(self):
        node = self.parse_multiplicative()
        while self.current_token().type in (TokenType.PLUS, TokenType.MINUS):
            op_tok = self.current_token()
            self.pos += 1
            right = self.parse_multiplicative()
            node = BinOp(node, op_tok.type, right, node.line, node.col)
        return node

    def parse_multiplicative(self):
        node = self.parse_unary()
        while self.current_token().type in (TokenType.MUL, TokenType.DIV):
            op_tok = self.current_token()
            self.pos += 1
            right = self.parse_unary()
            node = BinOp(node, op_tok.type, right, node.line, node.col)
        return node

    def parse_unary(self):
        tok = self.current_token()
        if tok.type in (TokenType.MINUS, TokenType.NOT):
            self.pos += 1
            expr = self.parse_unary()
            return UnaryOp(tok.type, expr, tok.line, tok.column)
        return self.parse_primary()

    def parse_primary(self):
        tok = self.current_token()
        if tok.type == TokenType.LPAREN:
            self.consume(TokenType.LPAREN)
            node = self.parse_expr()
            self.consume(TokenType.RPAREN)
            return node
        elif tok.type == TokenType.LBRACKET:
            # Array Literal
            self.consume(TokenType.LBRACKET)
            elements = []
            if self.current_token().type != TokenType.RBRACKET:
                while True:
                    elements.append(self.parse_expr())
                    if self.current_token().type == TokenType.COMMA:
                        self.consume(TokenType.COMMA)
                    else:
                        break
            self.consume(TokenType.RBRACKET)
            return ArrayLiteral(elements, tok.line, tok.column)
        elif tok.type == TokenType.INT:
            self.pos += 1
            return Literal(tok.value, TokenType.TYPE_INT, tok.line, tok.column)
        elif tok.type == TokenType.FLOAT:
            self.pos += 1
            return Literal(tok.value, TokenType.TYPE_FLOAT, tok.line, tok.column)
        elif tok.type == TokenType.STRING:
            self.pos += 1
            return Literal(tok.value, TokenType.TYPE_STRING, tok.line, tok.column)
        elif tok.type == TokenType.TRUE:
            self.pos += 1
            return Literal(True, TokenType.TYPE_BOOL, tok.line, tok.column)
        elif tok.type == TokenType.FALSE:
            self.pos += 1
            return Literal(False, TokenType.TYPE_BOOL, tok.line, tok.column)
        elif tok.type == TokenType.IDENTIFIER:
            name = tok.value
            self.pos += 1
            if self.current_token().type == TokenType.LPAREN:
                # Function call
                self.consume(TokenType.LPAREN)
                args = []
                if self.current_token().type != TokenType.RPAREN:
                    while True:
                        args.append(self.parse_expr())
                        if self.current_token().type == TokenType.COMMA:
                            self.consume(TokenType.COMMA)
                        else:
                            break
                self.consume(TokenType.RPAREN)
                return FuncCall(name, args, tok.line, tok.column)
            elif self.current_token().type == TokenType.LBRACKET:
                # Index expression array[0]
                self.consume(TokenType.LBRACKET)
                idx = self.parse_expr()
                self.consume(TokenType.RBRACKET)
                return IndexExpr(name, idx, tok.line, tok.column)
            else:
                return Identifier(name, tok.line, tok.column)
        
        raise ParseError(f"Unexpected token {tok.type} '{tok.value}' in expression", tok.line, tok.column)
