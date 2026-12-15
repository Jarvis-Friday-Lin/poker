import json,zipfile,uuid,re,copy
from pathlib import Path
base=Path.cwd()
def children(n):return n.get('children',{}).get('attached',[])
def node(t):return {'id':uuid.uuid4().hex,'class':'topic','title':t}
def parse(txt):
 root=node('root');stack=[(-1,root)]
 for l in txt.splitlines():
  if not l.strip():continue
  indent=len(l)-len(l.lstrip());assert indent%2==0
  d=indent//2;assert d<=stack[-1][0]+1
  while stack[-1][0]>=d:stack.pop()
  n=node(l.strip());stack[-1][1].setdefault('children',{}).setdefault('attached',[]).append(n);stack.append((d,n))
 return root
added=[]
def merge(dst,src,path=''):
 for n in children(src):
  old=next((c for c in children(dst) if c['title']==n['title']),None)
  if old:merge(old,n,path+'/'+n['title'])
  else:dst.setdefault('children',{}).setdefault('attached',[]).append(n);added.append(path+'/'+n['title'])
def newids(n):
 n['id']=uuid.uuid4().hex
 for c in children(n):newids(c)
with zipfile.ZipFile(base/'Poker_朋友局完整学习笔记_v6.xmind') as z:sheets=json.loads(z.read('content.json'))
root=sheets[0]['rootTopic'];hands=next(c for c in children(root) if c['title']=='具体组合：按手牌查打法')
main=parse((base/'tmp/pdfs/42知识补充_v7.txt').read_text());merge(root,main,'Poker')
extra=parse((base/'tmp/pdfs/42组合补充_v7.txt').read_text().replace('8有卡顺相关性','8有后续顺子发展空间'))
groups={c['title']:c for c in children(hands)}
handnotes={'A7o、A6o、AJo':[3,28],'QTs':[18,21,33],'TT':[21],'Q9':[21],'99':[21],'88':[24],'KJo':[30],'JTs':[10,30],'KJs、KTs':[36],'Q9o':[36],'JTo':[36],'A7、K7、87s、76s':[6],'QQ、AK':[1],'QJs、89s、97s':[26],'K8o、Q8s':[7],'65s':[7,8],'T9（原文未标同花与否）':[41],'AT、KT':[19]}
for h in children(extra):
 nums=handnotes[h['title']]
 h['notes']={'plain':{'content':'42目录新增核对：'+ '、'.join(f'{n:02d}' for n in nums)+'。与会员对应课程合并，保留冲突及缺失条件，不作为脱离情境的固定打法。'}}
 targets=[]
 lookup='AJs、KJs、KTs' if h['title']=='KJs、KTs' else h['title']
 if h['title']=='QQ、AK':
  targets=[n for g in children(hands) for n in children(g) if n['title'] in ['QQ','AK']]
 else:targets=[n for g in children(hands) for n in children(g) if n['title']==lookup]
 if targets:
  for dst in targets:
   cp=copy.deepcopy(h);newids(cp);merge(dst,cp,'具体组合/'+dst['title'])
   dst.setdefault('notes',{'plain':{'content':''}})['plain']['content']+='\n'+h['notes']['plain']['content']
 else:
  t=h['title']
  if t in ['KJo','K8o、Q8s']:g='K系手牌'
  elif t in ['Q9o','T9（原文未标同花与否）']:g='Q、J及T系手牌'
  elif t in ['A7、K7、87s、76s','AT、KT','QJs、89s、97s']:g='边缘牌与组合对比'
  elif t=='JTo':g='Q、J及T系手牌'
  else:g='同花连张与低张牌'
  groups[g].setdefault('children',{}).setdefault('attached',[]).append(h);added.append('具体组合/'+g+'/'+t)
