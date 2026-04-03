import operator

class Frame:
    def __init__(self, return_addr):
        self.env = {}
        self.return_addr = return_addr

class VM:
    def __init__(self, instructions, functions):
        self.instructions = instructions
        self.functions = functions
        self.stack = []
        self.frames = [Frame(-1)] # Global frame
        self.pc = 0
        self.output = []

    def load_var(self, name):
        if name in self.frames[-1].env:
            return self.frames[-1].env[name]
        if name in self.frames[0].env:
            return self.frames[0].env[name]
        raise Exception(f"VM Error: Undefined variable {name}")

    def store_var(self, name, value):
        self.frames[-1].env[name] = value

    def run(self):
        while self.pc < len(self.instructions):
            inst = self.instructions[self.pc]
            op = inst.opcode
            args = inst.operands
            
            if op == 'HALT':
                break
                
            elif op == 'CONST':
                self.stack.append(args[0])
                
            elif op == 'LOAD':
                self.stack.append(self.load_var(args[0]))
                
            elif op == 'STORE':
                val = self.stack.pop()
                self.store_var(args[0], val)
                
            elif op == 'BUILD_ARRAY':
                count = args[0]
                arr = []
                for _ in range(count):
                    arr.insert(0, self.stack.pop())
                self.stack.append(arr)
                
            elif op == 'INDEX_LOAD':
                idx = self.stack.pop()
                arr = self.load_var(args[0])
                if idx < 0 or idx >= len(arr):
                     raise Exception(f"VM Error: Index {idx} out of bounds")
                self.stack.append(arr[idx])
                
            elif op == 'INDEX_STORE':
                idx = self.stack.pop()
                val = self.stack.pop()
                arr = self.load_var(args[0])
                if idx < 0 or idx >= len(arr):
                     raise Exception(f"VM Error: Index {idx} out of bounds")
                arr[idx] = val
                
            elif op in ('ADD', 'SUB', 'MUL', 'DIV', 'EQ', 'NEQ', 'LT', 'GT', 'LTE', 'GTE', 'AND', 'OR'):
                b = self.stack.pop()
                a = self.stack.pop()
                
                ops = {
                    'ADD': operator.add,
                    'SUB': operator.sub,
                    'MUL': operator.mul,
                    'DIV': operator.truediv,
                    'EQ': operator.eq,
                    'NEQ': operator.ne,
                    'LT': operator.lt,
                    'GT': operator.gt,
                    'LTE': operator.le,
                    'GTE': operator.ge,
                    'AND': lambda x, y: x and y,
                    'OR': lambda x, y: x or y
                }
                
                if op == 'ADD' and type(a) == str and type(b) == str:
                     self.stack.append(a + b)
                elif op == 'DIV' and type(a) == int and type(b) == int:
                    self.stack.append(a // b)
                else:
                    self.stack.append(ops[op](a, b))
                
            elif op == 'NEG':
                self.stack.append(-self.stack.pop())
            elif op == 'NOT':
                self.stack.append(not self.stack.pop())
            elif op == 'JMP':
                self.pc = args[0]
                continue
            elif op == 'JMP_IF_FALSE':
                val = self.stack.pop()
                if not val:
                    self.pc = args[0]
                    continue
            elif op == 'CALL':
                func_name = args[0]
                if func_name not in self.functions:
                    raise Exception(f"VM Error: function {func_name} not found")
                
                target_pc = self.functions[func_name]
                new_frame = Frame(self.pc + 1)
                self.frames.append(new_frame)
                
                self.pc = target_pc
                continue
            elif op == 'RETURN':
                ret_val = self.stack.pop()
                frame = self.frames.pop()
                if frame.return_addr == -1:
                    break
                self.pc = frame.return_addr
                self.stack.append(ret_val)
                continue
            elif op == 'PRINT':
                val = self.stack.pop()
                if isinstance(val, bool):
                     self.output.append("true" if val else "false")
                else:
                     self.output.append(str(val))
                
            self.pc += 1
            
        return self.output
