import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, re
sys.path.insert(0, HERE)
from t3d import Graph, PIN_RE

g = Graph(open(sys.argv[1], encoding='utf-8').read())

if sys.argv[2] == 'list':
    for name, header, lines in g.blocks:
        print('==', name)
        for l in lines:
            m = PIN_RE.match(l)
            if m:
                pn = re.search(r'PinName="([^"]*)"', l).group(1)
                dv = re.search(r'DefaultValue="([^"]*)"', l)
                hid = 'bHidden=True' in l
                print('   ', pn, ('= ' + dv.group(1)) if dv else '', '(hidden)' if hid else '', 'LINKED' if 'LinkedTo=' in l else '')
    sys.exit()

# drop the disabled default events
for n in ('K2Node_Event_1', 'K2Node_Event_2'):
    g.remove(n)

# clear every exec wire, then rebuild them
for name, header, lines in g.blocks:
    for l in lines:
        if PIN_RE.match(l) and 'PinCategory="exec"' in l and 'LinkedTo=' in l:
            g.unlink(name, re.search(r'PinName="([^"]*)"', l).group(1))

P = 'K2Node_CallFunction_4'  # a Print To Mod Loader node used as template
g.clone(P, 'Print_Started'); g.clone(P, 'Print_DelayDone')

msgs = {
    'Print_Started': 'Started',
    'Print_DelayDone': 'Delay finished',
    'K2Node_CallFunction_3': 'Connected to player',
    'K2Node_CallFunction_4': 'Player not found',
    'K2Node_CallFunction_5': 'Rope placed',
    'K2Node_CallFunction_6': 'Build pressed',
}
for n, m in msgs.items():
    g.set_default(n, 'Message', m)

E = 'then'
chain = [('K2Node_Event_0', E), ('Print_Started', 'execute'), None]
g.link('K2Node_Event_0', E, 'Print_Started', 'execute')
g.link('Print_Started', E, 'K2Node_CallFunction_1', 'execute')          # -> Delay
g.link('K2Node_CallFunction_1', E, 'Print_DelayDone', 'execute')        # Delay done
g.link('Print_DelayDone', E, 'K2Node_DynamicCast_0', 'execute')         # -> Cast
g.link('K2Node_DynamicCast_0', E, 'K2Node_VariableSet_1', 'execute')    # -> SET Player
g.link('K2Node_DynamicCast_0', 'CastFailed', 'K2Node_CallFunction_4', 'execute')
g.link('K2Node_VariableSet_1', E, 'K2Node_AddDelegate_0', 'execute')    # bind Rope_Placed
g.link('K2Node_AddDelegate_0', E, 'K2Node_AddDelegate_1', 'execute')    # bind Mode_Changed
g.link('K2Node_AddDelegate_1', E, 'K2Node_AddDelegate_2', 'execute')    # bind Physics_On
g.link('K2Node_AddDelegate_2', E, 'K2Node_CallFunction_3', 'execute')   # Connected
g.link('K2Node_CustomEvent_1', E, 'K2Node_CallFunction_5', 'execute')   # Rope placed
g.link('K2Node_CustomEvent_3', E, 'K2Node_CallFunction_6', 'execute')   # Build pressed
g.link('K2Node_CustomEvent_2', E, 'K2Node_CallFunction_7', 'execute')   # Mode: ...

# tidy layout: main chain left to right
pos = {
    'K2Node_Event_0': (0, 0), 'Print_Started': (250, 0), 'K2Node_CallFunction_1': (550, 0),
    'Print_DelayDone': (800, 0), 'K2Node_CallFunction_2': (850, 200), 'K2Node_DynamicCast_0': (1100, 0),
    'K2Node_CallFunction_4': (1400, -200), 'K2Node_VariableSet_1': (1400, 0),
    'K2Node_AddDelegate_0': (1650, 0), 'K2Node_AddDelegate_1': (1950, 0), 'K2Node_AddDelegate_2': (2250, 0),
    'K2Node_CallFunction_3': (2550, 0),
    'K2Node_CustomEvent_1': (1650, 350), 'K2Node_CallFunction_5': (1950, 350),
    'K2Node_CustomEvent_2': (1650, 550), 'K2Node_CallFunction_7': (1950, 550), 'K2Node_CommutativeAssociativeBinaryOperator_0': (1950, 750),
    'K2Node_CustomEvent_3': (1650, 950), 'K2Node_CallFunction_6': (1950, 950),
    'K2Node_CustomEvent_0': (0, 400),
}
for n, (x, y) in pos.items():
    g.set_pos(n, x, y)

open(sys.argv[2], 'w', encoding='utf-8', newline='').write(g.text())
print('nodes:', len(g.blocks))