# 补全后清理失效的缺牌说明；仍未解决的冲突继续保留。
replacements={
 '原PDF缺少完整翻牌':'会员52未给完整翻牌；42-21已补为KJ469，具体对比见本手牌新增节点',
 '完整翻牌与花色描述不足':'42-21已补全点数J9562；花色细节仍不能据此猜测',
 '原文手牌花色与先前行动不足，不补造跟注答案':'按已核对资料列出适用条件，不补造缺失花色',
 '原PDF未列出完整牌面及K的另一张底牌':'42-07已补全为J96两红桃的K8o比较，见K8o、Q8s分支',
 '原文把翻牌写成“A 1 6”，缺少合法点数':'会员66写成“A 1 6”；42-07明确为AT6，已在65s补全条件',
 '翻后叠牌面':'翻后叠牌面',
 'AK可部分过牌控池':'AK增加过牌控池，不能照翻牌高频继续下注',
 'AK可有下注，也有过牌控池频率':'AK增加过牌控池；下注属于结合范围与对手的选择，不是沿用翻牌高频',
}
def revise(n):
 n['title']=replacements.get(n['title'],n['title'])
 if n['title']=='Q8s及缺少完整条件的练习':
  n['title']='第66期Q8s与含K组合：42-07已补充条件'
  # 旧版不再缺牌，避免在同一张图中给相反说明。
  n['children']={'attached':[node('会员原笔记未完整记录；42-07补明J96两红桃，K8o与Q8梅花，具体打法见相应组合分支')]}
 if n['title']=='具体牌面未明确时，不写成必跟':pass
 for c in children(n):revise(c)
revise(root)
# 全部来源覆盖与去重：新目录是对应课程的另一版笔记，不当作42门全新课程。
pdfs=json.load(open(base/'tmp/pdfs/texts42.json'));docx=json.load(open(base/'tmp/pdfs/docx42.json'));mp={int(k):v for k,v in json.load(open(base/'tmp/pdfs/map42.json')).items()};mp[6]=67
inventory=sorted(list((base/'42').glob('*.pdf'))+list((base/'42').glob('*.docx')))
assert len(inventory)==42
assert {p.name for p in inventory}=={d['file'] for d in pdfs}|{docx['file']}
assert all(p.strip() for d in pdfs for p in d['pages'])
# 原会员来源记录仍保留；42中的每份资料补充对应关系与本次处理记录。
usage={1:'补充KT4转牌叠T时AK的过牌与少数听牌继续条件',2:'线上数据转为朋友的松紧与主动性观察，不恢复HUD表',3:'A7o、A6o的牌面与花色冲突交叉标记，不伪造修正',4:'频率按对手位置和机会分别观察，删除线上数值表',5:'保留T9两对按对手类型跟弃及AK的支付习惯',6:'DOCX补A7与K7阻挡支付、87s/76s慢打及三条范围',7:'补K8o题完整牌面和AT6牌面，90无效记法继续标注',8:'65s既有逐街内容合并；河牌仍缺失不填造',9:'高频cbet调整并入认识朋友，避免多人范围过度偏离',10:'补JTs在A♠Q♠3♦、973彩虹、A22的合法牌面和盲位策略',11:'open尺度与范围的两种逻辑合并，不重复建分支',12:'AJo融合价值例及短筹码再加注范围并入现有节点',13:'第二期问卷手牌与前提合并，不复制答案表',14:'阻挡注和强牌小注的自然平衡；QT边缘摊牌例合并',15:'诈唬恐惧与金额压力并入纪律，不恢复面子证明型诈唬',16:'小Ax顶对的价值上限与三街视角合并',17:'十题条件交叉核对，AQs、A5s、ATs、K7o节点合并',18:'QT现成顶对与QJ听顺的不同处理，公共牌缺失继续注明',19:'AT与KT的升级空间、单张成顺控池；Qx绝对下注仍存疑',20:'Q7s、T7s花色矛盾仍存在，只保留行动线比较',21:'补QT非阻挡诈唬、TT抓诈完整点数、Q9对94、A95暗三比较',22:'阻挡牌四种用途合并，保留低频与对手范围条件',23:'99不同牌面防守、Q7o和72o的纪律合并，不恢复MDF表',24:'88完整牌局与河牌1100后剩1200的套池条件补全',25:'资金承受力与休息合并，去掉固定资金倍数和升级表',26:'补QJs、89s、97s组合听牌例与小同花压制风险',27:'99位置、牌面、set快慢打合并，避免无条件跟3bet',28:'补AJs在T74-T-2的A高抓诈，区别弱对子薄价值',29:'入池与诈唬频率、三街计划合并，不复制满池频率表',30:'补KJo与JTs按盲位挤压习惯冷跟；解释overcall',31:'KQo、67o、78s、Q8o四个现金例合并，范围条件保留',32:'JJ已有具体例合并，不新增重复JJ分支',33:'更正QTs在J98成坚果顺子的三街尺度规划；TT误记不沿用',34:'打牌目的、情绪和休息合并，不恢复职业分支',35:'KQs、KQo完整节点合并，绝对频率按朋友实际范围收敛',36:'补Q9o、JTo小盲弃牌和donk；KJs面对不同位置条件',37:'AK各类翻后情境合并，不重复统计概率',38:'QQ深浅筹码及多人干湿面合并',39:'固定朋友局的牌面覆盖和不为平衡拿强牌limp',40:'AK两种位置的小注例合并；A♥K♠却称无黑桃的冲突不沿用',41:'新增T9中等摊牌牌力不应满池同时追求价值和诈唬',42:'复盘与比赛观察方法合并，资金与针对同一松玩家的教训'}
records=[]
for p in inventory:
 num=int(p.name[:2]);isdoc=p.suffix=='.docx'
 d=docx if isdoc else next(d for d in pdfs if d['file']==p.name)
 records.append({'file':p.name,'type':p.suffix[1:],'pages':None if isdoc else len(d['pages']),'member_course':mp[num],'merged':usage[num]})
