import sys,pickle; sys.path.insert(0,'.'); sys.argv=['x']; import numpy as np; from human import *; X='/tmp/decathlon_work/'; H=Human(); H.want=True
import inspect; Q=pickle.load(open(X+'rec/s03.pkl','rb'))['L']['Hero']; q=Q[100]; d=q['d']; print(d.get('grip')); print([n for n in dir(H) if not n.startswith('_')])
