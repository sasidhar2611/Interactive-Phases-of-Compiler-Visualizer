import tkinter as tk
from tkinter import ttk, messagebox
from compiler_engine import CompilerEngine

class PhaseBox(tk.Frame):
    def __init__(self, parent, title, is_large=False):
        super().__init__(parent, bg="white", highlightbackground="#34495e", highlightthickness=2)
        font_size = 13 if is_large else 11
        
        self.title_lbl = tk.Label(self, text=title, bg="white", font=("Arial", font_size, "bold"), fg="#2c3e50")
        self.title_lbl.pack(pady=5)
        
        self.canvas = tk.Canvas(self, bg="#ecf0f1", height=20 if is_large else 15, highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=10, pady=5)
        self.rect = self.canvas.create_rectangle(0, 0, 0, 20 if is_large else 15, fill="#2ecc71", tags="progress")
        
        self.status_lbl = tk.Label(self, text="Waiting...", bg="white", font=("Arial", 10 if is_large else 9), fg="#7f8c8d")
        self.status_lbl.pack(pady=2)
        
        self.note_btn = tk.Button(self, text="View Notes", command=self.show_note, state=tk.DISABLED, bg="#3498db", fg="white", relief=tk.FLAT, font=("Arial", 9, "bold"))
        self.note_btn.pack(pady=5)
        
        self.note_data = ""
        self.is_large = is_large
        
    def update_progress(self, percentage, status_text):
        self.update_idletasks()
        w = self.canvas.winfo_width()
        if w <= 1: w = 260
        self.canvas.coords(self.rect, 0, 0, w * (percentage/100.0), 20 if self.is_large else 15)
        self.status_lbl.config(text=status_text, fg="#e67e22")
        
    def set_active(self):
        self.config(highlightbackground="#f39c12", highlightthickness=3)
        
    def set_completed(self, note_data=None):
        self.config(highlightbackground="#2ecc71", highlightthickness=3)
        self.status_lbl.config(text="Completed", fg="#27ae60")
        if note_data:
            self.note_data = note_data
            self.note_btn.config(state=tk.NORMAL)
            
    def set_error(self, err_msg):
        self.config(highlightbackground="#e74c3c", highlightthickness=3)
        self.status_lbl.config(text=err_msg, fg="#c0392b")
        
    def reset(self):
        self.config(highlightbackground="#34495e", highlightthickness=2)
        self.canvas.coords(self.rect, 0, 0, 0, 20 if self.is_large else 15)
        self.status_lbl.config(text="Waiting...", fg="#7f8c8d")
        self.note_btn.config(state=tk.DISABLED)
        self.note_data = ""

    def show_note(self):
        top = tk.Toplevel(self)
        top.title(self.title_lbl.cget("text") + " - Details")
        top.geometry("600x500")
        top.configure(bg="white")
        txt = tk.Text(top, font=("Courier", 10), wrap=tk.WORD, bg="#fdfdfd")
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        txt.insert(tk.END, self.note_data)
        txt.config(state=tk.DISABLED)
        tk.Button(top, text="Close", command=top.destroy, bg="#e74c3c", fg="white", font=("Arial", 10, "bold")).pack(pady=5)


class CompilerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Phases of Compiler")
        self.root.geometry("1400x850")
        self.root.configure(bg="#ecf0f1")
        
        self.engine = CompilerEngine()
        self.is_running = False
        self.spinner_idx = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#ecf0f1")
        header_frame.pack(fill=tk.X, pady=10)
        tk.Label(header_frame, text="Code Generation", font=("Arial", 22, "bold"), bg="#ecf0f1", fg="#2c3e50").pack()
        tk.Label(header_frame, text="Interactive Phases of Compiler Visualizer", font=("Arial", 12, "italic"), bg="#ecf0f1", fg="#7f8c8d").pack()
        
        # Main Layout: 3 Columns
        self.main_pane = tk.Frame(self.root, bg="#ecf0f1")
        self.main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.main_pane.columnconfigure(0, weight=1, minsize=300)
        self.main_pane.columnconfigure(1, weight=1, minsize=350)
        self.main_pane.columnconfigure(2, weight=2, minsize=500)
        self.main_pane.rowconfigure(0, weight=1)
        
        # --- Column 1: Input ---
        self.input_frame = tk.Frame(self.main_pane, bg="white", highlightbackground="#bdc3c7", highlightthickness=2)
        self.input_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        tk.Label(self.input_frame, text="Source Code Input", bg="white", font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=10)
        
        self.sample_var = tk.StringVar(value="Select Helper Sample")
        samples = ["Select Helper Sample", "C-like Arithmetic", "Java-like Assignment", "Python-like Math", "Complex BODMAS", "Semantic Error Demo"]
        self.sample_dropdown = ttk.OptionMenu(self.input_frame, self.sample_var, samples[0], *samples, command=self.load_sample)
        self.sample_dropdown.pack(pady=5)
        tk.Label(self.input_frame, text="Note: Choosing a sample just fills the text box.", bg="white", fg="#7f8c8d", font=("Arial", 8)).pack()
        
        self.code_text = tk.Text(self.input_frame, font=("Courier", 11), wrap=tk.NONE, bg="#fdfdfd")
        self.code_text.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        btn_frame = tk.Frame(self.input_frame, bg="white")
        btn_frame.pack(pady=10)
        
        self.start_btn = tk.Button(btn_frame, text="▶ Start", bg="#2ecc71", fg="white", font=("Arial", 11, "bold"), width=10, relief=tk.FLAT, command=self.start_compilation)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = tk.Button(btn_frame, text="↺ Reset", bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), width=10, relief=tk.FLAT, command=self.reset_ui)
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        self.lang_lbl = tk.Label(self.input_frame, text="Language: Not detected", bg="white", font=("Arial", 10, "italic"), fg="#7f8c8d")
        self.lang_lbl.pack(pady=10)
        
        # --- Column 2: Pipeline ---
        self.center_frame = tk.Frame(self.main_pane, bg="#ecf0f1")
        self.center_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        self.box_lexical = PhaseBox(self.center_frame, "1. Lexical Analysis")
        self.box_lexical.pack(fill=tk.X, pady=(0, 2))
        tk.Label(self.center_frame, text="⬇", font=("Arial", 16), bg="#ecf0f1", fg="#95a5a6").pack(pady=0)
        
        self.box_syntax = PhaseBox(self.center_frame, "2. Syntax Analysis")
        self.box_syntax.pack(fill=tk.X, pady=2)
        tk.Label(self.center_frame, text="⬇", font=("Arial", 16), bg="#ecf0f1", fg="#95a5a6").pack(pady=0)
        
        self.box_semantic = PhaseBox(self.center_frame, "3. Semantic Analysis")
        self.box_semantic.pack(fill=tk.X, pady=2)
        tk.Label(self.center_frame, text="⬇", font=("Arial", 16), bg="#ecf0f1", fg="#95a5a6").pack(pady=0)
        
        self.box_intermed = PhaseBox(self.center_frame, "4. Intermediate Code")
        self.box_intermed.pack(fill=tk.X, pady=2)
        tk.Label(self.center_frame, text="⬇", font=("Arial", 16), bg="#ecf0f1", fg="#95a5a6").pack(pady=0)
        
        self.box_co = PhaseBox(self.center_frame, "5. Code Optimization", is_large=True)
        self.box_co.pack(fill=tk.X, pady=2)
        tk.Label(self.center_frame, text="⬇", font=("Arial", 16), bg="#ecf0f1", fg="#95a5a6").pack(pady=0)
        
        self.box_cg = PhaseBox(self.center_frame, "6. Code Generation", is_large=True)
        self.box_cg.pack(fill=tk.X, pady=(2, 0))
        
        # --- Column 3: Details Panel ---
        self.right_frame = tk.Frame(self.main_pane, bg="white", highlightbackground="#bdc3c7", highlightthickness=2)
        self.right_frame.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
        
        tk.Label(self.right_frame, text="Code Generation and Other Phases", bg="white", font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=10)
        
        style = ttk.Style()
        style.configure("TNotebook", background="white")
        style.configure("TNotebook.Tab", font=("Arial", 10, "bold"), padding=[10, 5])
        
        self.notebook = ttk.Notebook(self.right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.tab_tokens = tk.Frame(self.notebook, bg="white")
        self.tab_ast = tk.Frame(self.notebook, bg="white")
        self.tab_tac = tk.Frame(self.notebook, bg="white")
        self.tab_opt = tk.Frame(self.notebook, bg="white")
        self.tab_target = tk.Frame(self.notebook, bg="white")
        self.tab_errors = tk.Frame(self.notebook, bg="white")
        
        self.notebook.add(self.tab_tokens, text="Tokens")
        self.notebook.add(self.tab_ast, text="Parse/AST")
        self.notebook.add(self.tab_tac, text="TAC")
        self.notebook.add(self.tab_opt, text="Optimized TAC")
        self.notebook.add(self.tab_target, text="Target Code")
        self.notebook.add(self.tab_errors, text="Warnings & Errors")
        
        self.txt_tokens = tk.Text(self.tab_tokens, font=("Courier", 10), bg="#fdfdfd", state=tk.DISABLED)
        self.txt_tokens.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.txt_ast = tk.Text(self.tab_ast, font=("Courier", 10), bg="#fdfdfd", state=tk.DISABLED)
        self.txt_ast.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.txt_tac = tk.Text(self.tab_tac, font=("Courier", 10), bg="#fdfdfd", state=tk.DISABLED)
        self.txt_tac.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.txt_opt = tk.Text(self.tab_opt, font=("Courier", 10), bg="#fdfdfd", state=tk.DISABLED)
        self.txt_opt.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.txt_target = tk.Text(self.tab_target, font=("Courier", 10), bg="#fdfdfd", state=tk.DISABLED)
        self.txt_target.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.txt_errors = tk.Text(self.tab_errors, font=("Courier", 10), bg="#fff0f0", state=tk.DISABLED)
        self.txt_errors.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status footer
        footer_frame = tk.Frame(self.root, bg="#ecf0f1")
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=5)
        
        self.status_spinner = tk.Label(footer_frame, text="", bg="#ecf0f1", font=("Courier", 16, "bold"), fg="#e67e22")
        self.status_spinner.pack(side=tk.LEFT, padx=10)
        
        self.global_status = tk.Label(footer_frame, text="Ready.", bg="#ecf0f1", font=("Arial", 12, "bold"), fg="#34495e")
        self.global_status.pack(side=tk.LEFT)

    def load_sample(self, choice):
        self.code_text.delete("1.0", tk.END)
        if choice == "C-like Arithmetic":
            self.code_text.insert(tk.END, "int main() {\n    int a = 10;\n    int b = 20;\n    int c = a + b * (30 / 2);\n    return 0;\n}")
        elif choice == "Java-like Assignment":
            self.code_text.insert(tk.END, "public class Main {\n    public static void main(String[] args) {\n        x = 5 + 3 * 2;\n        y = x % 4;\n        System.out.println(y);\n    }\n}")
        elif choice == "Python-like Math":
            self.code_text.insert(tk.END, "def calc():\n    radius = 10\n    pi = 3\n    area = pi * radius * radius\n    print(area)")
        elif choice == "Complex BODMAS":
            self.code_text.insert(tk.END, "result = (10 + 2) * 3 - 4 / 2;")
        elif choice == "Semantic Error Demo":
            self.code_text.insert(tk.END, "x = 10;\ny = x + z;\nerr = 5 / 0;")

    def set_tab_text(self, text_widget, content):
        text_widget.config(state=tk.NORMAL)
        text_widget.delete("1.0", tk.END)
        text_widget.insert(tk.END, content)
        text_widget.config(state=tk.DISABLED)

    def append_tab_text(self, text_widget, content):
        text_widget.config(state=tk.NORMAL)
        text_widget.insert(tk.END, content + "\n")
        text_widget.config(state=tk.DISABLED)

    def reset_ui(self):
        self.start_btn.config(state=tk.NORMAL)
        self.global_status.config(text="Ready.", fg="#34495e")
        self.lang_lbl.config(text="Language: Not detected")
        self.is_running = False
        
        self.box_lexical.reset()
        self.box_syntax.reset()
        self.box_semantic.reset()
        self.box_intermed.reset()
        self.box_co.reset()
        self.box_cg.reset()
        
        self.set_tab_text(self.txt_tokens, "")
        self.set_tab_text(self.txt_ast, "")
        self.set_tab_text(self.txt_tac, "")
        self.set_tab_text(self.txt_opt, "")
        self.set_tab_text(self.txt_target, "")
        self.set_tab_text(self.txt_errors, "")

    def update_spinner(self):
        if self.is_running:
            spin_chars = ['|', '/', '-', '\\']
            self.spinner_idx = (self.spinner_idx + 1) % len(spin_chars)
            self.status_spinner.config(text=spin_chars[self.spinner_idx])
            self.root.after(150, self.update_spinner)
        else:
            self.status_spinner.config(text="")

    def start_compilation(self):
        self.reset_ui()
        # REQUIREMENT: Always read directly from the user's text area
        code = self.code_text.get("1.0", "end-1c").strip()
        if not code:
            messagebox.showerror("Empty Input", "Please enter some source code in the left panel to compile, or select a sample from the dropdown.")
            return
            
        self.start_btn.config(state=tk.DISABLED)
        self.is_running = True
        self.update_spinner()
        
        lang = self.engine.detect_language(code)
        self.lang_lbl.config(text=f"Language: {lang}")
        
        self.global_status.config(text="Compiling...", fg="#f39c12")
        self.notebook.select(self.tab_tokens)
        self.box_lexical.set_active()
        self.animate_progress(self.box_lexical, "Scanning tokens...", 0, self.step_lexical_done)
        
    def animate_progress(self, box, status_text, current_val, callback):
        box.update_progress(current_val, status_text)
        if current_val < 100:
            self.root.after(30, self.animate_progress, box, status_text, current_val + 5, callback)
        else:
            self.root.after(200, callback)

    def step_lexical_done(self):
        code = self.code_text.get("1.0", "end-1c").strip()
        tokens, errors = self.engine.lexical_analysis(code)
        
        tokens_display = ""
        for t in tokens:
            tokens_display += f"Line {t.get('line', '?')}: [{t['type']}] -> {t['value']}\n"
        self.set_tab_text(self.txt_tokens, tokens_display)
        
        note_content = "LEXICAL ANALYSIS\n" + "="*30 + "\n"
        note_content += "This phase scans the source code character by character and groups them into tokens like keywords, identifiers, operators, numbers, and punctuation.\n\n"
        note_content += "Summary for this run:\n"
        note_content += f"- Input: Raw source code ({len(code.splitlines())} lines)\n"
        note_content += f"- Output: {len(tokens)} tokens extracted\n"
        note_content += f"- Notes: Detected language style as {self.engine.detect_language(code)}"
            
        if errors:
            self.append_tab_text(self.txt_errors, "LEXICAL ERRORS:\n" + "\n".join(errors))
            self.box_lexical.set_error("Lexical Error")
            self.box_lexical.note_data = note_content
            self.box_lexical.note_btn.config(state=tk.NORMAL)
            self.global_status.config(text="Compilation Failed at Lexical Analysis.", fg="#e74c3c")
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.notebook.select(self.tab_errors)
            return
            
        self.shared_tokens = tokens
        self.box_lexical.set_completed(note_content)
        self.notebook.select(self.tab_ast)
        self.box_syntax.set_active()
        self.animate_progress(self.box_syntax, "Building parse structure...", 0, self.step_syntax_done)

    def step_syntax_done(self):
        asts, errors = self.engine.syntax_analysis(self.shared_tokens)
        
        def print_ast(node, prefix=""):
            if not node: return ""
            res = ""
            
            val_str = ""
            if 'value' in node and isinstance(node['value'], (str, int, float)):
                val_str = f" {node['value']}"
            if 'name' in node:
                val_str = f" {node['name']}"
            if 'datatype' in node: val_str += f" ({node['datatype']})"
            
            res += f"[{node['type']}]{val_str}\n"
            
            children = []
            if 'left' in node and node['left']: children.append(node['left'])
            if 'right' in node and node['right']: children.append(node['right'])
            if 'statements' in node:
                for s in node['statements']: children.append(s)
            if 'body' in node: children.append(node['body'])
            if 'args' in node:
                for a in node['args']: children.append(a)
            if 'value' in node and isinstance(node['value'], dict):
                children.append(node['value'])
            
            for i, child in enumerate(children):
                is_last = (i == len(children) - 1)
                connector = "└─ " if is_last else "├─ "
                child_prefix = "   " if is_last else "│  "
                
                res += prefix + connector
                res += print_ast(child, prefix + child_prefix)
                
            return res
            
        ast_display = ""
        code_lines = self.code_text.get("1.0", "end-1c").split('\n')
        for ast in asts:
            line_num = ast.get('line', 1)
            line_text = code_lines[line_num - 1].strip() if line_num - 1 < len(code_lines) else ""
            ast_display += f"Line {line_num}: {line_text}\n"
            ast_display += print_ast(ast) + "\n"
            
        self.set_tab_text(self.txt_ast, ast_display)
        
        note_content = "SYNTAX ANALYSIS\n" + "="*30 + "\n"
        note_content += "This phase checks whether the sequence of tokens follows the grammar rules and builds a parse tree / AST for valid statements.\n\n"
        note_content += "Summary for this run:\n"
        note_content += f"- Input: {len(self.shared_tokens)} tokens from lexical analysis\n"
        note_content += f"- Output: AST with {len(asts)} statements\n"
        if not errors:
            note_content += "- Notes: Parsed successfully with 0 syntax errors"
            
        if not asts and not errors:
            errors.append("No supported arithmetic/assignment constructs found.")
            
        if errors:
            self.append_tab_text(self.txt_errors, "SYNTAX ERRORS:\n" + "\n".join(errors) + "\n")
            self.box_syntax.set_error("Syntax Error")
            self.box_syntax.note_data = note_content
            self.box_syntax.note_btn.config(state=tk.NORMAL)
            self.global_status.config(text="Compilation Failed at Syntax Analysis.", fg="#e74c3c")
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.notebook.select(self.tab_errors)
            return
            
        self.shared_asts = asts
        self.box_syntax.set_completed(note_content)
        self.box_semantic.set_active()
        self.animate_progress(self.box_semantic, "Checking meaning...", 0, self.step_semantic_done)
        
    def step_semantic_done(self):
        warnings, errors = self.engine.semantic_analysis(self.shared_asts)
        
        note_content = "SEMANTIC ANALYSIS\n" + "="*30 + "\n"
        note_content += "This phase checks for meaning-related issues such as using variables before assignment, type mismatches, and division by zero.\n\n"
        note_content += "Summary for this run:\n"
        note_content += f"- Input: AST with {len(self.shared_asts)} statements\n"
        note_content += f"- Output: Semantic validity checked\n"
        note_content += f"- Notes: Found {len(warnings)} warnings and {len(errors)} errors\n"
        
        if warnings:
            self.append_tab_text(self.txt_errors, "SEMANTIC WARNINGS:\n" + "\n".join(warnings) + "\n")
            
        if errors:
            self.append_tab_text(self.txt_errors, "SEMANTIC ERRORS:\n" + "\n".join(errors) + "\n")
            self.box_semantic.set_error("Semantic Error")
            self.box_semantic.note_data = note_content
            self.box_semantic.note_btn.config(state=tk.NORMAL)
            self.global_status.config(text="Compilation Failed at Semantic Analysis.", fg="#e74c3c")
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.notebook.select(self.tab_errors)
            return
            
        pass
            
        self.box_semantic.set_completed(note_content)
        self.notebook.select(self.tab_tac)
        self.box_intermed.set_active()
        self.animate_progress(self.box_intermed, "Generating TAC...", 0, self.step_intermed_done)
        
    def step_intermed_done(self):
        tac = self.engine.generate_tac(self.shared_asts)
        
        tac_display = "\n".join(tac)
        self.set_tab_text(self.txt_tac, tac_display)
        
        note_content = "INTERMEDIATE CODE GENERATION\n" + "="*30 + "\n"
        note_content += "This phase converts valid statements into three-address code (TAC), a low-level form that makes the order of operations explicit.\n\n"
        note_content += "Summary for this run:\n"
        note_content += f"- Input: AST representing the program logic\n"
        note_content += f"- Output: TAC with {len(tac)} instructions\n"
        temp_count = sum(1 for line in tac if 't' in line and '=' in line)
        note_content += f"- Notes: Generated {temp_count} temporary variables"
            
        self.shared_tac = tac
        self.box_intermed.set_completed(note_content)
        self.notebook.select(self.tab_opt)
        self.box_co.set_active()
        self.animate_progress(self.box_co, "Optimizing TAC...", 0, self.step_co_done)
        
    def step_co_done(self):
        opt_tac, folded_count, removed_count = self.engine.optimize_tac(self.shared_tac)
        
        opt_display = "--- Unoptimized TAC ---\n"
        opt_display += "\n".join(self.shared_tac) + "\n\n"
        opt_display += "--- Optimized TAC ---\n"
        opt_display += "\n".join(opt_tac)
        self.set_tab_text(self.txt_opt, opt_display)
            
        note_content = "CODE OPTIMIZATION\n" + "="*30 + "\n"
        note_content += "This phase improves the three-address code (TAC) by applying local optimizations such as constant folding, algebraic simplification (like removing +0 or *1), propagating copies, and eliminating dead temporaries, while keeping the code in TAC form.\n\n"
        note_content += "Summary for this run:\n"
        note_content += f"- Input: TAC with {len(self.shared_tac)} instructions.\n"
        note_content += f"- Output: TAC with {len(opt_tac)} instructions after optimizations.\n"
        note_content += f"- Notes: folded {folded_count} constant subexpressions, removed {removed_count} redundant temporaries."
        
        self.shared_opt_tac = opt_tac
        self.box_co.set_completed(note_content)
        self.notebook.select(self.tab_target)
        self.box_cg.set_active()
        self.animate_progress(self.box_cg, "Generating target code...", 0, self.step_cg_done)
        
    def step_cg_done(self):
        asm = self.engine.generate_assembly(self.shared_opt_tac)
        
        asm_display = "\n".join(asm)
        self.set_tab_text(self.txt_target, asm_display)
            
        note_content = "CODE GENERATION\n" + "="*30 + "\n"
        note_content += "This phase translates the optimized TAC into pseudo-assembly instructions for a simple target machine.\n\n"
        note_content += "Summary for this run:\n"
        note_content += f"- Input: Optimized TAC\n"
        note_content += f"- Output: Pseudo-assembly with {len(asm)} instructions\n"
        note_content += "- Notes: Translation complete for generic processor"
            
        self.box_cg.set_completed(note_content)
        self.global_status.config(text="All phases of compiler passed", fg="#27ae60")
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = CompilerApp(root)
    root.mainloop()
