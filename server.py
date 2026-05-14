from aiohttp import web
import asyncio
import socketio
from common import apply, Op, x_form_shift
import copy

sio = socketio.AsyncServer(cors_allowed_origins='*')
app = web.Application()
sio.attach(app)

sbuf = {}
slist = []
srec = {}

queue = asyncio.Queue()


# TODO: Update Behaviour to work with SharedTree
@sio.event
async def connect(sid, environ):
    print("connect ", sid)
    sbuf[sid] = []
    srec[sid] = 0
    await sio.emit('init',{'list':slist})

@sio.event
async def op(sid, data):
    x_op, x_ops = x_form_shift(Op.from_json(data['op']), sbuf[sid], data['ack'])
    
    srec1 = copy.deepcopy(srec)
    for key in sbuf.keys():
        if key == sid:
            sbuf[key] = x_ops
            srec[key] += 1

        else:
            sbuf[key].append(x_op)
            srec[key] = 0
   
    apply(slist, x_op)
    

    for key in sbuf.keys():
        if key != sid:
            await sio.emit('sop', {'op':x_op.to_json(), 'ack': srec1[key]}, to=key)
    
    print(slist)
    
        

@sio.event
def disconnect(sid):
    print('disconnect ', sid)

if __name__ == '__main__':
    web.run_app(app)
