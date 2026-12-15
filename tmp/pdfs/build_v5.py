import json,uuid,zipfile
from pathlib import Path
base=Path.cwd();outline=(base/'tmp/pdfs/朋友局_v5.txt').read_text()
def node(t):return {'id':uuid.uuid4().hex,'class':'topic','title':t}
root=node('Poker · 朋友局学习笔记');root['structureClass']='org.xmind.ui.map.unbalanced'
root['notes']={'plain':{'content':'按朋友局中的决策顺序整理。沿用原Poker.xmind的具体情境、打法、原因和例外的层级写法。依据会员目录PDF正文整理，按本次用途筛选与合并；并非每份课程都需保留独立节点。对手类型按实际观察判断，不假设所有朋友都松或都不会诈唬。课程中的具体建议有位置、筹码和范围前提。'}}
stack=[(-1,root)];count=0
for line in outline.splitlines():
 if not line.strip():continue
 depth=(len(line)-len(line.lstrip()))//2
 assert (len(line)-len(line.lstrip()))%2==0
 assert depth<=stack[-1][0]+1
 while stack[-1][0]>=depth:stack.pop()
 n=node(line.strip());stack[-1][1].setdefault('children',{}).setdefault('attached',[]).append(n)
 if depth==1:n['branch']='folded'
 stack.append((depth,n));count+=1
sheet={'id':uuid.uuid4().hex,'class':'sheet','title':'朋友局实战笔记','rootTopic':root}
out=base/'Poker_朋友局学习笔记_v5.xmind'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,obj in [('content.json',[sheet]),('metadata.json',{'creator':{'name':'Codex'},'activeSheetId':sheet['id']}),('manifest.json',{'file-entries':{'content.json':{},'metadata.json':{}}})]:z.writestr(name,json.dumps(obj,ensure_ascii=False))
md=['# Poker · 朋友局学习笔记','','按具体情境、打法、原因与例外展开。先按朋友的实际习惯判断，不默认所有人都松或都不诈唬。','']
for line in outline.splitlines():
 depth=(len(line)-len(line.lstrip()))//2
 if depth==0:md+=['','## '+line.strip(),'']
 else:md.append('  '*(depth-1)+'- '+line.strip())
(base/'Poker_朋友局学习笔记_v5_预览.md').write_text('\n'.join(md))
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 content=json.loads(z.read('content.json'))
 assert len(content)==1
 assert len(content[0]['rootTopic']['children']['attached'])==6
 for banned in ['回看课程','HUD','WTSD','WSD','WWSF','MDF','职业选择','正文索引']:
  assert banned not in json.dumps(content,ensure_ascii=False),banned
print('已生成',out.name,'；6个主分支；',count,'个节点；单张实战图。')
