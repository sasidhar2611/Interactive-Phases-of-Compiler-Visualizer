import re

class CompilerEngine:
    def __init__(self):
        pass

    def detect_language(self, code):
        code_lower = code.lower()
        if 'public class' in code_lower or 'system.out.print' in code_lower:
            return "Java-like"
        elif '#include' in code_lower or 'std::' in code_lower or 'cout' in code_lower:
            return "C++-like"
        elif 'int main' in code_lower or 'printf' in code_lower:
            return "C-like"
        elif 'def ' in code_lower or 'print(' in code_lower:
            return "Python-like"
        return "Generic / Pseudocode"

    def lexical_analysis(self, code):
        token_specs = [
            ('STRING',   r'"(\\.|[^\\"])*"'),
            ('CHAR',     r"'(\\.|[^\\'])'"),
            ('NUMBER',   r'\d+'),
            ('KEYWORD',  r'\b(int|char|def|class|public|static|void|return|if|else|while|for|String|System|out|println|print)\b'),
            ('IDENT',    r'[A-Za-z_][A-Za-z0-9_]*'),
            ('INC_DEC',  r'\+\+|--'),
            ('LOGICAL',  r'&&|\|\|'),
            ('COMPARISON', r'==|!=|<=|>=|<|>'),
            ('ASSIGN',   r'='),
            ('PLUS',     r'\+'),
            ('MINUS',    r'-'),
            ('MUL',      r'\*'),
            ('DIV',      r'/'),
            ('MOD',      r'%'),
            ('LPAREN',   r'\('),
            ('RPAREN',   r'\)'),
            ('LBRACE',   r'\{'),
            ('RBRACE',   r'\}'),
            ('LBRACKET', r'\['),
            ('RBRACKET', r'\]'),
            ('COLON',    r':'),
            ('DOT',      r'\.'),
            ('COMMA',    r','),
            ('SEMI',     r';'),
            ('HASH',     r'#'),
            ('NEWLINE',  r'\n'),
            ('SKIP',     r'[ \t]+'),
            ('MISMATCH', r'.'),
        ]
        tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specs)
        tokens = []
        errors = []
        
        line_num = 1
        for match in re.finditer(tok_regex, code):
            kind = match.lastgroup
            value = match.group()
            
            if kind == 'NEWLINE':
                line_num += 1
                continue
            if kind == 'SKIP':
                # Handle multi-line skips if any (though regex only matches spaces/tabs)
                continue
            elif kind == 'MISMATCH':
                if value == '\n':
                    line_num += 1
                else:
                    errors.append(f"Line {line_num}: Unexpected character '{value}'.")
                continue
            tokens.append({'type': kind, 'value': value, 'line': line_num})
        
        return tokens, errors

    def syntax_analysis(self, tokens):
        pos = [0]
        errors = []
        asts = []
        
        def peek():
            if pos[0] < len(tokens): return tokens[pos[0]]
            return None
            
        def advance():
            if pos[0] < len(tokens): 
                t = tokens[pos[0]]
                pos[0] += 1
                return t
            return None
            
        def match(*types):
            t = peek()
            if t and t['type'] in types:
                return advance()
            return None
            
        def expect(*types, expected_msg=""):
            t = peek()
            if t and t['type'] in types:
                return advance()
            line = t['line'] if t else (tokens[-1]['line'] if tokens else 1)
            val = f"'{t['value']}'" if t else "EOF"
            errors.append(f"Syntax error on line {line}: Unexpected token {val}. {expected_msg}")
            return None
            
        def recover():
            # Skip until we find a synchronizing token like SEMI, RBRACE, or a NEWLINE-like boundary
            while peek() and peek()['type'] not in ('SEMI', 'RBRACE'):
                advance()
            match('SEMI', 'RBRACE')

        def parse_program():
            while peek():
                stmt = parse_stmt()
                if stmt:
                    asts.append(stmt)
                else:
                    if peek(): # If we failed to parse but haven't reached EOF
                        recover()
                    else:
                        break

        def parse_stmt():
            t = peek()
            if not t: return None
            
            # Handle Braced Blocks
            if t['type'] == 'LBRACE':
                advance()
                block_stmts = []
                while peek() and peek()['type'] != 'RBRACE':
                    s = parse_stmt()
                    if s: block_stmts.append(s)
                    else: recover()
                expect('RBRACE', expected_msg="Expected '}' to close block.")
                return {'type': 'BLOCK', 'statements': block_stmts, 'line': t['line']}

            # Handle Keywords
            if t['type'] == 'KEYWORD':
                if t['value'] == 'if':
                    advance()
                    expect('LPAREN')
                    cond = parse_expr()
                    expect('RPAREN')
                    then_stmt = parse_stmt()
                    else_stmt = None
                    if peek() and peek()['type'] == 'KEYWORD' and peek()['value'] == 'else':
                        advance()
                        else_stmt = parse_stmt()
                    return {'type': 'IF', 'condition': cond, 'then': then_stmt, 'else': else_stmt, 'line': t['line']}

                elif t['value'] == 'while':
                    advance()
                    expect('LPAREN')
                    cond = parse_expr()
                    expect('RPAREN')
                    body = parse_stmt()
                    return {'type': 'WHILE', 'condition': cond, 'body': body, 'line': t['line']}

                elif t['value'] == 'for':
                    advance()
                    expect('LPAREN')
                    init = parse_stmt() # This might be an assignment or declaration
                    cond = parse_expr()
                    match('SEMI')
                    step = parse_expr()
                    expect('RPAREN')
                    body = parse_stmt()
                    return {'type': 'FOR', 'init': init, 'condition': cond, 'step': step, 'body': body, 'line': t['line']}

                elif t['value'] in ('int', 'char'):
                    dtype = advance()['value']
                    ident = match('IDENT')
                    if ident and peek() and peek()['type'] == 'LPAREN':
                        # It's a function definition: int main() ...
                        name = ident['value']
                        advance() # skip '('
                        while peek() and peek()['type'] != 'RPAREN':
                            advance()
                        expect('RPAREN')
                        
                        if peek() and peek()['type'] == 'LBRACE':
                            body = parse_stmt() # parse the BLOCK
                            return {'type': 'FUNC_DEF', 'name': name, 'body': body, 'line': t['line']}
                        return {'type': 'FUNC_DEF', 'name': name, 'line': t['line']}
                    
                    # Handle multiple declarations: int i, j, n = 5;
                    decls = []
                    curr_ident = ident
                    while curr_ident:
                        if match('ASSIGN'):
                            expr = parse_expr()
                            decls.append({'type': 'DECL_ASSIGN', 'datatype': dtype, 'left': {'type': 'ID', 'value': curr_ident['value'], 'line': curr_ident['line']}, 'right': expr, 'line': t['line']})
                        else:
                            decls.append({'type': 'DECL', 'datatype': dtype, 'left': {'type': 'ID', 'value': curr_ident['value'], 'line': curr_ident['line']}, 'line': t['line']})
                        
                        if match('COMMA'):
                            curr_ident = expect('IDENT')
                        else:
                            curr_ident = None
                    
                    match('SEMI')
                    if len(decls) == 1: return decls[0]
                    return {'type': 'MULTI_DECL', 'declarations': decls, 'line': t['line']}
                
                elif t['value'] in ('def', 'public', 'static', 'void', 'class'):
                    start_line = t['line']
                    name = ""
                    while peek() and peek()['type'] not in ('LPAREN', 'LBRACE', 'COLON'):
                        token = advance()
                        if token['type'] == 'IDENT': name = token['value']
                    if match('LPAREN'):
                        while peek() and peek()['type'] != 'RPAREN':
                            advance()
                        expect('RPAREN')
                    if match('COLON'):
                        return {'type': 'FUNC_DEF', 'name': name, 'line': start_line}
                    elif peek() and peek()['type'] == 'LBRACE':
                        body = parse_stmt()
                        return {'type': 'FUNC_DEF', 'name': name, 'body': body, 'line': start_line}
                    return {'type': 'HEADER', 'name': name, 'line': start_line}

                elif t['value'] == 'return':
                    advance()
                    expr = parse_expr()
                    match('SEMI')
                    return {'type': 'RETURN', 'value': expr, 'line': t['line']}
                
                elif t['value'] in ('System', 'print', 'println'):
                    start_line = t['line']
                    full_name = advance()['value']
                    while match('DOT'):
                        ident = expect('IDENT', 'KEYWORD')
                        if ident: full_name += "." + ident['value']
                    if match('LPAREN'):
                        args = []
                        if peek() and peek()['type'] != 'RPAREN':
                            arg = parse_expr()
                            if arg: args.append(arg)
                            while match('COMMA'):
                                arg = parse_expr()
                                if arg: args.append(arg)
                        expect('RPAREN')
                        match('SEMI')
                        return {'type': 'CALL', 'name': full_name, 'args': args, 'line': start_line}

            elif t['type'] == 'HASH':
                advance()
                ident = match('IDENT')
                while peek() and peek()['type'] not in ('NEWLINE', 'LBRACE', 'SEMI'):
                    advance()
                return {'type': 'PREPROC', 'value': ident['value'] if ident else "unknown", 'line': t['line']}
            
            elif t['type'] in ('IDENT', 'NUMBER', 'STRING', 'CHAR', 'LPAREN'):
                # Try to parse as an expression statement
                # To handle assignments, we still need to check for it since parse_expr doesn't handle '='
                # But wait, we can just check if the next token is ASSIGN after an IDENT
                if t['type'] == 'IDENT' and pos[0] + 1 < len(tokens) and tokens[pos[0]+1]['type'] == 'ASSIGN':
                    ident = advance()
                    advance() # skip '='
                    expr = parse_expr()
                    match('SEMI')
                    return {'type': 'ASSIGN', 'left': {'type': 'ID', 'value': ident['value'], 'line': ident['line']}, 'right': expr, 'line': ident['line']}
                
                expr = parse_expr()
                match('SEMI')
                return expr
                
            # Handle random tokens (like closing braces that might have been missed)
            else:
                line = t['line']
                # If it's a RPAREN or RBRACE we weren't expecting, just skip it to avoid getting stuck
                if t['type'] in ('RPAREN', 'RBRACE', 'SEMI'):
                    advance()
                    return None
                errors.append(f"Syntax error on line {line}: Unexpected token '{t['value']}'.")
                advance() # Progress to avoid infinite loop
                return None


        def parse_expr():
            return parse_logical()

        def parse_logical():
            left = parse_comparison()
            if not left: return None
            while True:
                op = match('LOGICAL')
                if not op: break
                right = parse_comparison()
                left = {'type': 'BINOP', 'value': op['value'], 'left': left, 'right': right, 'line': op['line']}
            return left

        def parse_comparison():
            left = parse_additive()
            if not left: return None
            while True:
                op = match('COMPARISON')
                if not op: break
                right = parse_additive()
                left = {'type': 'BINOP', 'value': op['value'], 'left': left, 'right': right, 'line': op['line']}
            return left

        def parse_additive():
            left = parse_term()
            if not left: return None
            
            while True:
                op = match('PLUS', 'MINUS')
                if not op: break
                right = parse_term()
                if not right:
                    line = op['line']
                    nxt = peek()
                    val = f"'{nxt['value']}'" if nxt else "EOF"
                    errors.append(f"Syntax error on line {line}: Unexpected token {val} where expression was expected after '{op['value']}'.")
                    return None
                left = {'type': 'BINOP', 'value': op['value'], 'left': left, 'right': right, 'line': op['line']}
            return left

        def parse_term():
            left = parse_factor()
            if not left: return None
            
            while True:
                op = match('MUL', 'DIV', 'MOD')
                if not op: break
                right = parse_factor()
                if not right:
                    line = op['line']
                    nxt = peek()
                    val = f"'{nxt['value']}'" if nxt else "EOF"
                    errors.append(f"Syntax error on line {line}: Unexpected token {val} where expression was expected after '{op['value']}'.")
                    return None
                left = {'type': 'BINOP', 'value': op['value'], 'left': left, 'right': right, 'line': op['line']}
            return left

        def parse_factor():
            t = match('NUMBER', 'IDENT', 'STRING', 'CHAR')
            if t:
                node_type = 'NUMBER' if t['type'] == 'NUMBER' else ('STRING' if t['type'] == 'STRING' else ('CHAR' if t['type'] == 'CHAR' else 'ID'))
                node = {'type': node_type, 'value': t['value'], 'line': t['line']}
                
                # Check for Function Call: func(args)
                if t['type'] == 'IDENT' and peek() and peek()['type'] == 'LPAREN':
                    advance() # skip '('
                    args = []
                    if peek() and peek()['type'] != 'RPAREN':
                        arg = parse_expr()
                        if arg: args.append(arg)
                        while match('COMMA'):
                            arg = parse_expr()
                            if arg: args.append(arg)
                    expect('RPAREN')
                    return {'type': 'CALL', 'name': t['value'], 'args': args, 'line': t['line']}

                # Check for Postfix: i++
                if t['type'] == 'IDENT' and peek() and peek()['type'] == 'INC_DEC':
                    op = advance()
                    return {'type': 'POSTFIX', 'operator': op['value'], 'operand': node, 'line': t['line']}
                return node
                
            t = match('LPAREN')
            if t:
                expr = parse_expr()
                if not expr: return None
                if not expect('RPAREN', expected_msg="Expected closing ')' after expression."): return None
                return expr
                
            t = peek()
            if t:
                line = t['line']
                errors.append(f"Syntax error on line {line}: Unexpected token '{t['value']}' where expression/factor was expected.")
            return None

        if tokens:
            parse_program()
            
        return asts, errors

    def semantic_analysis(self, asts):
        declared = set()
        assigned = set()
        errors = []
        warnings = []
        
        def check_node(node):
            if not node: return
            if node['type'] == 'BLOCK':
                for stmt in node['statements']:
                    check_node(stmt)
            elif node['type'] == 'FUNC_DEF':
                if 'body' in node:
                    check_node(node['body'])
            elif node['type'] == 'DECL':
                var_name = node['left']['value']
                declared.add(var_name)
            elif node['type'] == 'DECL_ASSIGN':
                var_name = node['left']['value']
                check_node(node['right'])
                assigned.add(var_name)
                declared.add(var_name)
            elif node['type'] == 'ASSIGN':
                var_name = node['left']['value']
                check_node(node['right'])
                assigned.add(var_name)
            elif node['type'] == 'BINOP':
                if node['value'] == '/' and node['right']['type'] == 'NUMBER':
                    try:
                        if float(node['right']['value']) == 0:
                            errors.append(f"Line {node.get('line', '?')}: Division by zero using a literal.")
                    except: pass
                check_node(node['left'])
                check_node(node['right'])
            elif node['type'] == 'IF':
                check_node(node['condition'])
                check_node(node['then'])
                check_node(node['else'])
            elif node['type'] == 'WHILE':
                check_node(node['condition'])
                check_node(node['body'])
            elif node['type'] == 'FOR':
                check_node(node['init'])
                check_node(node['condition'])
                check_node(node['step'])
                check_node(node['body'])
            elif node['type'] == 'MULTI_DECL':
                for decl in node['declarations']:
                    check_node(decl)
            elif node['type'] == 'POSTFIX':
                check_node(node['operand'])
            elif node['type'] == 'RETURN':
                check_node(node['value'])
            elif node['type'] == 'CALL':
                for arg in node['args']:
                    check_node(arg)
            elif node['type'] in ('ID', 'NUMBER', 'STRING', 'CHAR', 'PREPROC'):
                pass
        
        for ast in asts:
            check_node(ast)
            
        return warnings, errors
        
    def generate_tac(self, asts):
        tac = []
        temp_count = [0]
        label_count = [0]
        
        def new_temp():
            temp_count[0] += 1
            return f"t{temp_count[0]}"
            
        def new_label():
            label_count[0] += 1
            return f"L{label_count[0]}"
            
        def gen(node):
            if not node: return ""
            if node['type'] in ('NUMBER', 'ID', 'STRING', 'CHAR'):
                return node['value']
            elif node['type'] == 'BLOCK':
                for stmt in node['statements']:
                    gen(stmt)
                return ""
            elif node['type'] == 'FUNC_DEF':
                tac.append(f"BEGIN FUNC {node['name']}")
                if 'body' in node:
                    gen(node['body'])
                tac.append(f"END FUNC")
                return ""
            elif node['type'] == 'DECL':
                return ""
            elif node['type'] in ('ASSIGN', 'DECL_ASSIGN'):
                target = node['left']['value']
                expr_res = gen(node['right'])
                tac.append(f"{target} = {expr_res}")
                return target
            elif node['type'] == 'MULTI_DECL':
                for decl in node['declarations']:
                    gen(decl)
                return ""
            elif node['type'] == 'BINOP':
                left = gen(node['left'])
                right = gen(node['right'])
                temp = new_temp()
                tac.append(f"{temp} = {left} {node['value']} {right}")
                return temp
            elif node['type'] == 'POSTFIX':
                target = node['operand']['value']
                op = '+' if '++' in node['operator'] else '-'
                temp = new_temp()
                tac.append(f"{temp} = {target} {op} 1")
                tac.append(f"{target} = {temp}")
                return target
            elif node['type'] == 'IF':
                cond = gen(node['condition'])
                l_else = new_label()
                l_end = new_label()
                tac.append(f"IF NOT {cond} GOTO {l_else}")
                gen(node['then'])
                tac.append(f"GOTO {l_end}")
                tac.append(f"LABEL {l_else}")
                if node['else']:
                    gen(node['else'])
                tac.append(f"LABEL {l_end}")
                return ""
            elif node['type'] == 'WHILE':
                l_start = new_label()
                l_end = new_label()
                tac.append(f"LABEL {l_start}")
                cond = gen(node['condition'])
                tac.append(f"IF NOT {cond} GOTO {l_end}")
                gen(node['body'])
                tac.append(f"GOTO {l_start}")
                tac.append(f"LABEL {l_end}")
                return ""
            elif node['type'] == 'FOR':
                gen(node['init'])
                l_start = new_label()
                l_end = new_label()
                tac.append(f"LABEL {l_start}")
                cond = gen(node['condition'])
                tac.append(f"IF NOT {cond} GOTO {l_end}")
                gen(node['body'])
                gen(node['step'])
                tac.append(f"GOTO {l_start}")
                tac.append(f"LABEL {l_end}")
                return ""
            elif node['type'] == 'RETURN':
                res = gen(node['value'])
                tac.append(f"RETURN {res}")
                return ""
            elif node['type'] == 'CALL':
                arg_results = [gen(arg) for arg in node['args']]
                for arg_res in arg_results:
                    tac.append(f"PARAM {arg_res}")
                temp = new_temp()
                tac.append(f"{temp} = CALL {node['name']}")
                return temp
            return ""

        for ast in asts:
            gen(ast)
            
        return tac

    def optimize_tac(self, tac_list):
        optimized = []
        constants = {} 
        aliases = {}   
        
        folded_count = 0
        removed_count = 0
        
        def is_int(s):
            try:
                int(s)
                return True
            except:
                return False
                
        for line in tac_list:
            if not line.strip() or '=' not in line:
                optimized.append(line)
                continue
                
            left, right = [x.strip() for x in line.split('=', 1)]
            
            # Avoid optimizing calls or complex instructions for now
            if 'CALL' in right or 'PARAM' in left or 'BEGIN' in left or 'END' in left:
                optimized.append(line)
                continue

            tokens = right.split()
            
            if len(tokens) == 3:
                op1, op, op2 = tokens
                
                val1 = constants.get(op1, aliases.get(op1, op1))
                val2 = constants.get(op2, aliases.get(op2, op2))
                
                if is_int(val1) and is_int(val2):
                    v1, v2 = int(val1), int(val2)
                    res = None
                    if op == '+': res = v1 + v2
                    elif op == '-': res = v1 - v2
                    elif op == '*': res = v1 * v2
                    elif op == '/': 
                        res = v1 // v2 if v2 != 0 else v1 
                    elif op == '%':
                        res = v1 % v2 if v2 != 0 else v1
                    
                    if res is not None:
                        if left.startswith('t'):
                            constants[left] = str(res)
                        optimized.append(f"{left} = {res}  // Folded {val1} {op} {val2}")
                        folded_count += 1
                        continue
                
                new_right = None
                if op == '+':
                    if val1 == '0': new_right = val2
                    elif val2 == '0': new_right = val1
                elif op == '-':
                    if val2 == '0': new_right = val1
                elif op == '*':
                    if val1 == '1': new_right = val2
                    elif val2 == '1': new_right = val1
                    elif val1 == '0' or val2 == '0': new_right = '0'
                elif op == '/':
                    if val2 == '1': new_right = val1
                    
                if new_right is not None:
                    if left.startswith('t'):
                        if is_int(new_right):
                            constants[left] = new_right
                        else:
                            aliases[left] = new_right
                    optimized.append(f"{left} = {new_right}  // Simplified {val1} {op} {val2}")
                    folded_count += 1
                    continue
                    
                optimized.append(f"{left} = {val1} {op} {val2}")
                
            elif len(tokens) == 1:
                val = constants.get(tokens[0], aliases.get(tokens[0], tokens[0]))
                if left.startswith('t'):
                    if is_int(val):
                        constants[left] = val
                    else:
                        aliases[left] = val
                    
                if val != tokens[0]:
                    optimized.append(f"{left} = {val}  // Propagated from {tokens[0]}")
                    folded_count += 1
                else:
                    optimized.append(f"{left} = {val}")
            else:
                optimized.append(line)
        
        final_opt = []
        usage_counts = {}
        
        for line in optimized:
            if '=' in line:
                right = line.split('=', 1)[1]
                right = right.split('//')[0]
                for token in right.split():
                    usage_counts[token] = usage_counts.get(token, 0) + 1
                    
        for line in optimized:
            if '=' in line:
                left = line.split('=', 1)[0].strip()
                if left.startswith('t') and usage_counts.get(left, 0) == 0:
                    removed_count += 1
                    continue 
            final_opt.append(line)
            
        return final_opt, folded_count, removed_count

    def generate_assembly(self, tac_list):
        asm = []
        for line in tac_list:
            if '//' in line:
                line = line.split('//')[0].strip()
            if not line: continue
            
            if '=' in line:
                left, right = [x.strip() for x in line.split('=', 1)]
                
                if 'CALL' in right:
                    asm.append(f"CALL {right.split()[-1]}")
                    asm.append(f"STORE {left}, R0") # Assume result in R0
                    continue

                tokens = right.split()
                if len(tokens) == 3:
                    op1, op, op2 = tokens
                    asm.append(f"LOAD R1, {op1}")
                    if op == '+': asm.append(f"ADD R1, {op2}")
                    elif op == '-': asm.append(f"SUB R1, {op2}")
                    elif op == '*': asm.append(f"MUL R1, {op2}")
                    elif op == '/': asm.append(f"DIV R1, {op2}")
                    elif op == '%': asm.append(f"MOD R1, {op2}")
                    asm.append(f"STORE {left}, R1")
                elif len(tokens) == 1:
                    asm.append(f"LOAD R1, {tokens[0]}")
                    asm.append(f"STORE {left}, R1")
            elif line.startswith('GOTO'):
                asm.append(f"JMP {line.split()[-1]}")
            elif line.startswith('LABEL'):
                asm.append(f"LABEL {line.split()[-1]}")
            elif line.startswith('IF NOT'):
                # Format: IF NOT cond GOTO label
                parts = line.split()
                if len(parts) >= 5:
                    cond = parts[2]
                    label = parts[4]
                    asm.append(f"LOAD R1, {cond}")
                    asm.append(f"CMP R1, 0")
                    asm.append(f"JE {label}")
            elif line.startswith('PARAM'):
                asm.append(f"PUSH {line.split()[-1]}")
            elif line.startswith('RETURN'):
                asm.append(f"LOAD R0, {line.split()[-1]}")
                asm.append("RET")
            elif line.startswith('BEGIN FUNC'):
                asm.append(f"LABEL {line.split()[-1]}")
            elif line.startswith('END FUNC'):
                asm.append("RET")
        return asm
