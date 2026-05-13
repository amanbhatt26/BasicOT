import random
import string
import sys

if __name__ == '__main__':
    total_ops = random.randint(1000,10000)
    listlen = 2
    with open(sys.argv[1], "w") as f:
        for i in range(total_ops):
            if listlen == 0:
                op_type = 0
                op_pos = 0
            else:
                op_type = random.randint(0,1)
                op_pos = random.randint(0,listlen+1)

            if op_type == 0:
                op_char = random.choice(string.ascii_letters)
                f.write(f'ins,{op_pos},{op_char}\n')
                listlen += 1
            else:
                f.write(f'del,{op_pos}\n')
                listlen -= 1
