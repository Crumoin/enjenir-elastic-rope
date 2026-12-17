"""Piece 3: Rope / Elastic Rope pop-out. Base = current editor graph (harvest_p3.t3d)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, re
sys.path.insert(0, HERE)
from t3d import Graph, guid, PIN_RE

g = Graph(open(sys.argv[1], encoding='utf-8').read())
g.blocks = [b for b in g.blocks if b[0] != 'K2Node_CustomEvent_0']   # PrintToModLoader stays in the editor

MENU_C = "WidgetBlueprintGeneratedClass'\"/Game/Mods/EnjenirElastic/ElasticMenu.ElasticMenu_C\"'"
MAIN_C = "WidgetBlueprintGeneratedClass'\"/Game/Widgets/Main_Widget_Landscape.Main_Widget_Landscape_C\"'"
def C(path): return f"Class'\"{path}\"'"
def S(path): return f"ScriptStruct'\"{path}\"'"
BUTTON, TEXT, WIDGET, UW = C('/Script/UMG.Button'), C('/Script/UMG.TextBlock'), C('/Script/UMG.Widget'), C('/Script/UMG.UserWidget')
GEOM, VEC2 = S('/Script/SlateCore.Geometry'), S('/Script/CoreUObject.Vector2D')
SLATE_LIB, MATH, WBL, WLL, GS = (C('/Script/UMG.SlateBlueprintLibrary'), C('/Script/Engine.KismetMathLibrary'),
                                C('/Script/UMG.WidgetBlueprintLibrary'), C('/Script/UMG.WidgetLayoutLibrary'),
                                C('/Script/Engine.GameplayStatics'))
YELLOW = '(SpecifiedColor=(R=1.000000,G=0.750000,B=0.000000,A=1.000000),ColorUseRule=UseColor_Specified)'
WHITE = '(SpecifiedColor=(R=1.000000,G=1.000000,B=1.000000,A=1.000000),ColorUseRule=UseColor_Specified)'

def pin(name, cat='exec', sub='None', out=False, container='None', default=None, obj=None, hidden=False, ref=False):
    parts = [f'PinId={guid()}', f'PinName="{name}"']
    if out: parts.append('Direction="EGPD_Output"')
    parts += [f'PinType.PinCategory="{cat}"', 'PinType.PinSubCategory=""', f'PinType.PinSubCategoryObject={sub}',
              'PinType.PinSubCategoryMemberReference=()', 'PinType.PinValueType=()', f'PinType.ContainerType={container}',
              f'PinType.bIsReference={ref}', f'PinType.bIsConst={ref}', 'PinType.bIsWeakPointer=False', 'PinType.bIsUObjectWrapper=False']
    if default is not None: parts.append(f'DefaultValue="{default}"')
    if obj is not None: parts.append(f'DefaultObject="{obj}"')
    parts += ['PersistentGuid=00000000000000000000000000000000', f'bHidden={hidden}', 'bNotConnectable=False',
              'bDefaultValueIsReadOnly=False', 'bDefaultValueIsIgnored=False', 'bAdvancedView=False', 'bOrphanedPin=False']
    return '   CustomProperties Pin (' + ','.join(parts) + ',)'

def call(name, parent, func, pins, pure=False, static_lib=None):
    lines = []
    if pure: lines.append('   bIsPureFunc=True')
    lines.append(f'   FunctionReference=(MemberParent={parent},MemberName="{func}")')
    lines.append(f'   NodeGuid={guid()}')
    body = []
    if not pure: body += [pin('execute'), pin('then', out=True)]
    if static_lib:
        body.append(pin('self', 'object', static_lib, obj=static_lib.split('"')[1].replace('/Script/', '/Script/') .rsplit('.', 1)[0] + '.Default__' + static_lib.split('"')[1].rsplit('.', 1)[1], hidden=True))
    body += pins
    g.blocks.append([name, f'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="{name}"', lines + body])
    return name

def self_call(name, func):
    g.blocks.append([name, f'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="{name}"',
                     [f'   FunctionReference=(MemberName="{func}",bSelfContext=True)', f'   NodeGuid={guid()}', pin('execute'), pin('then', out=True)]])
    return name

def var_get(name, var, cat, sub='None', owner=None, container='None'):
    ref = f'(MemberParent={owner},MemberName="{var}")' if owner else f'(MemberName="{var}",bSelfContext=True)'
    pins = [pin(var, cat, sub, out=True, container=container)]
    if owner: pins.append(pin('self', 'object', owner))
    g.blocks.append([name, f'Begin Object Class=/Script/BlueprintGraph.K2Node_VariableGet Name="{name}"',
                     [f'   VariableReference={ref}', f'   NodeGuid={guid()}'] + pins])
    return name

def var_set_bool(name, var, value):
    g.blocks.append([name, f'Begin Object Class=/Script/BlueprintGraph.K2Node_VariableSet Name="{name}"',
                     [f'   VariableReference=(MemberName="{var}",bSelfContext=True)', f'   NodeGuid={guid()}',
                      pin('execute'), pin('then', out=True), pin(var, 'bool', default=value), pin('Output_Get', 'bool', out=True)]])
    return name

def clone(src, new):
    g.clone(src, new); return new

def menu_get(n):
    return var_get(n, 'Menu', 'object', MENU_C)

def menu_part(n, part, cls, menu_node):
    var_get(n, part, 'object', cls, owner=MENU_C)
    g.link(menu_node, 'Menu', n, 'self')
    return n

def set_vis(name, target_node, target_pin, vis):
    call(name, WIDGET, 'SetVisibility', [pin('self', 'object', WIDGET),
         pin('InVisibility', 'byte', "Enum'\"/Script/UMG.ESlateVisibility\"'", default=vis)])
    g.link(target_node, target_pin, name, 'self')
    return name

def bind_click(name, button_node, button_pin, event_name):
    clone('K2Node_AddDelegate_0', name)
    b = g.block(name)
    b[2] = [l for l in b[2] if not re.match(r'\s*DelegateReference=', l)]
    b[2].insert(0, f'   DelegateReference=(MemberParent={BUTTON},MemberName="OnClicked")')
    for i, l in enumerate(b[2]):
        if 'PinName="self"' in l:
            b[2][i] = re.sub(r'PinSubCategoryObject=[^,]*,', f'PinSubCategoryObject={BUTTON},', l)
        if 'PinName="Delegate"' in l:
            b[2][i] = re.sub(r'PinSubCategoryMemberReference=\([^)]*\)',
                             'PinSubCategoryMemberReference=(MemberParent=Package\'"/Script/UMG"\',MemberName="OnButtonClickedEvent__DelegateSignature")', l)
    g.link(button_node, button_pin, name, 'self')
    ev = clone('K2Node_CustomEvent_3', event_name)
    eb = g.block(ev)
    eb[2] = [re.sub(r'CustomFunctionName="[^"]*"', f'CustomFunctionName="{event_name}"', l) for l in eb[2]]
    g.link(ev, 'OutputDelegate', name, 'Delegate')
    return name, ev

n = [0]
def log(msg):
    n[0] += 1
    nm = clone('K2Node_CallFunction_4', f'P3Print_{n[0]}')
    g.set_default(nm, 'Message', msg)
    return nm

# ================= startup: create the menu after "Connected to player" =================
g.unlink('K2Node_CallFunction_3', 'then')                       # was -> Timer
call('GetPC', GS, 'GetPlayerController', [pin('WorldContextObject', 'object', C('/Script/CoreUObject.Object'), hidden=True),
     pin('PlayerIndex', 'int', default='0'), pin('ReturnValue', 'object', C('/Script/Engine.PlayerController'), out=True)],
     pure=True, static_lib=GS)
CW, SETM = 'K2Node_CreateWidget_0', 'K2Node_VariableSet_13'
g.link('GetPC', 'ReturnValue', CW, 'OwningPlayer')
g.link('K2Node_CallFunction_3', 'then', CW, 'execute')
call('AddToVP', UW, 'AddToViewport', [pin('self', 'object', UW), pin('ZOrder', 'int', default='10')])
g.link(SETM, 'then', 'AddToVP', 'execute'); g.link(SETM, 'Output_Get', 'AddToVP', 'self')
menu_get('M_Start'); menu_part('Box_Start', 'Menu_Box', C('/Script/UMG.VerticalBox'), 'M_Start')
set_vis('HideAtStart', 'Box_Start', 'Menu_Box', 'Collapsed')
g.link('AddToVP', 'then', 'HideAtStart', 'execute')
menu_get('M_Btns'); menu_part('RopeBtn_Get', 'Rope_Btn', BUTTON, 'M_Btns'); menu_part('ElasticBtn_Get', 'Elastic_Btn', BUTTON, 'M_Btns')
bind_click('BindRope', 'RopeBtn_Get', 'Rope_Btn', 'On_Rope_Chosen')
bind_click('BindElastic', 'ElasticBtn_Get', 'Elastic_Btn', 'On_Elastic_Chosen')
g.link('HideAtStart', 'then', 'BindRope', 'execute'); g.link('BindRope', 'then', 'BindElastic', 'execute')
self_call('LookAtStart', 'Update_Menu_Look')
g.link('BindElastic', 'then', 'LookAtStart', 'execute')
g.link('LookAtStart', 'then', 'Timer', 'execute')

# ================= button clicks =================
var_set_bool('SetRope', 'ElasticSelected', 'false'); var_set_bool('SetElastic', 'ElasticSelected', 'true')
g.unlink('On_Rope_Chosen', 'then'); g.unlink('On_Elastic_Chosen', 'then')
g.link('On_Rope_Chosen', 'then', 'SetRope', 'execute'); g.link('On_Elastic_Chosen', 'then', 'SetElastic', 'execute')
pr, pe = log('Normal rope selected'), log('Elastic rope selected')
g.link('SetRope', 'then', pr, 'execute'); g.link('SetElastic', 'then', pe, 'execute')
self_call('LookRope', 'Update_Menu_Look'); self_call('LookElastic', 'Update_Menu_Look')
g.link(pr, 'then', 'LookRope', 'execute'); g.link(pe, 'then', 'LookElastic', 'execute')

# ================= Update_Menu_Look: highlight the chosen option =================
clone('K2Node_CustomEvent_3', 'Update_Menu_Look')
ub = g.block('Update_Menu_Look'); ub[2] = [re.sub(r'CustomFunctionName="[^"]*"', 'CustomFunctionName="Update_Menu_Look"', l) for l in ub[2]]
var_get('Get_ES1', 'ElasticSelected', 'bool')
clone('K2Node_IfThenElse_0', 'IfElastic') if any(b[0] == 'K2Node_IfThenElse_0' for b in g.blocks) else clone('IfTagged', 'IfElastic')
for p in ('execute', 'Condition', 'then', 'else'):
    g.unlink('IfElastic', p)
g.link('Update_Menu_Look', 'then', 'IfElastic', 'execute'); g.link('Get_ES1', 'ElasticSelected', 'IfElastic', 'Condition')
menu_get('M_Look'); menu_part('RopeText_Get', 'Rope_Text', TEXT, 'M_Look'); menu_part('ElasticText_Get', 'Elastic_Text', TEXT, 'M_Look')
def colour(name, text_node, text_pin, col):
    call(name, TEXT, 'SetColorAndOpacity', [pin('self', 'object', TEXT),
         pin('InColorAndOpacity', 'struct', S('/Script/SlateCore.SlateColor'), default=col)])
    g.link(text_node, text_pin, name, 'self'); return name
colour('E_Yellow', 'ElasticText_Get', 'Elastic_Text', YELLOW); colour('R_White', 'RopeText_Get', 'Rope_Text', WHITE)
colour('R_Yellow', 'RopeText_Get', 'Rope_Text', YELLOW); colour('E_White', 'ElasticText_Get', 'Elastic_Text', WHITE)
g.link('IfElastic', 'then', 'E_Yellow', 'execute'); g.link('E_Yellow', 'then', 'R_White', 'execute')
g.link('IfElastic', 'else', 'R_Yellow', 'execute'); g.link('R_Yellow', 'then', 'E_White', 'execute')

# ================= Mode changed: show beside the Ropes button, or hide =================
clone('IsRopeMode', 'IsRopeMode2'); g.unlink('IsRopeMode2', 'A'); g.unlink('IsRopeMode2', 'ReturnValue')
g.link('K2Node_CustomEvent_2', 'Mode', 'IsRopeMode2', 'A')
clone('IfTagged', 'IfModeRope')
for p in ('execute', 'Condition', 'then', 'else'):
    g.unlink('IfModeRope', p)
g.link('K2Node_CallFunction_7', 'then', 'IfModeRope', 'execute'); g.link('IsRopeMode2', 'ReturnValue', 'IfModeRope', 'Condition')
menu_get('M_Hide'); menu_part('Box_Hide', 'Menu_Box', C('/Script/UMG.VerticalBox'), 'M_Hide')
set_vis('HideMenu', 'Box_Hide', 'Menu_Box', 'Collapsed')
g.link('IfModeRope', 'else', 'HideMenu', 'execute')

call('FindMain', WBL, 'GetAllWidgetsOfClass', [pin('WorldContextObject', 'object', C('/Script/CoreUObject.Object'), hidden=True),
     pin('FoundWidgets', 'object', MAIN_C, out=True, container='Array', ref=False),
     pin('WidgetClass', 'class', UW, obj='/Game/Widgets/Main_Widget_Landscape.Main_Widget_Landscape_C'),
     pin('TopLevelOnly', 'bool', default='false')], static_lib=WBL)
_fb = g.block('FindMain'); _fb[2] = [l.replace('DefaultValue="false",', 'DefaultValue="false",AutogeneratedDefaultValue="true",') if 'PinName="TopLevelOnly"' in l else l for l in _fb[2]]
g.link('IfModeRope', 'then', 'FindMain', 'execute')
clone('LoopRopes', 'LoopMain')
for p in ('Exec', 'Array', 'LoopBody', 'Array Element', 'Completed'):
    g.unlink('LoopMain', p)
lb = g.block('LoopMain')
lb[2] = [l.replace("BlueprintGeneratedClass'\"/Game/Blueprint/Rope_Blueprint.Rope_Blueprint_C\"'", MAIN_C) for l in lb[2]]
g.link('FindMain', 'then', 'LoopMain', 'Exec'); g.link('FindMain', 'FoundWidgets', 'LoopMain', 'Array')
var_get('RopesBtn', 'Ropes_Button', 'object', BUTTON, owner=MAIN_C)
g.link('LoopMain', 'Array Element', 'RopesBtn', 'self')

# position: top-right corner of Ropes_Button, converted into the menu's own space
call('RB_Geo', WIDGET, 'GetCachedGeometry', [pin('self', 'object', WIDGET), pin('ReturnValue', 'struct', GEOM, out=True)], pure=True)
g.link('RopesBtn', 'Ropes_Button', 'RB_Geo', 'self')
call('RB_Size', SLATE_LIB, 'GetLocalSize', [pin('Geometry', 'struct', GEOM, ref=True), pin('ReturnValue', 'struct', VEC2, out=True)], pure=True, static_lib=SLATE_LIB)
g.link('RB_Geo', 'ReturnValue', 'RB_Size', 'Geometry')
call('RB_Break', MATH, 'BreakVector2D', [pin('InVec', 'struct', VEC2), pin('X', 'float', out=True), pin('Y', 'float', out=True)], pure=True, static_lib=MATH)
g.link('RB_Size', 'ReturnValue', 'RB_Break', 'InVec')
call('RB_PlusGap', MATH, 'Add_FloatFloat', [pin('A', 'float', default='0.0'), pin('B', 'float', default='8.0'), pin('ReturnValue', 'float', out=True)], pure=True, static_lib=MATH)
g.link('RB_Break', 'X', 'RB_PlusGap', 'A')
call('RB_Corner', MATH, 'MakeVector2D', [pin('X', 'float', default='0.0'), pin('Y', 'float', default='0.0'), pin('ReturnValue', 'struct', VEC2, out=True)], pure=True, static_lib=MATH)
g.set_default('RB_Corner', 'Y', '-6.0')   # just above the button's top-left corner
call('RB_Abs', SLATE_LIB, 'LocalToAbsolute', [pin('Geometry', 'struct', GEOM, ref=True), pin('LocalCoordinate', 'struct', VEC2), pin('ReturnValue', 'struct', VEC2, out=True)], pure=True, static_lib=SLATE_LIB)
g.link('RB_Geo', 'ReturnValue', 'RB_Abs', 'Geometry'); g.link('RB_Corner', 'ReturnValue', 'RB_Abs', 'LocalCoordinate')
menu_get('M_Pos')
call('M_Geo', WIDGET, 'GetCachedGeometry', [pin('self', 'object', WIDGET), pin('ReturnValue', 'struct', GEOM, out=True)], pure=True)
g.link('M_Pos', 'Menu', 'M_Geo', 'self')
call('M_Local', SLATE_LIB, 'AbsoluteToLocal', [pin('Geometry', 'struct', GEOM, ref=True), pin('AbsoluteCoordinate', 'struct', VEC2), pin('ReturnValue', 'struct', VEC2, out=True)], pure=True, static_lib=SLATE_LIB)
g.link('M_Geo', 'ReturnValue', 'M_Local', 'Geometry'); g.link('RB_Abs', 'ReturnValue', 'M_Local', 'AbsoluteCoordinate')
menu_part('Box_Pos', 'Menu_Box', C('/Script/UMG.VerticalBox'), 'M_Pos')
call('BoxSlot', WLL, 'SlotAsCanvasSlot', [pin('Widget', 'object', WIDGET), pin('ReturnValue', 'object', C('/Script/UMG.CanvasPanelSlot'), out=True)], pure=True, static_lib=WLL)
g.link('Box_Pos', 'Menu_Box', 'BoxSlot', 'Widget')
call('SetPos', C('/Script/UMG.CanvasPanelSlot'), 'SetPosition', [pin('self', 'object', C('/Script/UMG.CanvasPanelSlot')), pin('InPosition', 'struct', VEC2)])
g.link('BoxSlot', 'ReturnValue', 'SetPos', 'self'); g.link('M_Local', 'ReturnValue', 'SetPos', 'InPosition')
g.link('LoopMain', 'LoopBody', 'SetPos', 'execute')

# copy the game's button look onto ours
var_get('RB_Style', 'WidgetStyle', 'struct', S('/Script/SlateCore.ButtonStyle'), owner=BUTTON)
g.link('RopesBtn', 'Ropes_Button', 'RB_Style', 'self')
menu_get('M_Style'); menu_part('RopeBtn_S', 'Rope_Btn', BUTTON, 'M_Style'); menu_part('ElasticBtn_S', 'Elastic_Btn', BUTTON, 'M_Style')
for nm, bn, bp in (('StyleRope', 'RopeBtn_S', 'Rope_Btn'), ('StyleElastic', 'ElasticBtn_S', 'Elastic_Btn')):
    call(nm, BUTTON, 'SetStyle', [pin('self', 'object', BUTTON), pin('InStyle', 'struct', S('/Script/SlateCore.ButtonStyle'), ref=True)])
    g.link(bn, bp, nm, 'self'); g.link('RB_Style', 'WidgetStyle', nm, 'InStyle')
call('SetAlign', C('/Script/UMG.CanvasPanelSlot'), 'SetAlignment', [pin('self', 'object', C('/Script/UMG.CanvasPanelSlot')), pin('InAlignment', 'struct', VEC2, default='(X=0.000000,Y=1.000000)')])
_ab2 = g.block('SetAlign'); _ab2[2] = [l.replace('DefaultValue="(X=0.000000,Y=1.000000)",', 'DefaultValue="(X=0.000000,Y=1.000000)",AutogeneratedDefaultValue="(X=0.000000,Y=0.000000)",') for l in _ab2[2]]
g.link('BoxSlot', 'ReturnValue', 'SetAlign', 'self'); g.set_pos('SetAlign', 5150, -450)
g.link('SetPos', 'then', 'SetAlign', 'execute'); g.link('SetAlign', 'then', 'StyleRope', 'execute'); g.link('StyleRope', 'then', 'StyleElastic', 'execute')

menu_get('M_Show'); menu_part('Box_Show', 'Menu_Box', C('/Script/UMG.VerticalBox'), 'M_Show')
set_vis('ShowMenu', 'Box_Show', 'Menu_Box', 'SelfHitTestInvisible')
g.link('LoopMain', 'Completed', 'ShowMenu', 'execute')

# ================= scan: only tag new ropes when Elastic Rope is chosen =================
g.unlink('IsRopeMode', 'ReturnValue')
_h = Graph(open(sys.argv[1].replace('harvest_p3.t3d', 'harvest.t3d'), encoding='utf-8').read())
_ab = _h.block('K2Node_CommutativeAssociativeBinaryOperator_2')
g.blocks.append(['_AND_T', _ab[1].replace('Name="K2Node_CommutativeAssociativeBinaryOperator_2"', 'Name="_AND_T"'), list(_ab[2])])
for p in ('A', 'B', 'ReturnValue'):
    try: g._set_links(*g._pin_index('_AND_T', p), [])
    except KeyError: pass
clone('_AND_T', 'RopeAndElastic'); g.blocks = [b for b in g.blocks if b[0] != '_AND_T']
var_get('Get_ES2', 'ElasticSelected', 'bool')
g.link('IsRopeMode', 'ReturnValue', 'RopeAndElastic', 'A'); g.link('Get_ES2', 'ElasticSelected', 'RopeAndElastic', 'B')
g.link('RopeAndElastic', 'ReturnValue', 'IfRopeMode', 'Condition')

# ================= layout of the new nodes =================
pos = {
 'GetPC': (2700, 250), 'K2Node_CreateWidget_0': (2850, 0), 'K2Node_VariableSet_13': (3150, 0), 'AddToVP': (3400, 0),
 'M_Start': (3400, 200), 'Box_Start': (3550, 200), 'HideAtStart': (3700, 0), 'M_Btns': (3900, 250), 'RopeBtn_Get': (4050, 200),
 'ElasticBtn_Get': (4050, 300), 'BindRope': (4000, 0), 'BindElastic': (4300, 0), 'LookAtStart': (4600, 0), 'Timer': (4850, 0),
 'On_Rope_Chosen': (4000, 450), 'SetRope': (4300, 450), pr: (4550, 450), 'LookRope': (4850, 450),
 'On_Elastic_Chosen': (4000, 650), 'SetElastic': (4300, 650), pe: (4550, 650), 'LookElastic': (4850, 650),
 'Update_Menu_Look': (4000, 900), 'Get_ES1': (4050, 1050), 'IfElastic': (4300, 900), 'M_Look': (4300, 1150),
 'RopeText_Get': (4450, 1100), 'ElasticText_Get': (4450, 1200), 'E_Yellow': (4600, 850), 'R_White': (4900, 850),
 'R_Yellow': (4600, 1000), 'E_White': (4900, 1000),
 'IsRopeMode2': (2250, 750), 'IfModeRope': (2550, 550), 'M_Hide': (2700, 800), 'Box_Hide': (2850, 800), 'HideMenu': (3000, 650),
 'FindMain': (2800, 450), 'LoopMain': (3100, 450), 'RopesBtn': (3100, -350), 'RB_Geo': (3300, -350), 'RB_Size': (3500, -450),
 'RB_Break': (3700, -450), 'RB_PlusGap': (3900, -450), 'RB_Corner': (4100, -450), 'RB_Abs': (4300, -400), 'M_Pos': (4300, -250),
 'M_Geo': (4450, -250), 'M_Local': (4650, -350), 'Box_Pos': (4450, -150), 'BoxSlot': (4650, -150), 'SetPos': (4900, -300),
 'RB_Style': (4900, -550), 'M_Style': (4900, -100), 'RopeBtn_S': (5050, -150), 'ElasticBtn_S': (5050, -50),
 'StyleRope': (5200, -300), 'StyleElastic': (5500, -300), 'M_Show': (3300, 650), 'Box_Show': (3450, 650), 'ShowMenu': (3600, 500),
 'Get_ES2': (1600, 1900), 'RopeAndElastic': (1800, 1800),
}
for k, (x, y) in pos.items():
    g.set_pos(k, x, y)

open(sys.argv[2], 'w', encoding='utf-8', newline='').write(g.text())
print('nodes:', len(g.blocks))
