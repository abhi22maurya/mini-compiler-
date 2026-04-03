from flask import Flask, request, jsonify, render_template
import sys
import traceback

from lexer import Lexer
from parser import Parser, ParseError
from semantic import SemanticAnalyzer, SemanticError
from optimizer import Optimizer
from codegen import CodeGenerator
from vm import VM

app = Flask(__name__)

def format_error(e, source):
    err_str = f"Error: {e}\n"
    if hasattr(e, 'line') and hasattr(e, 'col'):
        lines = source.split('\n')
        line_idx = e.line - 1
        if 0 <= line_idx < len(lines):
            code_line = lines[line_idx]
            err_str += f"  {e.line} | {code_line}\n"
            spacing = " " * (e.col - 1 if e.col > 0 else 0)
            err_str += f"    | {spacing}^\n"
    return err_str

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compile', methods=['POST'])
def compile_code():
    data = request.json
    source = data.get('source', '')
    
    response = {
        'tokens': [],
        'bytecode': [],
        'output': [],
        'error': None
    }
    
    try:
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        for tok in tokens:
            if tok.type != 'EOF':
                response['tokens'].append(f"&lt;{tok.type}, '{tok.value}'&gt;")
                
        parser = Parser(tokens)
        ast = parser.parse()
        
        optimizer = Optimizer()
        ast = optimizer.optimize(ast)
        
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
        
        generator = CodeGenerator()
        instructions, functions = generator.build(ast)
        
        for i, inst in enumerate(instructions):
            response['bytecode'].append(f"{i:04d} {inst}")
            
        vm = VM(instructions, functions)
        response['output'] = vm.run()
        
    except (ParseError, SemanticError) as e:
        response['error'] = format_error(e, source)
    except Exception as e:
        response['error'] = f"Fatal Error: {e}"
        
    return jsonify(response)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
