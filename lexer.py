import re

class TokenType:
    # Keywords
    LET = 'LET'
    IF = 'IF'
    ELSE = 'ELSE'
    WHILE = 'WHILE'
    FN = 'FN'
    RETURN = 'RETURN'
    
    # Types
    TYPE_INT = 'TYPE_INT'
    TYPE_FLOAT = 'TYPE_FLOAT'
    TYPE_BOOL = 'TYPE_BOOL'
    TYPE_STRING = 'TYPE_STRING'
    
    # Booleans
    TRUE = 'TRUE'
    FALSE = 'FALSE'
    
    # Literals
    INT = 'INT'
    FLOAT = 'FLOAT'
    STRING = 'STRING'
    IDENTIFIER = 'IDENTIFIER'
    
    # Operators
    ASSIGN = 'ASSIGN'
    PLUS = 'PLUS'
    MINUS = 'MINUS'
    MUL = 'MUL'
    DIV = 'DIV'
    EQ = 'EQ'
    NEQ = 'NEQ'
    LT = 'LT'
    GT = 'GT'
    LTE = 'LTE'
    GTE = 'GTE'
    AND = 'AND'
    OR = 'OR'
    NOT = 'NOT'
    
    # Punctuation
    LPAREN = 'LPAREN'
    RPAREN = 'RPAREN'
    LBRACE = 'LBRACE'
    RBRACE = 'RBRACE'
    LBRACKET = 'LBRACKET'
    RBRACKET = 'RBRACKET'
    COLON = 'COLON'
    SEMICOLON = 'SEMICOLON'
    COMMA = 'COMMA'
    
    EOF = 'EOF'

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, line={self.line}, col={self.column})"

KEYWORDS = {
    'let': TokenType.LET,
    'if': TokenType.IF,
    'else': TokenType.ELSE,
    'while': TokenType.WHILE,
    'fn': TokenType.FN,
    'return': TokenType.RETURN,
    'int': TokenType.TYPE_INT,
    'float': TokenType.TYPE_FLOAT,
    'bool': TokenType.TYPE_BOOL,
    'string': TokenType.TYPE_STRING,
    'true': TokenType.TRUE,
    'false': TokenType.FALSE,
}

class Lexer:
    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char = self.source[self.pos] if len(self.source) > 0 else None

    def advance(self):
        self.pos += 1
        self.column += 1
        if self.pos >= len(self.source):
            self.current_char = None
        else:
            self.current_char = self.source[self.pos]

    def advance_line(self):
        self.line += 1
        self.column = 0
        self.advance()
        
    def peek(self):
        peek_pos = self.pos + 1
        return self.source[peek_pos] if peek_pos < len(self.source) else None

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            if self.current_char == '\n':
                self.advance_line()
                continue
            self.advance()

    def skip_comment(self):
        while self.current_char is not None and self.current_char != '\n':
            self.advance()

    def number(self):
        start_col = self.column
        result = ''
        is_float = False
        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                if is_float:
                    break
                is_float = True
            result += self.current_char
            self.advance()
            
        if is_float:
            return Token(TokenType.FLOAT, float(result), self.line, start_col)
        return Token(TokenType.INT, int(result), self.line, start_col)

    def identifier(self):
        start_col = self.column
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
            
        token_type = KEYWORDS.get(result, TokenType.IDENTIFIER)
        return Token(token_type, result, self.line, start_col)

    def string(self):
        start_col = self.column
        result = ''
        self.advance() # Skip opening quote
        while self.current_char is not None and self.current_char != '"':
            if self.current_char == '\\':
                self.advance() # Skip backslash
                if self.current_char == 'n': result += '\n'
                elif self.current_char == 't': result += '\t'
                elif self.current_char == '"': result += '"'
                elif self.current_char == '\\': result += '\\'
                else: result += self.current_char
            else:
                result += self.current_char
            self.advance()
            
        if self.current_char == '"':
            self.advance() # Skip closing quote
            
        return Token(TokenType.STRING, result, self.line, start_col)

    def get_next_token(self):
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
                
            if self.current_char == '/' and self.peek() == '/':
                self.skip_comment()
                continue

            if self.current_char.isalpha() or self.current_char == '_':
                return self.identifier()
                
            if self.current_char.isdigit():
                return self.number()
                
            if self.current_char == '"':
                return self.string()
            
            char = self.current_char
            line = self.line
            col = self.column
            
            # Double-char tokens
            if char == '=' and self.peek() == '=':
                self.advance(); self.advance()
                return Token(TokenType.EQ, '==', line, col)
            elif char == '!' and self.peek() == '=':
                self.advance(); self.advance()
                return Token(TokenType.NEQ, '!=', line, col)
            elif char == '<' and self.peek() == '=':
                self.advance(); self.advance()
                return Token(TokenType.LTE, '<=', line, col)
            elif char == '>' and self.peek() == '=':
                self.advance(); self.advance()
                return Token(TokenType.GTE, '>=', line, col)
            elif char == '&' and self.peek() == '&':
                self.advance(); self.advance()
                return Token(TokenType.AND, '&&', line, col)
            elif char == '|' and self.peek() == '|':
                self.advance(); self.advance()
                return Token(TokenType.OR, '||', line, col)

            # Single-char tokens
            self.advance()
            if char == '=': return Token(TokenType.ASSIGN, '=', line, col)
            if char == '+': return Token(TokenType.PLUS, '+', line, col)
            if char == '-': return Token(TokenType.MINUS, '-', line, col)
            if char == '*': return Token(TokenType.MUL, '*', line, col)
            if char == '/': return Token(TokenType.DIV, '/', line, col)
            if char == '<': return Token(TokenType.LT, '<', line, col)
            if char == '>': return Token(TokenType.GT, '>', line, col)
            if char == '!': return Token(TokenType.NOT, '!', line, col)
            if char == '(': return Token(TokenType.LPAREN, '(', line, col)
            if char == ')': return Token(TokenType.RPAREN, ')', line, col)
            if char == '{': return Token(TokenType.LBRACE, '{', line, col)
            if char == '}': return Token(TokenType.RBRACE, '}', line, col)
            if char == '[': return Token(TokenType.LBRACKET, '[', line, col)
            if char == ']': return Token(TokenType.RBRACKET, ']', line, col)
            if char == ':': return Token(TokenType.COLON, ':', line, col)
            if char == ';': return Token(TokenType.SEMICOLON, ';', line, col)
            if char == ',': return Token(TokenType.COMMA, ',', line, col)

            raise SyntaxError(f"Lexer Error: Unrecognized character '{char}' at line {line}, col {col}")

        return Token(TokenType.EOF, None, self.line, self.column)

    def tokenize(self):
        tokens = []
        while True:
            tok = self.get_next_token()
            tokens.append(tok)
            if tok.type == TokenType.EOF:
                break
        return tokens
