import random

random.seed(1)
with open("big_sample.log", "w") as f:
    for i in range(1000):
        if 600 <= i < 640 or random.random() < 0.03:
            f.write(f"Connection to 10.0.0.{random.randint(1, 50)} failed\n")
        elif random.random() < 0.5:
            f.write(f"User user{random.randint(1, 99)} logged in\n")
        else:
            f.write(f"Request {random.randint(1000, 9999)} completed\n")