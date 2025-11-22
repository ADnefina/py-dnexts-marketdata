names = ["Bob", "Tom", "alice", "Jerry", "Wendy", "Smith"]
new_names = [name.upper() for name in names if len(name) > 3]
print(new_names)
#       ['ALICE', 'JERRY', 'WENDY', 'SMITH']


multiples = [i for i in range(30) if i % 3 == 0]
print(multiples)
#       [0, 3, 6, 9, 12, 15, 18, 21, 24, 27]
