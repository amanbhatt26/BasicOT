class Insert:
    def __init__(self, pos, char) :
        self.pos = pos
        self.index = 1
        self.char = char
    
    def do(self, state):
        return state[:self.pos-1] + self.char + state[self.pos-1:]

class Delete:
    def __init__(self, pos):
        self.index = 2
        self.pos = pos
    
    def do(self,state):
        return state[:self.pos-1] + state[self.pos:]

class NullOp:
    def do(self,state):
        return state    

class Request:
    def __init__(self, id, op, vector, p):
        self.id = id
        self.op = op
        self.vector = vector
        self.p = p
    
    def do(self, state):
        if self.op is None:
            return state
        return self.op.do(state)


class Site:
    def __init__(self, id:int, state:str):
        self.id = id
        self.state = state
        self.queue = []
        self.log = []
        self.vector = [0,0]
    
    def apply(self,request:Request):
        self.state = request.do(self.state)
        self.log.append(request)
        self.vector[self.id-1] += 1
    
    def request(self, request:Request):
        self.queue.append(request)
    
    def processQueue(self):
        if len(self.queue)==0:
            return
        
        while len(self.queue) > 0:
            request = None
            for i in range(len(self.queue)):
                if vectorComp(self.queue[i].vector, self.vector) <= 0:
                    request = self.queue[i]
                    del self.queue[i]
                    break
            
            if request is None:
                return
            
            k_index = -1
            for i in range(len(self.log)-1, -1, -1):
                if vectorComp(self.log[i].vector, request.vector) <= 0:
                    k_index = i
                    break
            
            while k_index >=0 and k_index < len(self.log) and request.op != None:
                log_entry =  self.log[k_index]
                if request.vector[log_entry.id-1] <= log_entry.vector[log_entry.id-1]:
                    u = request.op.index
                    v = log_entry.op.index

                    request.op = transformOp(request.op, log_entry.op, request.p, log_entry.p, u, v)
                
                k_index += 1

            self.state = request.do(self.state)
            self.log.append(request)
            self.vector[request.id-1] += 1


def transformOp(oi,oj,pi,pj,u,v):
    if u==1 and v==1:
        if oi.pos < oj.pos:
            return Insert(oi.pos, oi.char)
        elif oi.pos > oj.pos:
            return Insert(oi.pos+1, oi.char)
        else:
            if oi.char == oj.char:
                return None
            else:
                if pi > pj:
                    return Insert(oi.pos+1, oi.char)
                else:
                    return Insert(oi.pos, oi.char)
    elif u==2 and v==2:
        if oi.pos < oj.pos:
            return Delete(oi.pos)
        elif oi.pos > oj.pos:
            return Delete(oi.pos-1)
        else:
            return None
    
    elif u==1 and v==2:
        if oi.pos  < oj.pos:
            return Insert(oi.pos, oi.char)
        else:
            return Insert(oi.pos-1, oi.char)
    
    elif u==2 and v==1:
        if oi.pos < oj.pos:
            return Delete(oi.pos)
        else:
            return Delete(oi.pos+1)
    
    return None



def vectorComp(v1,v2):
    if v1[0] == v2[0] and v1[1] == v2[1]:
        return 0
    elif(v1[0] <= v2[0] and v1[1] <= v2[1]):
        return -1
    return 1

if __name__ == "__main__":
    site = Site(1, "")
    site.request(Request(1, Insert(1,'c'), [0,0], 1))
    
    

    site2 = Site(2, "")
    site2.request(Request(2, Insert(1,'x'), [0,0], 2))



    site.request(Request(2, Insert(1,'x'), [0,0], 2))
    site2.request(Request(1, Insert(1,'c'), [0,0], 1))

    site.processQueue()
    site2.processQueue()


    site.request(Request(1, Insert(2,'a'), site.vector.copy(), 1))
    site.request(Request(1, Insert(3,'b'), site.vector.copy(), 1))
    site.request(Request(1, Insert(4,'c'), site.vector.copy(), 1))
    site.request(Request(1, Insert(5,'c'), site.vector.copy(), 1))

    site.request(Request(1, Delete(2), site.vector.copy(), 1))
    site.request(Request(2, Delete(2), site2.vector.copy(), 2))

    site2.request(Request(1, Insert(2,'a'), site.vector.copy(), 1))
    site2.request(Request(1, Insert(3,'b'), site.vector.copy(), 1))
    site2.request(Request(1, Insert(4,'c'), site.vector.copy(), 1))
    site2.request(Request(1, Insert(5,'c'), site.vector.copy(), 1))

    site2.request(Request(2, Delete(2), site2.vector.copy(), 2))
    site2.request(Request(1, Delete(2), site.vector.copy(), 1))

    site.processQueue()
    site2.processQueue()


    print(site.state, end="\n")
    print(site2.state, end="\n")

