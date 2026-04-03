# Nova Compiler Language

Nova is a statically-typed, custom programming language and compiler toolchain written entirely in Python from scratch. Built as an academic project to explore the inner workings of compiler design, this repository contains the entire pipeline: a Lexer, a Recursive Descent Parser, a Semantic analyzer with Type Checking, an AST Optimizer, a Bytecode Generator, and a custom Stack-Based Virtual Machine.

No external parsing tools (like Yacc, PLY, or Bison) were used. The compiler is completely hand-written. 

A web-based interactive visualizer is included in this repository to trace how raw code gets systematically broken down into instruction bytecode before execution.

---

## Features

- **Static Typing**: Strict enforcement of `int`, `float`, `bool`, and `string` types.
- **Advanced Data Structures**: Full support for memory arrays (`int[]`, `string[]`) and nested indexing (`arr[0] = 5;`).
- **Complete Control Flow**: Supports nested `if/else` logic and `while` loops.
- **Recursive Functions**: Supports `fn` declarations with localized scope, parameter passing, and recursive depth.
- **Constant Folding Optimizer**: An active AST compilation pass that pre-calculates static mathematical properties at compile-time to reduce VM bytecode footprint.
- **Intelligent Error Tracing**: Throws visual compiler errors pointing to the exact row and column in the source code where a type mismatch or syntax crash occurred.
- **Custom Virtual Machine Runtime**: A stack-based execution environment capable of dynamic string concatenation, array manipulation, and isolated memory environment framing.

---

## One-Click Installation (For Grading/Evaluation)

To make evaluation as simple as possible without worrying about manual environment setups or mismatched pip versions, this project includes auto-run scripts. These scripts will automatically verify Python, create an isolated virtual environment, install the tiny UI server dependency, and launch the visual dashboard securely.

**If you are on Windows:**
1. Download or clone this folder.
2. Double-click the `run.bat` file.
3. Open `http://127.0.0.1:5001` in your browser.

**If you are on macOS / Linux:**
1. Open your terminal in this folder.
2. Run `bash run.sh`.
3. Open `http://127.0.0.1:5001` in your browser.

### Command Line Mode (No UI)
If you prefer to skip the UI entirely and test the raw compiler against scripts via standard terminal output:
```bash
python main.py examples/advanced.nv
```

---

## Architecture Breakdown

If you are evaluating this project, here is a quick overview of how the pipeline processes the files:

1. **`lexer.py`:** Reads the raw `.nv` text file character by character. Groups letters, symbols, and operators into a massive list of individual structural `Tokens`. Tracks line and column definitions.
2. **`parser.py`:** A Recursive Descent parser that groups the flat list of Tokens into an Abstract Syntax Tree (AST). It enforces the language's grammar and mathematical precedence (PEMDAS).
3. **`optimizer.py`:** Recursively walks the AST. If it finds binary operators calculating raw constants (e.g., `5 * 10 * 2`), it calculates them during compilation and overwrites the node with a single `Literal(100)` to save the computer effort.
4. **`semantic.py`:** Walk the AST to make sure the programmer didn't make fatal logic errors. It tracks variable scopes, blocks assigning strings to `int` variables, and ensures array sizes match. 
5. **`codegen.py`:** Converts the validated AST into a linear list of `OpCodes` (Virtual instruction bytes). Uses "back-patching" to handle `while` and `if` conditional jumps.
6. **`vm.py`:** The Virtual Machine environment. It initializes a stack, spins up memory frames, loops blindly over the OpCodes, and dynamically manipulates memory to print outputs.

---
*Created as a 3rd-year engineering compiler design project.*
