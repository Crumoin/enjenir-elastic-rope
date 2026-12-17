"""Piece 6: Unbreakable ropes (normal + elastic). Base = modactor_p5_check.t3d (editor copy)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, re
SP = HERE
base, outp = sys.argv[1], sys.argv[2]
src3 = open(SP + r'\build_p3.py', encoding='utf-8').read()
sys.argv = [sys.argv[0], base]
exec(src3[:src3.index('# ================= startup')])
src5 = open(SP + r'\build_p5.py', encoding='utf-8').read()
exec(src5[src5.index('ROPEC ='):src5.index('# ========================= A)')])

CHECK, VBOX, PCC = C('/Script/UMG.CheckBox'), C('/Script/UMG.VerticalBox'), C('/Script/Engine.PhysicsConstraintComponent')
CLICKED = ('S5_Cast', CAST_OUT)
UNB = 'Unbreakable'
SRC = ('S5_Src', 'Copy_Properties_Actor')

def is_checked(name, check_node, check_pin):
    call(name, CHECK, 'IsChecked', [pin('self', 'object', CHECK), pin('ReturnValue', 'bool', out=True)], pure=True)
    g.link(check_node, check_pin, name, 'self'); return (name, 'ReturnValue')
def add_named(name, tags_src, tag):
    add_tag(name, tags_src); g.set_default(name, 'NewItem', tag); return name
def remove_named(name, tags_src, tag):
    array_fn(name, 'AddTag', 'Array_RemoveItem'); g.link(*tags_src, name, 'TargetArray'); g.set_default(name, 'Item', tag); return name

# ===== A) new ropes placed while "Unbreakable" is ticked get the tag =====
g.unlink('AddKnown', 'then')
menu_get('U_M1'); menu_part('U_Chk1', 'Unbreak_Check', CHECK, 'U_M1')
cnew = AND('U_AndNew', ('IsRopeMode', 'ReturnValue'), is_checked('U_IsChk1', 'U_Chk1', 'Unbreak_Check'))
branch('U_IfNew', *cnew); chain(('AddKnown', 'then'), 'U_IfNew')
add_named('U_AddNew', tags_of('U_NewTags', ('LoopRopes', 'Array Element')), UNB)
plog('P6Print_NewUnb', 'New rope tagged Unbreakable')
chain(('U_IfNew', 'then'), 'U_AddNew'); chain(('U_AddNew', 'then'), 'P6Print_NewUnb')
chain(('P6Print_NewUnb', 'then'), 'IfRopeMode'); chain(('U_IfNew', 'else'), 'IfRopeMode')

# ===== B) every scan: switch breaking off on every joint of Unbreakable ropes =====
clone('AllRopes', 'U_All'); unl('U_All', ('execute', 'then', 'OutActors'))
clone('LoopRopes', 'U_Loop'); unl('U_Loop', ('Exec', 'Array', 'LoopBody', 'Array Element', 'Completed'))
g.link('LoopRopes', 'Completed', 'U_All', 'execute'); g.link('U_All', 'then', 'U_Loop', 'Exec'); g.link('U_All', 'OutActors', 'U_Loop', 'Array')
UR = ('U_Loop', 'Array Element')
has_tag('U_HasUnb', UR, UNB); branch('U_IfUnb', 'U_HasUnb', 'ReturnValue'); g.link('U_Loop', 'LoopBody', 'U_IfUnb', 'execute')
def no_break(prefix, comp_src, entry):
    call(prefix + '_Lin', PCC, 'SetLinearBreakable', [pin('self', 'object', PCC), pin('bLinearBreakable', 'bool', default='false'), pin('LinearBreakThreshold', 'float', default='0.0')])
    call(prefix + '_Ang', PCC, 'SetAngularBreakable', [pin('self', 'object', PCC), pin('bAngularBreakable', 'bool', default='false'), pin('AngularBreakThreshold', 'float', default='0.0')])
    g.link(*comp_src, prefix + '_Lin', 'self'); g.link(*comp_src, prefix + '_Ang', 'self')
    chain(entry, prefix + '_Lin'); chain((prefix + '_Lin', 'then'), prefix + '_Ang')
def clone_node(old, new, unl_pins):
    clone(old, new); unl(new, unl_pins)
clone_node('RopeJoints', 'U_Joints', ['self', 'ReturnValue']); g.link(*UR, 'U_Joints', 'self')
clone_node('LoopRopeJoints', 'U_LoopJ', ['Exec', 'Array', 'LoopBody', 'Array Element', 'Completed'])
g.link('U_IfUnb', 'then', 'U_LoopJ', 'Exec'); g.link('U_Joints', 'ReturnValue', 'U_LoopJ', 'Array')
no_break('U_J', ('U_LoopJ', 'Array Element'), ('U_LoopJ', 'LoopBody'))
clone_node('Children', 'U_Children', ['self', 'ChildActors']); g.link(*UR, 'U_Children', 'self')
clone_node('LoopChildren', 'U_LoopC', ['Exec', 'Array', 'LoopBody', 'Array Element', 'Completed'])
g.link('U_LoopJ', 'Completed', 'U_LoopC', 'Exec'); g.link('U_Children', 'ChildActors', 'U_LoopC', 'Array')
clone_node('ChildJoints', 'U_CJoints', ['self', 'ReturnValue']); g.link('U_LoopC', 'Array Element', 'U_CJoints', 'self')
clone_node('LoopChildJoints', 'U_LoopCJ', ['Exec', 'Array', 'LoopBody', 'Array Element', 'Completed'])
g.link('U_LoopC', 'LoopBody', 'U_LoopCJ', 'Exec'); g.link('U_CJoints', 'ReturnValue', 'U_LoopCJ', 'Array')
no_break('U_C', ('U_LoopCJ', 'Array Element'), ('U_LoopCJ', 'LoopBody'))

# ===== C) selection box: show for every rope; Unbreakable tick box; elastic part only for elastic ropes =====
g.unlink('S5_And4', 'B'); g.link('S5_ClickValid', 'ReturnValue', 'S5_And4', 'B')
g.unlink('S5_ShowSel', 'then')
menu_part('U_SelChk', 'Sel_Unbreak_Check', CHECK, 'S5_M')
branch('U_IfNewSel', 'S5_Same', 'ReturnValue'); chain(('S5_ShowSel', 'then'), 'U_IfNewSel')
CT = ('S5_CT', 'Tags')
# same rope: tick box -> tag
branch('U_IfTicked', *is_checked('U_IsSelChk', 'U_SelChk', 'Sel_Unbreak_Check')); chain(('U_IfNewSel', 'then'), 'U_IfTicked')
has_tag('U_SelHas', CLICKED, UNB)
branch('U_IfHasA', 'U_SelHas', 'ReturnValue'); chain(('U_IfTicked', 'then'), 'U_IfHasA')
branch('U_IfHasB', 'U_SelHas', 'ReturnValue'); chain(('U_IfTicked', 'else'), 'U_IfHasB')
add_named('U_SelAdd', CT, UNB); chain(('U_IfHasA', 'else'), 'U_SelAdd')
plog('P6Print_SelOn', 'Selected rope set Unbreakable'); chain(('U_SelAdd', 'then'), 'P6Print_SelOn')
remove_named('U_SelRm', CT, UNB); chain(('U_IfHasB', 'then'), 'U_SelRm')
plog('P6Print_SelOff', 'Selected rope set breakable'); chain(('U_SelRm', 'then'), 'P6Print_SelOff')
# new selection: tag -> tick box
call('U_SetChk', CHECK, 'SetIsChecked', [pin('self', 'object', CHECK), pin('InIsChecked', 'bool')])
g.link('U_SelChk', 'Sel_Unbreak_Check', 'U_SetChk', 'self'); g.link('U_SelHas', 'ReturnValue', 'U_SetChk', 'InIsChecked')
chain(('U_IfNewSel', 'else'), 'U_SetChk')
# all paths -> elastic part
has_tag('U_SelElastic', CLICKED, 'Elastic'); branch('U_IfElasticSel', 'U_SelElastic', 'ReturnValue')
for src_ in (('U_IfHasA', 'then'), ('P6Print_SelOn', 'then'), ('U_IfHasB', 'else'), ('P6Print_SelOff', 'then'), ('U_SetChk', 'then')):
    chain(src_, 'U_IfElasticSel')
menu_part('U_ElPart', 'Sel_Elastic_Box', VBOX, 'S5_M')
set_vis('U_ShowEl', 'U_ElPart', 'Sel_Elastic_Box', 'Visible'); set_vis('U_HideEl', 'U_ElPart', 'Sel_Elastic_Box', 'Collapsed')
chain(('U_IfElasticSel', 'then'), 'U_ShowEl'); chain(('U_ShowEl', 'then'), 'S5_IfSame')
set_sel('U_SetSelN', CLICKED); chain(('U_IfElasticSel', 'else'), 'U_HideEl'); chain(('U_HideEl', 'then'), 'U_SetSelN')

# ===== D) Copy Settings: copy Unbreakable from any source rope =====
g.unlink('S5_Delay', 'then')
kcall('U_SrcClass', GS, 'GetObjectClass', [pin('Object', 'object', OBJ), pin('ReturnValue', 'class', OBJ, out=True)])
g.link(*SRC, 'U_SrcClass', 'Object')
kcall('U_SrcIsRope', MATH, 'ClassIsChildOf', [pin('TestClass', 'class', OBJ), pin('ParentClass', 'class', OBJ, obj='/Game/Blueprint/Rope_Blueprint.Rope_Blueprint_C'), pin('ReturnValue', 'bool', out=True)])
g.link('U_SrcClass', 'ReturnValue', 'U_SrcIsRope', 'TestClass')
cu = AND('U_AndCopy', ('S5_And1', 'ReturnValue'), ('U_SrcIsRope', 'ReturnValue'))   # valid & not the same rope & is a rope
branch('U_IfCopy', *cu); chain(('S5_Delay', 'then'), 'U_IfCopy')
has_tag('U_SrcUnb', SRC, UNB); branch('U_IfSrcUnb', 'U_SrcUnb', 'ReturnValue'); chain(('U_IfCopy', 'then'), 'U_IfSrcUnb')
TT = ('S5_TT', 'Tags')
add_named('U_CpAdd', TT, UNB); remove_named('U_CpRm', TT, UNB)
chain(('U_IfSrcUnb', 'then'), 'U_CpAdd'); chain(('U_IfSrcUnb', 'else'), 'U_CpRm')
plog('P6Print_Copied', 'Unbreakable setting copied to rope')
chain(('U_CpAdd', 'then'), 'P6Print_Copied'); chain(('U_CpRm', 'then'), 'P6Print_Copied')
set_sel('U_ClearSel3'); chain(('P6Print_Copied', 'then'), 'U_ClearSel3')
chain(('U_ClearSel3', 'then'), 'S5_IfSrc'); chain(('U_IfCopy', 'else'), 'S5_IfSrc')

# ===== layout =====
new = [b[0] for b in g.blocks if b[0].startswith(('U_', 'P6Print'))]
for i, n in enumerate(new): g.set_pos(n, -7000 + (i % 12) * 300, 7600 + (i // 12) * 220)
open(outp, 'w', encoding='utf-8', newline='').write(g.text())
print('nodes:', len(g.blocks))
