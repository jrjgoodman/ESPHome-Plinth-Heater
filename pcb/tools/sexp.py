"""Tiny S-expression reader/writer for KiCad files."""
import re
TOK = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')
def parse(text):
    stack=[[]]
    for m in TOK.finditer(text):
        o,c,s,a=m.groups()
        if o: stack.append([])
        elif c:
            x=stack.pop(); stack[-1].append(x)
        elif s is not None: stack[-1].append(Str(s[1:-1].replace('\\"','"').replace('\\\\','\\')))
        elif a is not None: stack[-1].append(a)
    return stack[0]
class Str(str): pass
def dump(x, ind=0):
    if isinstance(x,list):
        if all(not isinstance(i,list) for i in x):
            return "("+" ".join(dump(i) for i in x)+")"
        out="("
        first=True
        for i in x:
            if isinstance(i,list): out+="\n"+"  "*(ind+1)+dump(i,ind+1)
            else: out+=("" if first else " ")+dump(i)
            first=False
        return out+")"
    if isinstance(x,Str): return '"'+x.replace('\\','\\\\').replace('"','\\"')+'"'
    return str(x)
def find(x, key):
    return [i for i in x if isinstance(i,list) and i and i[0]==key]
