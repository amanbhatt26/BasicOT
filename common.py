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
            elif op.type == 'up':
                node = self.find_node(op.pos)
                node.children[op.pos[-1]].val = op.value

    def is_valid(self, op):
        node = self.find_node(op.pos)
        if node is None:
            return False
        
        if op.pos[-1] <0 :
            return False
        if op.type == 'ins':
            return True
        
        if op.type == 'del':
            if op.pos[-1] >= len(node.children):
                return False
        
        return True
    
    def find_node(self, pos):
        if len(pos) < 1:
            return None
        iter = self
        for i in range(len(pos)-1):
            if pos[i] >= len(iter.children):
                return None
            iter = iter.children[pos[i]]
        return iter
    
    def to_json(self):
        childrenjson = []
        for i in range(len(self.children)):
            childrenjson.append(self.children[i].to_json())
        
        return { self.val: childrenjson }
    
    def from_json(data):
        if data is None:
            return None
        if len(list(data.keys()))==0:
            return None
        
        key  = list(data.keys())[0]
        children = data[key]
        childtrees = []
        for child in children:
            childtrees.append(SharedTree.from_json(child))

        return SharedTree(key, childtrees)
    
class Op:
    def __init__(self, type, pos, tree = None, pr = 0, value = ''):
        self.pos = pos
        self.type = type
        self.tree = tree
        self.value = value
        self.pr = pr
    
    def __repr__(self):
        return f"Op(type={self.type!r}, pos={self.pos!r}, tree={self.tree!r}, pr={self.pr!r})"
    
    def to_json(self):
        tree_json = {}
        if self.tree is not None:
            tree_json = self.tree.to_json()
            
        return {'type':self.type, 'pos': self.pos, 'tree':tree_json, 'value':self.value, 'pr':self.pr}

    def from_json(data):
        return Op(data['type'], data['pos'], SharedTree.from_json(data['tree']), data['pr'], data['value'])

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
    elif a.type == 'ins' and b.type == 'up':
        return otiu(a,b)
    elif a.type == 'up' and b.type == 'ins':
        return otui(a,b)
    elif a.type == 'del' and b.type == 'up':
        return otdu(a,b)
    elif a.type == 'up' and b.type == 'del':
        return otud(a,b)
    
def transformation_point(a,b):
    la = a
    lb = b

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

def otiu(a,b):
    return a
def otui(a,b):
    return a
def otdu(a,b):
    return a
def otud(a,b):
    return a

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

def otid(a,b):
    tp = transformation_point(a.pos,b.pos)

    if effect_independent(a,b,tp):
        return a
    
    if a.pos[tp] > b.pos[tp]:
        a.pos[tp] -= 1
        return a
    
    if a.pos[tp] < b.pos[tp]:
        return a
    
    else:
        if len(a.pos) > len(b.pos):
            return Op('nop',[])
        else:
            return a
    # if a.pos <= b.pos:
    #     return a
    # else:
    #     return Op(a.type, a.pos-1, a.char,a.pr)

def otdi(a,b):
    tp = transformation_point(a.pos,b.pos)

    if effect_independent(a,b,tp):
        return a
    
    if a.pos[tp] > b.pos[tp]:
        a.pos[tp] += 1
        return a
    
    if a.pos < b.pos:
        return a
    
    else:
        if len(a.pos) < len(b.pos):
            return a
        else:
            a.pos[tp] += 1
            return a
    # if a.pos < b.pos:
    #     return a
    # else:
    #     return Op(a.type, a.pos+1, a.char, a.pr)

def otdd(a,b):

    tp = transformation_point(a.pos,b.pos)

    if effect_independent(a,b,tp):
        return a
    
    if a.pos[tp] > b.pos[tp]:
        a.pos[tp] -= 1
        return a
    
    if a.pos < b.pos:
        return a
    
    else:
        if len(a.pos) > len(b.pos):
            return Op('nop',[])
        
        elif len(a.pos) < len(b.pos):
            return a
        else:
            return Op('nop',[])
        

         
    # elif a.pos == b.pos:
    #     return Op('nop',0)
    # else:
    #     return Op(a.type, a.pos-1, a.char, a.pr)