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


