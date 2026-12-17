"""Sel_Box: settings panel for the selected elastic rope (pasted onto the ElasticMenu canvas)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'widget_lib.py'), encoding='utf-8-sig').read())

panel('Border', 'BorderSlot', 'Sel_Box', [('VerticalBox', 'Sel_Rows', ['Padding=(Left=8.000000,Top=6.000000,Right=8.000000,Bottom=6.000000)'])],
      extra=['BrushColor=(R=0.000000,G=0.000000,B=0.000000,A=0.650000)'])
out += ['Begin Object Class=/Script/UMGEditor.WidgetSlotPair Name="WidgetSlotPair_0"', '   WidgetName="Sel_Box"',
        '   SlotPropertyNames(0)="LayoutData"', '   SlotPropertyNames(1)="bAutoSize"', '   SlotPropertyNames(2)="ZOrder"',
        '   SlotPropertyValues(0)="(Offsets=(Left=0.000000,Top=0.000000,Right=0.000000,Bottom=0.000000),Anchors=(Minimum=(X=0.000000,Y=0.000000),Maximum=(X=0.000000,Y=0.000000)),Alignment=(X=0.000000,Y=0.000000))"',
        '   SlotPropertyValues(1)="True"', '   SlotPropertyValues(2)="100"', 'End Object']
rows = [('Sel_Stiff', 'Stiffness', 200, 10000, 100, 2000), ('Sel_Damp', 'Damping', 0, 500, 5, 50), ('Sel_Stretch', 'Stretch', 5, 100, 1, 20)]
panel('VerticalBox', 'VerticalBoxSlot', 'Sel_Rows',
      [('TextBlock', 'Sel_Title', ['Padding=(Bottom=4.000000)'])] + [('HorizontalBox', f'{k}_Row', ['Padding=(Bottom=2.000000)']) for k, *_ in rows])
text('Sel_Title', 'Elastic rope settings', 12, color='(R=1.000000,G=0.750000,B=0.000000,A=1.000000)')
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
