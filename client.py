# import socketio
# import sys
# import json
# from common import Op, x_form_shift, SharedTree
# import threading

# sio = socketio.SimpleClient()




# # TODO: Update behaviour to work with SharedTree Objects 

# def do(op):
#     sio.emit('op', op)
    
# def read_user_input():
#     # TODO: wait for init here 
#     lock.acquire()
#     global crec
#     # loop = asyncio.get_event_loop()
#     while True:
#         try:
#             text = input()
#         except:
#             break
#         if text:
#             op = text.split('|')
#             if op[0]=='ins':
#                 pos = list(map(lambda  x: int(x), op[1].split(',')))
#                 tree = SharedTree.from_json(json.loads(op[2]))
#                 operation = Op('ins', pos , tree, id)
#                 cbuf.append(operation)
#                 crec1 = crec
#                 crec = 0
#                 # apply(clist, operation)
#                 if not clist.is_valid(operation):
#                     continue
#                 clist.apply(operation)
#                 queue.put_nowait({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})
#             elif op[0] == 'del':
#                 pos = list(map(lambda  x: int(x), op[1].split(',')))
#                 operation = Op(op[0], pos)
#                 cbuf.append(operation)
#                 crec1 = crec
#                 crec = 0
#                 # apply(clist, operation)
#                 if not clist.is_valid(operation):
#                     continue
#                 clist.apply(operation)
#                 queue.put_nowait({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})
#             elif op[0] == 'up':
#                 pos = list(map(lambda  x: int(x), op[1].split(',')))
#                 operation = Op(op[0], pos, None, id, op[2])
#                 cbuf.append(operation)
#                 crec1 = crec
#                 crec = 0
#                 # apply(clist, operation)
#                 if not clist.is_valid(operation):
#                     continue
#                 clist.apply(operation)
#                 queue.put_nowait({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})

# async def event_loop():
#     while True:
#         event = await queue.get()
#         if event['type'] == 'op':
#             await do(event['op'])
#         elif event['type'] == 'sop':
#             await recv(event['data'])
#         # print(clist.to_json())

# async def recv(data):
#     global cbuf
#     global crec
#     x_op, x_ops = x_form_shift(Op.from_json(data['op']), cbuf, data['ack'])
#     cbuf = x_ops
#     crec += 1
#     # apply(clist, x_op)
#     clist.apply(x_op)

# @sio.event
# async def connect():
#     print(f'client {id} connected to server')

# @sio.event
# def init(data):
#     global clist
#     clist = SharedTree.from_json(data['tree'])
    
# @sio.event
# async def sop(data):
#     await queue.put({'type':"sop", 'data':data})

# @sio.event
# async def disconnect():
#     print(f'client {id} disconnected from server')

# async def main():
#     try:
#         await sio.connect('http://localhost:8080')
#         async with asyncio.TaskGroup() as tg:
#             tg.create_task(read_user_input())
#             tg.create_task(event_loop())
#     except asyncio.CancelledError:
#         pass
#     finally:
#         await cleanup()


# async def cleanup():
#     with open(f'client{id}.test.state','w') as f:
#         f.write(str(clist.to_json()))
#         f.flush()


from websockets.sync.client import connect
import json
import threading
from common import SharedTree, x_form_shift, Op
import sys

id = sys.argv[1]
cbuf = []
clist = SharedTree('root',[])
crec = 0

lock = threading.Lock()


def receive_loop(ws):
    global cbuf
    global crec
    global clist
    global lock
    while True:
        try:
            ev = ws.recv()
            data = json.loads(ev)
            operation = Op.from_json(data['op'])
            with lock:   
                x_op, x_ops = x_form_shift(operation, cbuf, data['ack'])
                cbuf = x_ops
                crec += 1
                clist.apply(x_op)
                print(clist.to_json())
        except:
            with open(f"client{id}.test.state",'w') as f:
                f.write(json.dumps(clist.to_json()))
                f.flush()
                return
if __name__ == '__main__':
    with connect("ws://localhost:8080") as ws:
        ws.send(json.dumps({'id':id}))
        ev = ws.recv()
        eo = json.loads(ev)
        clist = SharedTree.from_json(eo)
        
       


        while True:
            with lock:
                try:
                    text = input()
                except:
                    break
                if text:
                    op = text.split('|')
                    if op[0]=='ins':
                        pos = list(map(lambda  x: int(x), op[1].split(',')))
                        tree = SharedTree.from_json(json.loads(op[2]))
                        operation = Op('ins', pos , tree, id)
                        
                        
                        cbuf.append(operation)
                        crec1 = crec
                        crec = 0
                        if not clist.is_valid(operation):
                            continue
                        clist.apply(operation)
                        ws.send(json.dumps({'c':id, 'ack':crec1, 'op':operation.to_json()}))
                        print(clist.to_json())
                        # queue.put_nowait({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})
                    elif op[0] == 'del':
                        pos = list(map(lambda  x: int(x), op[1].split(',')))
                        operation = Op(op[0], pos)
                        
                        cbuf.append(operation)
                        crec1 = crec
                        crec = 0
                        if not clist.is_valid(operation):
                            continue
                        clist.apply(operation)
                        ws.send(json.dumps({'c':id, 'ack':crec1, 'op':operation.to_json()}))
                        print(clist.to_json())
                    # queue.put_nowait({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})
                
        receiver = threading.Thread(target=receive_loop, args=(ws,))
        receiver.start()
        receiver.join()

        