notes=root.setdefault('notes',{'plain':{'content':''}})['plain']['content']
notes=notes.replace('本图依据会员目录全部87份PDF（712页）逐份提取和核对后整理','本图依据会员目录87份PDF（712页）及42目录41份PDF（366页）、1份DOCX逐份提取和交叉核对后整理')
notes+='\n\n42目录合并记录（共42份，对应主题合并，不重复建课程分支）：\n'+'\n'.join(f"42/{r['file']}｜对应会员{r['member_course']}｜{r['merged']}" for r in records)
root['notes']['plain']['content']=notes
root['title']='Poker · 朋友局完整学习笔记（会员＋42合并）'
# 来源补充备注放在对应主题，学习内容没有外部跳转依赖。
for b in children(root):
 b.setdefault('notes',{'plain':{'content':''}})['plain']['content']+='\n42目录已逐份交叉核对并合并；完整处理记录在中心主题备注。'
ids=[];titles=[]
def finish(n,depth=0):
 ids.append(n['id']);titles.append(n['title'])
 if depth>=2 and children(n):n['branch']='folded'
 else:n.pop('branch',None)
 for c in children(n):finish(c,depth+1)
finish(root)
sheets[0]['title']='朋友局知识与具体组合（合并42）'
assert len(ids)==len(set(ids))
assert len(children(root))==7
assert '回看课程' not in titles
assert len(sheets)==1
out=base/'Poker_朋友局完整学习笔记_会员与42合并_v7.xmind'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,obj in [('content.json',sheets),('metadata.json',{'creator':{'name':'Codex'},'activeSheetId':sheets[0]['id']}),('manifest.json',{'file-entries':{'content.json':{},'metadata.json':{}}})]:z.writestr(name,json.dumps(obj,ensure_ascii=False))
assert zipfile.ZipFile(out).testzip() is None
(base/'tmp/pdfs/v7_coverage.json').write_text(json.dumps({'sources42':records,'added_paths':added,'nodes':len(ids),'output':str(out)},ensure_ascii=False,indent=2))
print(json.dumps({'output':out.name,'sources42':len(records),'pdf_pages42':sum(len(d['pages']) for d in pdfs),'total_sources':129,'nodes':len(ids),'main_branches':len(children(root)),'hand_topics':sum(len(children(g)) for g in children(hands)),'merged_entries':len(added),'bytes':out.stat().st_size},ensure_ascii=False))
