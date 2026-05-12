def apply(list,op):
    if op.type == 'ins':
        list.insert(op.pos, op.char)
    elif op.type == 'del':
        list.pop(op.pos)

class Op:
    def __init__(self, type, pos, char = '', pr = 0):
        self.pos = pos
        self.type = type
        self.char = char
        self.pr = pr
    def __repr__(self):
        return f"Op(type={self.type!r}, pos={self.pos!r}, char={self.char!r}, pr={self.pr!r})"
    
    def to_json(self):
        return {'type':self.type, 'pos': self.pos, 'char':self.char, 'pr':self.pr}

    def from_json(data):
        return Op(data['type'], data['pos'], data['char'], data['pr'])

def x_form_shift(op, buf, shift):
    return x_form(op, buf[shift:])

def x_form(op, ops):
    x_op = x_form_op_ops(op, ops)[-1]
    x_ops = x_form_ops_op(ops,op)
    return x_op, x_ops

def x_form_op_ops(op, ops):
    if len(ops)==0:
        return [op]
    else:
        x_ops = [op] + ops

        for i in range(1,len(x_ops)):
            x_ops[i] = operation_transform(x_ops[i-1], x_ops[i])
        return x_ops
        # return [op] + x_form_op_ops(operation_transform(op, ops[0]), op[1:])

def x_form_ops_op(ops, op):
    op_x = x_form_op_ops(op, ops)
    return [operation_transform(ops[i], op_x[i]) for i in range(len(ops))]

def operation_transform(a, b):
    if a.type == 'nop' or b.type == 'nop':
        return a
    elif a.type == 'ins' and b.type == 'ins':
        return otii(a,b)
    
    elif a.type == 'ins' and b.type == 'del':
        return otid(a,b)
    elif a.type == 'del' and b.type == 'ins':
        return otdi(a,b)
    elif a.type == 'del' and b.type == 'del':
        return otdd(a,b)
    

def otii(a,b):
    if a.pos < b.pos:
        return a
    elif a.pos > b.pos:
        return Op(a.type, a.pos+1,a.char, a.pr)
    elif a.char == b.char:
        return Op('nop',0)
    elif a.pr > b.pr:
        return a
    else:
        return Op(a.type, a.pos+1, a.char, a.pr)
    
def otid(a,b):
    if a.pos <= b.pos:
        return a
    else:
        return Op(a.type, a.pos-1, a.char,a.pr)

def otdi(a,b):
    if a.pos < b.pos:
        return a
    else:
        return Op(a.type, a.pos+1, a.char, a.pr)

def otdd(a,b):
    if a.pos < b.pos:
        return a
    elif a.pos == b.pos:
        return Op('nop',0)
    else:
        return Op(a.type, a.pos-1, a.char, a.pr)