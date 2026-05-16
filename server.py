# import socketio
# from common import Op, x_form_shift,SharedTree
# import copy
# import eventlet
# import eventlet.wsgi

# sio = socketio.Server(cors_allowed_origins='*')
# app = socketio.WSGIApp(sio)




# queue = asyncio.Queue()


# # TODO: Update Behaviour to work with SharedTree
# @sio.event
# async def connect(sid,environ):
#     print("connect ", sid)
#     sbuf[sid] = []
#     srec[sid] = 0
#     await sio.emit('init',{'tree':slist.to_json()},to=sid)

# @sio.event
# async def op(sid, data):
#     # await queue.put({'sid':sid, 'data':data})
#     x_op, x_ops = x_form_shift(Op.from_json(data['op']), sbuf[sid], data['ack'])
    
#     srec1 = copy.deepcopy(srec)
#     for key in sbuf.keys():
#         if key == sid:
#             sbuf[key] = x_ops
#             srec[key] += 1

#         else:
#             sbuf[key].append(x_op)
#             srec[key] = 0
   
#     # apply(slist, x_op)
#     slist.apply(x_op)
    

#     for key in sorted(list(sbuf.keys())):
#         if key != sid:
#             await sio.emit('sop', {'op':x_op.to_json(), 'ack': srec1[key]}, to=key)
#             # queue.put_nowait({'type': 'sop', 'op': {'op':x_op.to_json(), 'ack': srec1[key]}, 'to':key})
    
#     print(slist.to_json())

# async def do(sid, data):

#     x_op, x_ops = x_form_shift(Op.from_json(data['op']), sbuf[sid], data['ack'])
    
#     srec1 = copy.deepcopy(srec)
#     for key in sbuf.keys():
#         if key == sid:
#             sbuf[key] = x_ops
#             srec[key] += 1

#         else:
#             sbuf[key].append(x_op)
#             srec[key] = 0
   
#     # apply(slist, x_op)
#     slist.apply(x_op)
    

#     for key in sbuf.keys():
#         if key != sid:
#             await sio.emit('sop', {'op':x_op.to_json(), 'ack': srec1[key]}, to=key)
#     print(slist.to_json())
        

# @sio.event
# def disconnect(sid):
#     print('disconnect ', sid)

# async def dispatch_loop(app):
#     while True:
#         item = await queue.get()
#         await sio.emit(item['type'], item['op'], to=item['to'])
#         queue.task_done()

# async def start_background_tasks(app):
#     app['dispatch_task'] = asyncio.ensure_future(dispatch_loop(app))

# async def cleanup_background_tasks(app):
#     app['dispatch_task'].cancel()
#     await asyncio.gather(app['dispatch_task'], return_exceptions=True)


# @sio.event
# def connect(sid, environ):
#     print('connect',sid)
#     sio.emit('init', {'yo':'bro'})


# if __name__ == '__main__':
#     eventlet.wsgi.server(eventlet.listen(('',8080)), app)
    
    # app.on_startup.append(start_background_tasks)
    # app.on_cleanup.append(cleanup_background_tasks)
        
    # web.run_app(app)


from websockets.sync.server import serve
import threading
import json
from common import SharedTree, x_form_shift, Op
import copy

lock = threading.Lock()

sbuf = {}
slist = SharedTree('root',[])
srec = {}
clients = {}

def handler(ws):
    global sbuf
    global srec
    global clients
    global slist
    global lock
    # initialize the client on first connect
    ev = ws.recv()
    eo = json.loads(ev)
    with lock:
        client_id = eo['id']
        sbuf[client_id] = []
        srec[client_id] = 0
        clients[client_id] = ws
        ws.send(json.dumps(slist.to_json()))

    try:
    
        while True:
            ev = ws.recv()
            data = json.loads(ev)

            with lock:
                x_op, x_ops = x_form_shift(Op.from_json(data['op']), sbuf[data['c']], data['ack'])
                srec1 = copy.deepcopy(srec)
                for key in sbuf.keys():
                    if key == data['c']:
                        sbuf[key] = x_ops
                        srec[key] += 1

                    else:
                        sbuf[key].append(x_op)
                        srec[key] = 0
            
                
                slist.apply(x_op)
                for key in sbuf.keys():
                    if key != data['c']:
                        clients[key].send(json.dumps({'op':x_op.to_json(), 'ack': srec1[key]}))
            
                print(slist.to_json())
    
    except:
        print(client_id, ' disconnected')
        sbuf.pop(client_id,None)
        srec.pop(client_id,None)
        clients.pop(client_id,None)

    
    
if __name__ == '__main__':
    with serve(handler, "0.0.0.0", 8080) as server:
        server.serve_forever()
