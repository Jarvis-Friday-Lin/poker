import json,zipfile,uuid
from pathlib import Path
base=Path.cwd()
with zipfile.ZipFile(base/'Poker_会员知识体系_正文整理_v1.xmind') as z:sheets=json.loads(z.read('content.json'))
root=sheets[0]['rootTopic']; old=root['children']['attached']; guide=old[0]
names=['01 基础概念与扑克数学','02 翻前策略与范围构建','03 起手牌专题','04 翻后牌面、位置与牌力','05 持续下注与过牌','06 下注尺度与价值获取','07 诈唬、抓诈与阻挡牌','08 GTO与剥削策略','09 对手分析与现场读人','10 资金、心态与纪律','11 学习训练与复盘']
def node(t):return {'id':uuid.uuid4().hex,'class':'topic','title':t,'branch':'folded'}
branches=[node(n) for n in names]; groups={}; count=0
for main in old[1:]:
 for sub in main.get('children',{}).get('attached',[]):
  cat=sub['title']
  for card in sub.get('children',{}).get('attached',[]):
   title=card['title']
   if main['title']=='具体组合':idx=2; group=cat
   elif cat=='翻前下注与范围构建':idx=1;group='入池、加注与继续范围'
   elif cat=='cbet频率与过牌':idx=4;group='频率、范围与行动线'
   elif cat=='小注、超池与价值':idx=5;group='尺度选择与价值目标'
   elif cat=='诈唬与抓诈':idx=6;group='诈唬计划与抓诈决策'
   elif cat=='范围与胜率':idx=0;group='范围与胜率实现'
   elif cat=='SPR、赔率与组合':idx=0;group='SPR、赔率与组合计算'
   elif cat=='阻挡与非阻挡':idx=6;group='阻挡牌与非阻挡牌'
   elif cat=='牌面、位置与相对牌力':idx=3;group='牌面结构与相对牌力'
   elif cat=='GTO、剥削与读人':idx=7;group='理论基准与针对性调整'
   elif cat=='宏观、纪律与复盘':idx=9;group='风险、心态与执行'
   else:raise ValueError(cat)
   if title.startswith('小盲：'):idx=1;group='位置与盲位策略'
   if title.startswith('HUD：'):idx=8;group='线上数据与玩家画像'
   if title.startswith('现场马脚'):idx=8;group='现场行为与信息权重'
   if title.startswith('每条街都更新'):idx=3;group='范围随行动与公共牌更新'
   if title.startswith('牌面覆盖'):idx=1;group='范围结构与牌面覆盖'
   if title.startswith('用问卷'):idx=10;group='训练方法与复盘习惯'
   key=(idx,group)
   if key not in groups:
    groups[key]=node(group);branches[idx].setdefault('children',{}).setdefault('attached',[]).append(groups[key])
   groups[key].setdefault('children',{}).setdefault('attached',[]).append(card);count+=1
# 学习入口保持简短，将路线与知识目录区分。
guide['title']='怎么使用这张图'
guide['children']['attached'][0]['title']='学习顺序：01数学与范围 → 02翻前 → 04牌面与位置 → 05持续下注 → 06尺度 → 07诈唬抓诈'
guide['children']['attached'][1]['title']='03起手牌作为随查专题；08–09用于针对对手调整；10–11贯穿学习与实战复盘'
guide['children']['attached'][2]['title']='按问题查找：翻前怎么进池看02；翻后要不要打看04–05；打多少看06；诈唬或跟注看07'
root['title']='Poker · 会员知识体系 v2（按学习与决策场景分类）'
root['children']['attached']=[guide]+branches
sheets[0]['title']='知识体系 · 11个主题'
path=base/'Poker_会员知识体系_正文整理_v2.xmind'
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
 for name,obj in [('content.json',sheets),('metadata.json',{'creator':{'name':'Codex'},'activeSheetId':sheets[0]['id']}),('manifest.json',{'file-entries':{'content.json':{},'metadata.json':{}}})]:z.writestr(name,json.dumps(obj,ensure_ascii=False))
md=['# Poker会员知识体系 v2','','按11个学习主题重新组织58张知识卡；正文索引保留87份PDF。','']
def walk(n,depth):
 if n['title']=='回看课程':
  md.append('  '*max(0,depth-2)+'- 回看课程：'+ '、'.join(x['title'].replace('来源：','') for x in n['children']['attached']));return
 md.append(('## ' if depth==0 else '### ' if depth==1 else '- ' if depth==2 else '  - ')+n['title'])
 for c in n.get('children',{}).get('attached',[]):walk(c,depth+1)
 if depth<2:md.append('')
for b in branches:walk(b,0)
(base/'Poker_会员知识体系_v2_预览.md').write_text('\n'.join(md))
assert count==58
assert all(b.get('children') for b in branches)
assert zipfile.ZipFile(path).testzip() is None
print('已生成v2：11个主题，58张知识卡，保留第二张正文索引。')
for b in branches:
 print(b['title'],sum(len(g['children']['attached']) for g in b['children']['attached']))
