"""Writes the ElasticMenu widget tree (designer clipboard text) with smaller text and a settings panel."""
import sys
FONT = 'Font=(FontObject=Font\'"/Engine/EngineFonts/Roboto.Roboto"\',TypefaceFontName="Bold",Size={size})'
out = []
def obj(cls, name, body):
    out.append(f'Begin Object Class=/Script/UMG.{cls} Name="{name}"')
    out.extend('   ' + l for l in body)
    out.append('End Object')

def panel(cls, slotcls, name, children, extra=()):
    """children: list of (childClass, childName, slotProps list)"""
    body = []
    for i, (ccls, cname, props) in enumerate(children):
        body.append(f'Begin Object Class=/Script/UMG.{slotcls} Name="{name}_Slot{i}"')
        body.append('End Object')
    for i, (ccls, cname, props) in enumerate(children):
        body.append(f'Begin Object Name="{name}_Slot{i}"')
        body.extend('   ' + p for p in props)
        body.append(f'   Parent={cls}\'"{name}"\'')
        body.append(f'   Content={ccls}\'"{cname}"\'')
        body.append('End Object')
    for i, _ in enumerate(children):
        body.append(f'Slots({i})={slotcls}\'"{name}_Slot{i}"\'')
    body += list(extra) + ['bIsVariable=True', 'bExpandedInDesigner=True']
    obj(cls, name, body)

def text(name, s, size, minw=None, color=None):
    body = [f'Text=NSLOCTEXT("EnjenirElastic", "{name}", "{s}")', FONT.format(size=size)]
    if minw: body.append(f'MinDesiredWidth={minw:.6f}')
    if color: body.append(f'ColorAndOpacity=(SpecifiedColor={color},ColorUseRule=UseColor_Specified)')
    body.append('bIsVariable=True')
    obj('TextBlock', name, body)

# --- root box placed on the canvas
panel('VerticalBox', 'VerticalBoxSlot', 'Menu_Box', [
    ('Button', 'Rope_Btn', ['Padding=(Bottom=2.000000)']),
    ('Button', 'Elastic_Btn', ['Padding=(Bottom=4.000000)']),
    ('Border', 'Settings_Box', []),
])
out += ['Begin Object Class=/Script/UMGEditor.WidgetSlotPair Name="WidgetSlotPair_0"', '   WidgetName="Menu_Box"',
        '   SlotPropertyNames(0)="LayoutData"', '   SlotPropertyNames(1)="bAutoSize"', '   SlotPropertyNames(2)="ZOrder"',
        '   SlotPropertyValues(0)="(Offsets=(Left=0.000000,Top=0.000000,Right=0.000000,Bottom=0.000000),Anchors=(Minimum=(X=0.000000,Y=0.000000),Maximum=(X=0.000000,Y=0.000000)),Alignment=(X=0.000000,Y=1.000000))"',
        '   SlotPropertyValues(1)="True"', '   SlotPropertyValues(2)="100"', 'End Object']
for btn, txt, label in (('Rope_Btn', 'Rope_Text', 'Rope'), ('Elastic_Btn', 'Elastic_Text', 'Elastic Rope')):
    panel('Button', 'ButtonSlot', btn, [('TextBlock', txt, ['Padding=(Left=10.000000,Top=3.000000,Right=10.000000,Bottom=3.000000)'])])
    text(txt, label, 15)

# --- settings panel: dark border > vertical box of rows
panel('Border', 'BorderSlot', 'Settings_Box', [('VerticalBox', 'Settings_Rows', ['Padding=(Left=8.000000,Top=6.000000,Right=8.000000,Bottom=6.000000)'])],
      extra=['BrushColor=(R=0.000000,G=0.000000,B=0.000000,A=0.650000)'])
rows = [('Stiff', 'Stiffness', 200, 10000, 100, 2000), ('Damp', 'Damping', 0, 500, 5, 50), ('Stretch', 'Stretch', 5, 100, 1, 20)]
panel('VerticalBox', 'VerticalBoxSlot', 'Settings_Rows',
      [('TextBlock', 'Settings_Title', ['Padding=(Bottom=4.000000)'])] + [('HorizontalBox', f'{k}_Row', ['Padding=(Bottom=2.000000)']) for k, *_ in rows])
text('Settings_Title', 'Elastic settings (new ropes)', 12, color='(R=1.000000,G=0.750000,B=0.000000,A=1.000000)')
for key, label, lo, hi, step, val in rows:
    vc = ['VerticalAlignment=VAlign_Center']
    panel('HorizontalBox', 'HorizontalBoxSlot', f'{key}_Row',
          [('TextBlock', f'{key}_Label', vc), ('TextBlock', f'{key}_Value', vc), ('SizeBox', f'{key}_Size', vc)])
    text(f'{key}_Label', label, 12, minw=72)
    text(f'{key}_Value', str(val), 12, minw=44)
    panel('SizeBox', 'SizeBoxSlot', f'{key}_Size', [('Slider', f'{key}_Slider', [])],
          extra=['WidthOverride=140.000000', 'bOverride_WidthOverride=True'])
    obj('Slider', f'{key}_Slider', [f'Value={val:.6f}', f'MinValue={lo:.6f}', f'MaxValue={hi:.6f}', f'StepSize={step:.6f}', 'bIsVariable=True'])

open(sys.argv[1], 'w', encoding='utf-8', newline='').write('\r\n'.join(out) + '\r\n')
print(len(out), 'lines')
