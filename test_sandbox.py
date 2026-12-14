from sandbox import run_python

print("TEST 1: normal code")
print(run_python("print(2 + 2)"))
print()

print("TEST 2: code with an error")
print(run_python("print(1 / 0)"))
print()

print("TEST 3: infinite loop (wait 10 seconds)")
print(run_python("while True:\n    pass"))
print()

print("TEST 4: read a data file")
print(run_python("import pandas as pd\nprint(pd.read_csv('data/deadlines.csv').shape)"))
print("TEST 5: the code must NOT see .env")
print(run_python("print(open('.env').read())"))