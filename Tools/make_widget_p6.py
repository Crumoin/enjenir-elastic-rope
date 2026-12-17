"""Menu_Box (with Unbreakable checkbox) and Sel_Box (elastic part + Unbreakable checkbox) for ElasticMenu."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys
lib = open(os.path.join(HERE, 'widget_lib.py'), encoding='utf-8-sig').read()

def slot_pair(name, align_y):
    return ['Begin Object Class=/Script/UMGEditor.WidgetSlotPair Name="WidgetSlotPair_0"', f'   WidgetName="{name}"',
            '   SlotPropertyNames(0)="LayoutData"', '   SlotPropertyNames(1)="bAutoSize"', '   SlotPropertyNames(2)="ZOrder"',
            f'   SlotPropertyValues(0)="(Offsets=(Left=0.000000,Top=0.000000,Right=0.000000,Bottom=0.000000),Anchors=(Minimum=(X=0.000000,Y=0.000000),Maximum=(X=0.000000,Y=0.000000)),Alignment=(X=0.000000,Y={align_y:.6f}))"',
            '   SlotPropertyValues(1)="True"', '   SlotPropertyValues(2)="100"', 'End Object']

def slider_rows(prefix_rows):
    for key, label, lo, hi, step, val in prefix_rows:
        vc = ['VerticalAlignment=VAlign_Center']
        panel('HorizontalBox', 'HorizontalBoxSlot', f'{key}_Row',
              [('TextBlock', f'{key}_Label', vc), ('TextBlock', f'{key}_Value', vc), ('SizeBox', f'{key}_Size', vc)])
        text(f'{key}_Label', label, 12, minw=72)
        text(f'{key}_Value', str(val), 12, minw=44)
        panel('SizeBox', 'SizeBoxSlot', f'{key}_Size', [('Slider', f'{key}_Slider', [])],
              extra=['WidthOverride=140.000000', 'bOverride_WidthOverride=True'])
        obj('Slider', f'{key}_Slider', [f'Value={val:.6f}', f'MinValue={lo:.6f}', f'MaxValue={hi:.6f}', f'StepSize={step:.6f}', 'bIsVariable=True'])

def unbreak_row(prefix):
    vc = ['VerticalAlignment=VAlign_Center']
    panel('HorizontalBox', 'HorizontalBoxSlot', f'{prefix}Unbreak_Row',
          [('CheckBox', f'{prefix}Unbreak_Check', vc), ('TextBlock', f'{prefix}Unbreak_Text', vc + ['Padding=(Left=6.000000)'])])
    obj('CheckBox', f'{prefix}Unbreak_Check', ['bIsVariable=True'])
    text(f'{prefix}Unbreak_Text', 'Unbreakable', 12)

def rows(p):
    return [(f'{p}Stiff', 'Stiffness', 200, 10000, 100, 2000), (f'{p}Damp', 'Damping', 0, 500, 5, 50), (f'{p}Stretch', 'Stretch', 5, 100, 1, 20)]

# ---------------- Menu_Box ----------------
exec(lib)
panel('VerticalBox', 'VerticalBoxSlot', 'Menu_Box', [
    ('Button', 'Rope_Btn', ['Padding=(Bottom=2.000000)']),
    ('Button', 'Elastic_Btn', ['Padding=(Bottom=4.000000)']),
    ('Border', 'Unbreak_Box', ['Padding=(Bottom=4.000000)']),
    ('Border', 'Settings_Box', []),
])
out += slot_pair('Menu_Box', 1.0)
for btn, txt, label in (('Rope_Btn', 'Rope_Text', 'Rope'), ('Elastic_Btn', 'Elastic_Text', 'Elastic Rope')):
    panel('Button', 'ButtonSlot', btn, [('TextBlock', txt, ['Padding=(Left=10.000000,Top=3.000000,Right=10.000000,Bottom=3.000000)'])])
    text(txt, label, 15)
panel('Border', 'BorderSlot', 'Unbreak_Box', [('HorizontalBox', 'Unbreak_Row', ['Padding=(Left=8.000000,Top=4.000000,Right=8.000000,Bottom=4.000000)'])],
      extra=['BrushColor=(R=0.000000,G=0.000000,B=0.000000,A=0.650000)'])
unbreak_row('')
panel('Border', 'BorderSlot', 'Settings_Box', [('VerticalBox', 'Settings_Rows', ['Padding=(Left=8.000000,Top=6.000000,Right=8.000000,Bottom=6.000000)'])],
      extra=['BrushColor=(R=0.000000,G=0.000000,B=0.000000,A=0.650000)'])
panel('VerticalBox', 'VerticalBoxSlot', 'Settings_Rows',
      [('TextBlock', 'Settings_Title', ['Padding=(Bottom=4.000000)'])] + [('HorizontalBox', f'{k}_Row', ['Padding=(Bottom=2.000000)']) for k, *_ in rows('')])
text('Settings_Title', 'Elastic settings (new ropes)', 12, color='(R=1.000000,G=0.750000,B=0.000000,A=1.000000)')
slider_rows(rows(''))
open(sys.argv[1], 'w', encoding='utf-8', newline='').write('\r\n'.join(out) + '\r\n')
print('menu', len(out))

# ---------------- Sel_Box ----------------
exec(lib)
panel('Border', 'BorderSlot', 'Sel_Box', [('VerticalBox', 'Sel_Rows', ['Padding=(Left=8.000000,Top=6.000000,Right=8.000000,Bottom=6.000000)'])],
      extra=['BrushColor=(R=0.000000,G=0.000000,B=0.000000,A=0.650000)'])
out += slot_pair('Sel_Box', 0.0)
panel('VerticalBox', 'VerticalBoxSlot', 'Sel_Rows',
      [('TextBlock', 'Sel_Rope_Title', ['Padding=(Bottom=4.000000)']), ('VerticalBox', 'Sel_Elastic_Box', ['Padding=(Bottom=4.000000)']), ('HorizontalBox', 'Sel_Unbreak_Row', [])])
text('Sel_Rope_Title', 'Rope settings', 12, color='(R=1.000000,G=0.750000,B=0.000000,A=1.000000)')
panel('VerticalBox', 'VerticalBoxSlot', 'Sel_Elastic_Box',
      [('TextBlock', 'Sel_Title', ['Padding=(Bottom=2.000000)'])] + [('HorizontalBox', f'{k}_Row', ['Padding=(Bottom=2.000000)']) for k, *_ in rows('Sel_')])
text('Sel_Title', 'Elastic', 12)
slider_rows(rows('Sel_'))
vc = ['VerticalAlignment=VAlign_Center']
# Sel_Unbreak_Row built manually so its name matches the slot above
panel('HorizontalBox', 'HorizontalBoxSlot', 'Sel_Unbreak_Row',
      [('CheckBox', 'Sel_Unbreak_Check', vc), ('TextBlock', 'Sel_Unbreak_Text', vc + ['Padding=(Left=6.000000)'])])
obj('CheckBox', 'Sel_Unbreak_Check', ['bIsVariable=True'])
text('Sel_Unbreak_Text', 'Unbreakable', 12)
open(sys.argv[2], 'w', encoding='utf-8', newline='').write('\r\n'.join(out) + '\r\n')
print('sel', len(out))
