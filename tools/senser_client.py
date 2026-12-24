import sys, json, socket
s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); s.settimeout(570)
s.sendall((sys.argv[2]+'\n').encode()); print(s.makefile().readline().strip())
