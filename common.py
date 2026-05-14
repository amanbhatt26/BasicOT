def apply(list,op):
    if op.type == 'ins':
        list.insert(op.pos, op.char)
    elif op.type == 'del':
        list.pop(op.pos)

class SharedTree:
    def __init__(self, val, children):
        self.val = val
        self.children = children
    
    def apply(self, op):
        if self.is_valid(op):
            if op.type == 'ins':
                node = self.find_node(op.pos)
                node.children.insert(op.pos[-1], op.tree)
            elif op.type == 'del':
                node = self.find_node(op.pos)
                node.children.pop(op.pos[-1])
    
    def find_node(self, pos):
        if len(pos) < 1:
            return None
        iter = self
        for i in range(len(pos)-1):
            if pos[i] >= len(iter.children):
                return None
            iter = iter.children[pos[i]]
        return iter
    
class Op:
    def __init__(self, type, pos, tree = None, pr = 0):
        self.pos = pos
        self.type = type
        self.tree = tree
        self.pr = pr
    # TODO: Implement below functions
    # def __repr__(self):
    #     return f"Op(type={self.type!r}, pos={self.pos!r}, char={self.char!r}, pr={self.pr!r})"
    
    # def to_json(self):
    #     return {'type':self.type, 'pos': self.pos, 'char':self.char, 'pr':self.pr}

    # def from_json(data):
    #     return Op(data['type'], data['pos'], data['char'], data['pr'])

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
    
def transformation_point(a,b):
    la = a.pos
    lb = b.pos

    i = 0
    j = 0
    
    while i<len(la) and j < len(lb):
        if la[i] != lb[j]:
            return i
        i += 1
        j += 1
    
    if i==len(la):
        return i-1

    return j-1

def effect_independent(a,b, tp):
    posa = a.pos
    posb = b.pos

    if (len(posa) > (tp+1)) and (len(posb) > (tp+1)):
        return True
    
    if (posa[tp] > posb[tp]) and (len(posa) < len(posb)):
        return True
    
    if (posa[tp] < posb[tp]) and (len(posa) > len(posb)):
        return True
    
    return False

def otii(a,b):

    tp = transformation_point(a.pos,b.pos)

    if effect_independent(a,b,tp):
        return a
    
    if a.pos[tp] > b.pos[tp]:
        a.pos[tp] += 1
        return a
    
    elif a.pos[tp] < b.pos[tp]:
        return a
    
    else:
        if len(a.pos) > len(b.pos):
            a.pos[tp] += 1
            return a
        
        elif len(a.pos) < len(b.pos):
            return a
        else:
            if a.pr > b.pr:
                return a
            else:
                a.pos[tp] += 1
                return a
        

    # if a.pos < b.pos:
    #     return a
    # elif a.pos > b.pos:
    #     return Op(a.type, a.pos+1,a.char, a.pr)
    # elif a.char == b.char:
    #     return Op('nop',0)
    # elif a.pr > b.pr:
    #     return a
    # else:
    #     return Op(a.type, a.pos+1, a.char, a.pr)


# TODO: Implement Below Functions 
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