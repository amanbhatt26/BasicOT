import random
import string
import sys

if __name__ == '__main__':
    total_ops = 2
    existing_pos = list()
    with open(sys.argv[1], "w") as f:
        for _ in range(total_ops):
            # print("here")
            if len(existing_pos) == 0:
                existing_pos.append([0])
            for _ in range(1):
                # print("here2")
                le = len(existing_pos)
                for i in range(le):
                    # print("here3")
                    newpos = existing_pos[i]
                    existing_pos.append(newpos + [random.randint(0,10)])
                    for _ in range (random.randint(0,10)):
                        existing_pos.append(newpos[:random.randint(0,len(newpos))] + [random.randint(0,10)])
        print(len(existing_pos))
        for pos in existing_pos[:int(len(existing_pos)/2)]:
            typeop = 0
            if typeop == 0:
                f.write(f"ins|{','.join(list(map(lambda x: str(x), pos)))}|{{ \"{random.choice(string.ascii_letters)}\":[] }}\n")
            elif typeop == 1:
                f.write(f"del|{','.join(list(map(lambda x: str(x), pos)))}\n")
            else:
                f.write(f"up|{','.join(list(map(lambda x: str(x), pos)))}|{random.choice(string.ascii_letters)}\n")
            f.flush()
        for pos in existing_pos[int(len(existing_pos)/2):]:
            typeop = random.randint(0,1)
            if typeop == 0:
                f.write(f"ins|{','.join(list(map(lambda x: str(x), pos)))}|{{ \"{random.choice(string.ascii_letters)}\":[] }}\n")
            elif typeop == 1:
                f.write(f"del|{','.join(list(map(lambda x: str(x), pos)))}\n")
            else:
                f.write(f"up|{','.join(list(map(lambda x: str(x), pos)))}|{random.choice(string.ascii_letters)}\n")
            f.flush()
            # else:
            #     op_type = random.randint(0,2)
            #     op_pos = [random.randint(0,tree_height+1) for _ in range(1,tree_height)]

            #     pos = ','.join(list(map(lambda x: str(x), op_pos)))
            # if op_type == 0:
            #     op_char = random.choice(string.ascii_letters)
            #     f.write(f'ins|{pos}|{op_char}\n')
            # elif op_type == 1:
            #     f.write(f'del|{pos}\n')
            # else:
            #     f.write(f'up|{pos}\n')
