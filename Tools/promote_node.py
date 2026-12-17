import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
from t3d import guid
def pin(name, cat='exec', sub='None', out=False, hidden=False, obj=None):
    p=[f'PinId={guid()}',f'PinName="{name}"']+(['Direction="EGPD_Output"'] if out else [])
    p+=[f'PinType.PinCategory="{cat}"','PinType.PinSubCategory=""',f'PinType.PinSubCategoryObject={sub}','PinType.PinSubCategoryMemberReference=()','PinType.PinValueType=()','PinType.ContainerType=None','PinType.bIsReference=False','PinType.bIsConst=False','PinType.bIsWeakPointer=False','PinType.bIsUObjectWrapper=False']
    if obj: p.append(f'DefaultObject="{obj}"')
    p+=['PersistentGuid=00000000000000000000000000000000',f'bHidden={hidden}','bNotConnectable=False','bDefaultValueIsReadOnly=False','bDefaultValueIsIgnored=False','bAdvancedView=False','bOrphanedPin=False']
    return '   CustomProperties Pin ('+','.join(p)+',)'
GS="Class'\"/Script/Engine.GameplayStatics\"'"; ACT="Class'\"/Script/Engine.Actor\"'"
cls = sys.argv[1]; clsobj = sys.argv[2]
out=['Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="PromoteMe"',
 '   FunctionReference=(MemberParent='+GS+',MemberName="GetActorOfClass")','   NodePosX=0','   NodePosY=0',f'   NodeGuid={guid()}',
 pin('execute'),pin('then',out=True),pin('self','object',GS,hidden=True,obj='/Script/Engine.Default__GameplayStatics'),
 pin('WorldContextObject','object',"Class'\"/Script/CoreUObject.Object\"'",hidden=True),
 pin('ActorClass','class',ACT,obj=clsobj), pin('ReturnValue','object',cls,out=True),'End Object']
open(sys.argv[3],'w',newline='').write('\r\n'.join(out)+'\r\n')
