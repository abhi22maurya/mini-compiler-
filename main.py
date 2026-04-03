import sys
from lexer import Lexer
from parser import Parser, ParseError
from semantic import SemanticAnalyzer, SemanticError
from optimizer import Optimizer
from codegen import CodeGenerator
from vm import VM

def print_error(e, source):
    print(f"\n\033[91mError: {e}\033[0m")
    if hasattr(e, 'line') and hasattr(e, 'col'):
        lines = source.split('\n')
        line_idx = e.line - 1
        if 0 <= line_idx < len(lines):
            code_line = lines[line_idx]
            print(f"  {e.line} | {code_line}")
            # Ensure col is at least 1 to avoid negative spacing
            spacing = " " * (e.col - 1 if e.col > 0 else 0)
            print(f"    | {spacing}\033[93m^\033[0m")
    print()

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <file.nv>")
        sys.exit(1)
        
    filename = sys.argv[1]
    
    with open(filename, 'r') as f:
        source = f.read()

    print(f"--- Compiling {filename} ---")
    
    try:
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        optimizer = Optimizer()
        ast = optimizer.optimize(ast)
        
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
        
        generator = CodeGenerator()
        instructions, functions = generator.build(ast)
            
        print("\n--- Execution ---")
        vm = VM(instructions, functions)
        vm.run()

    except (ParseError, SemanticError) as e:
        print_error(e, source)
        sys.exit(1)
    except SyntaxError as e:
        # Lexer raises syntax error
        print(f"\n\033[91m{e}\033[0m")
        sys.exit(1)
    except Exception as e:
        print(f"\n\033[91mInternal Error: {e}\033[0m")
        sys.exit(1)

if __name__ == '__main__':
    main()
