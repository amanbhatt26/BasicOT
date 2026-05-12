import asyncio
import socketio
import sys
from common import apply, Op, x_form_shift

sio = socketio.AsyncClient()
queue = asyncio.Queue()

id = sys.argv[1]
cbuf = []
clist = []
crec = 0



async def do(op):
    global crec
    cbuf.append(op)
    crec1 = crec
    crec = 0
    apply(clist, op)
    await sio.emit('op', {'c':id, 'ack':crec1, 'op':op.to_json()})
    
async def read_user_input():
    loop = asyncio.get_event_loop()
    while True:
        text = await loop.run_in_executor(None, input)
        if text:
            op = text.split(",")
            if op[0]=='ins':
                await queue.put({'type':'op', 'op': Op(op[0], int(op[1]), op[2], id)})
            elif op[0] == 'del':
                await queue.put({'type':'op', 'op': Op(op[0], int(op[1]))})

async def event_loop():
    while True:
        event = await queue.get()
        if event['type'] == 'op':
            await do(event['op'])
        elif event['type'] == 'sop':
            await recv(event['data'])
        print(clist)

async def recv(data):
    global cbuf
    global crec
    x_op, x_ops = x_form_shift(Op.from_json(data['op']), cbuf, data['ack'])
    cbuf = x_ops
    crec += 1
    apply(clist, x_op)

@sio.event
async def connect():
    print(f'client {id} connected to server')

@sio.event
async def init(data):
    global clist
    clist = data['list']
    
@sio.event
async def sop(data):
    await queue.put({'type':"sop", 'data':data})

@sio.event
async def disconnect():
    print(f'client {id} disconnected from server')

async def main():
    await sio.connect('http://localhost:8080')
    async with asyncio.TaskGroup() as tg:
        tg.create_task(read_user_input())
        tg.create_task(event_loop())
    

if __name__ == '__main__':
    asyncio.run(main())
