import random
import time

i = 0
with open("live.log", "w") as f:
    while True:
        if 400 <= i % 600 < 460:
            line = f"Connection to 10.0.0.{random.randint(1, 50)} failed"
        elif random.random() < 0.5:
            line = f"User user{random.randint(1, 99)} logged in"
        else:
            line = f"Request {random.randint(1000, 9999)} completed"
        f.write(line + "\n")
        f.flush()
        i += 1
        time.sleep(0.1)