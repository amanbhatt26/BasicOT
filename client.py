import asyncio
import socketio
import sys
import json
from common import Op, x_form_shift, SharedTree

sio = socketio.AsyncClient()
queue = asyncio.Queue()

id = sys.argv[1]
cbuf = []
clist = SharedTree('root',[])
crec = 0

# TODO: Update behaviour to work with SharedTree Objects 

async def do(op):
    await sio.emit('op', op)
    
async def read_user_input():
    global crec
    loop = asyncio.get_event_loop()
    while True:
        try:
            text = await loop.run_in_executor(None, input)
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
                # apply(clist, operation)
                if not clist.is_valid(operation):
                    continue
                clist.apply(operation)
                await queue.put({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})
            elif op[0] == 'del':
                pos = list(map(lambda  x: int(x), op[1].split(',')))
                operation = Op(op[0], pos)
                cbuf.append(operation)
                crec1 = crec
                crec = 0
                # apply(clist, operation)
                if not clist.is_valid(operation):
                    continue
                clist.apply(operation)
                await queue.put({'type':'op', 'op': {'c':id, 'ack':crec1, 'op':operation.to_json()}})

async def event_loop():
    while True:
        event = await queue.get()
        if event['type'] == 'op':
            await do(event['op'])
        elif event['type'] == 'sop':
            await recv(event['data'])
        print(clist.to_json())

async def recv(data):
    global cbuf
    global crec
    x_op, x_ops = x_form_shift(Op.from_json(data['op']), cbuf, data['ack'])
    cbuf = x_ops
    crec += 1
    # apply(clist, x_op)
    clist.apply(x_op)

@sio.event
async def connect():
    print(f'client {id} connected to server')

@sio.event
async def init(data):
    global clist
    clist = SharedTree.from_json(data['tree'])
    
@sio.event
async def sop(data):
    await queue.put({'type':"sop", 'data':data})

@sio.event
async def disconnect():
    print(f'client {id} disconnected from server')

async def main():
    try:
        await sio.connect('http://localhost:8080')
        async with asyncio.TaskGroup() as tg:
            tg.create_task(read_user_input())
            tg.create_task(event_loop())
    except asyncio.CancelledError:
        pass
    finally:
        await cleanup()


async def cleanup():
    with open(f'client{id}.test.state','w') as f:
        f.write(str(clist))
        f.flush()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
