import re, sys
def links(p):
    out=set(); node=None
    for l in open(p,encoding='utf-8'):
        m=re.match(r'Begin Object Class=\S+ Name="([^"]+)"',l)
        if m: node=m.group(1)
        m=re.search(r'PinName="([^"]+)".*?LinkedTo=\(([^)]*)\)',l)
        if m and node:
            for t in m.group(2).split(','):
                if t.strip(): out.add((node,m.group(1),t.split()[0]))
    return out
a=links(sys.argv[1]); b=links(sys.argv[2])
print('generated',len(a),'in editor',len(b))
for x in sorted(a-b): print('MISSING',x)
for x in sorted(b-a): print('EXTRA',x)
