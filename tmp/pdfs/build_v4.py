import json,zipfile,uuid
from pathlib import Path
base=Path.cwd();text=(base/'tmp/pdfs/具体打法_v4.txt').read_text()
def node(t):return {'id':uuid.uuid4().hex,'class':'topic','title':t}
root=node('Poker · 会员知识笔记');root['structureClass']='org.xmind.ui.map.unbalanced'
root['notes']={'plain':{'content':'参考Poker.xmind的笔记写法：按情境、打法、原因与例外逐层展开。整理依据为会员目录PDF正文，原件为AI生成笔记，未观看原视频。课程百分比及打法仅适用于其设定前提；疑似错误与缺失牌面未直接当成通用规则。来源与全文保留在第二张正文索引。'}}
stack=[(-1,root)];count=0
for line in text.splitlines():
 if not line.strip():continue
 depth=(len(line)-len(line.lstrip()))//2;n=node(line.strip())
 while stack[-1][0]>=depth:stack.pop()
 stack[-1][1].setdefault('children',{}).setdefault('attached',[]).append(n)
 if depth in (0,1):n['branch']='folded'
 stack.append((depth,n));count+=1
with zipfile.ZipFile(base/'Poker_会员知识体系_正文整理_v3.xmind') as z:sheets=json.loads(z.read('content.json'))
sheets[0]['rootTopic']=root;sheets[0]['title']='按具体情境整理的知识笔记'
# 来源保留于备注，不增加回看课程分支。
source_map={'基础概念与扑克数学':'12、13、15、18、24、25、49、50、51、57','翻前策略':'5、7、8、16、22、25、28、34、37、40、43、56、60、62、75、85及86–89合集','起手牌':'6、11、13、16、17、21、22、24、26、27、35、36、38、41、46、57、63、65、85及86–89合集','翻后牌面与相对牌力':'9、12、20、23、26、54、67、72','持续下注与过牌':'6、8、30、36、41、55、64、65、72、80','下注尺度与价值获取':'1、5、10、14、29、32、33、40、59、61、81、82、83','诈唬、抓诈与阻挡牌':'1、2、4、9、18、32、44、45、47、49、51、52、53、58、65、66、71、79、84','多人底池':'17、20、22、37、73、74、76、78','GTO与剥削':'3、28、42、61、64、73、78、81、82、83、84','对手数据与现场读人':'19、68、69、70','资金、心态与复盘':'3、4、18、31、39、48、56、58、60、66、77及86–89合集'}
for b in root['children']['attached']:
 b['notes']={'plain':{'content':'正文来源：会员'+source_map[b['title']]+'。详细正文见第二张索引。'}}
path=base/'Poker_会员知识笔记_参考原图写法_v4.xmind'
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
 for name,obj in [('content.json',sheets),('metadata.json',{'creator':{'name':'Codex'},'activeSheetId':sheets[0]['id']}),('manifest.json',{'file-entries':{'content.json':{},'metadata.json':{}}})]:z.writestr(name,json.dumps(obj,ensure_ascii=False))
md=['# Poker会员知识笔记 v4','','参考原图，按情境 → 打法 → 原因与例外展开。具体频率保留课程前提，资料来源为AI笔记，未观看原视频。','']
for line in text.splitlines():
 d=(len(line)-len(line.lstrip()))//2
 if d==0:md+=['','## '+line.strip(),'']
 else:md.append('  '*(d-1)+'- '+line.strip())
(base/'Poker_会员知识笔记_v4_预览.md').write_text('\n'.join(md))
# 交付前检查节点、缩进层次与上一次删除要求。
assert zipfile.ZipFile(path).testzip() is None
assert '回看课程' not in json.dumps(sheets,ensure_ascii=False)
assert len(sheets[1]['rootTopic']['children']['attached'])==87
print('主图知识节点：',count,'；主分支：',len(root['children']['attached']))
print('正文索引：87份；文件：',path.name)
