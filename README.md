# Phases of Compiler

## Project Purpose
"Phases of Compiler" is a polished, demo-ready, interactive compiler visualization project. It shows the working of compiler phases in real time, with special emphasis on Code Optimization (CO) and Code Generation (CG). The GUI is built using Python and Tkinter, and provides a progressive, real-time experience representing the pipeline of compiler operations.

## Features
- **Interactive UI**: A desktop application that visualizes compiler phases processing source code dynamically.
- **Language Detection**: Automatically infers if the source code resembles C/C++, Java, or Python.
- **Perfect BODMAS Logic**: It handles arithmetic precedence (`*`, `/`, `%` bind tighter than `+`, `-`) and parentheses correctly using the shunting-yard algorithm and AST (Abstract Syntax Tree) generation.
- **Progressive Flow**: Animated visual steps through Lexical Analysis, Syntax Analysis, Semantic Analysis, Intermediate Code Gen, Code Optimization, and Code Generation.
- **Deep Explanations**: Note popups for each phase explaining what tokens, trees, and optimizations occurred for the exact input provided.
- **Advanced Optimization**: Performs Constant Folding, Copy Propagation, and Dead Code Elimination (DCE) in the TAC.

## Supported Constructs & Operators
Because compilers depend strongly on the host language, this tool focuses on a universal educational subset primarily representing arithmetic and variable assignments.

**Operators Supported**:
- `+` (Addition)
- `-` (Subtraction)
- `*` (Multiplication)
- `/` (Division)
- `%` (Modulus)
- `(` and `)` (Parentheses)
- `=` (Assignment)

**Constructs Supported**:
- Variable assignments (e.g. `x = 5 + 3 * 2`)
- Pure arithmetic expressions (e.g. `(10 + 2) * 3 - 4 / 2`)
- Unary minus via a transformation trick (handled dynamically at parse time)

## How BODMAS/Precedence is Handled
The engine employs a Shunting-Yard Parser strategy inside the `CompilerEngine`:
1. Lexical analysis splits the expressions into valid tokens.
2. The Syntax Analysis phase uses precedence rules (`*`, `/`, `%` = 2, `+`, `-` = 1) to correctly map mathematical expressions into an Abstract Syntax Tree (AST).
3. Post-parsing, the TAC generator walks the AST, generating temporaries correctly mapped to the AST's precedence structure. This guarantees that `a + b * c` executes `b * c` first, matching BODMAS.

## How to Run
### Prerequisites
- Python 3.7+ installed.
- Requires only the standard library (`tkinter` and `re`). No external pip dependencies are needed.

### Running the Application
Open a terminal in the project folder and run:
```bash
python main.py
```

## Sample Inputs
Try the predefined samples from the dropdown menu, or enter your own code snippets:

**C-like Arithmetic**:
```c
int main() {
    int a = 10;
    int b = 20;
    int c = a + b * (30 / 2);
    return 0;
}
```

**Java-like Assignment**:
```java
public class Main {
    public static void main(String[] args) {
        x = 5 + 3 * 2;
        y = x % 4;
        System.out.println(y);
    }
}
```

**Complex BODMAS**:
```python
result = (10 + 2) * 3 - 4 / 2;
```

## Current Limitations
- This tool is an educational visualizer, not a full production compiler.
- It parses a very specific, limited subset of programming concepts (variable assignment and arithmetic).
- Loop, conditional, and function definitions are recognized but bypassed; their inner arithmetic blocks are processed independently for demonstration purposes.
- Semantic Analysis only conducts basic undeclared variable checks, assuming everything else corresponds to generic mathematical valid formats.
