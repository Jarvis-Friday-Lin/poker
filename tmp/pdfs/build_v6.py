import json,zipfile,uuid,re,copy,collections,hashlib
from pathlib import Path
base=Path.cwd();docs=json.load(open(base/'tmp/pdfs/texts.json'))
def node(t):return {'id':uuid.uuid4().hex,'class':'topic','title':t}
def parse(text):
 root=node('root');stack=[(-1,root)]
 for l in text.splitlines():
  if not l.strip():continue
  d=(len(l)-len(l.lstrip()))//2
  assert (len(l)-len(l.lstrip()))%2==0
  assert d<=stack[-1][0]+1,(d,l)
  while stack[-1][0]>=d:stack.pop()
  n=node(l.strip());stack[-1][1].setdefault('children',{}).setdefault('attached',[]).append(n);stack.append((d,n))
 return root
def children(n):return n.get('children',{}).get('attached',[])
def merge(dst,src):
 for n in children(src):
  old=next((c for c in children(dst) if c['title']==n['title']),None)
  if old:merge(old,n)
  else:dst.setdefault('children',{}).setdefault('attached',[]).append(n)
root=parse((base/'tmp/pdfs/朋友局_v5.txt').read_text());root['title']='Poker · 朋友局系统学习与具体手牌'
root['structureClass']='org.xmind.ui.map.unbalanced'
pre=children(root)[0]
pre['children']['attached']=[c for c in children(pre) if c['title']!='常见手牌怎么处理']
extra=parse((base/'tmp/pdfs/知识补充_v6.txt').read_text())
for b in children(extra):
 if b['title']=='打牌纪律与简单复盘':b['children']['attached']=[c for c in children(b) if c['title']!='全部资料怎样取舍']
merge(root,extra)
v4=parse((base/'tmp/pdfs/具体打法_v4.txt').read_text())
hands=next(n for n in children(v4) if n['title']=='起手牌')
handextra=parse((base/'tmp/pdfs/组合补充_v6.txt').read_text());merge(hands,handextra)
hands['title']='具体组合：按手牌查打法'
# 对别名与小对子子分支做合并，避免查一手牌时散落多处。
small=next(n for n in children(hands) if n['title']=='22–77')
for alias in ['22','44']:
 found=next((n for n in children(hands) if n['title']==alias),None)
 if found:
  existing=next((n for n in children(small) if n['title']==alias),None)
  if existing:merge(existing,found)
  else:small.setdefault('children',{}).setdefault('attached',[]).append(found)
  hands['children']['attached'].remove(found)
# 以常见单手牌为优先入口，比较题归入独立子组。
group_names=['口袋对子','A系手牌','K系手牌','Q、J及T系手牌','同花连张与低张牌','边缘牌与组合对比']
groups={k:node(k) for k in group_names}
for h in children(hands):
 t=h['title']
 if t in ['AA','KK','QQ','JJ','TT','99','88','22–77']:g='口袋对子'
 elif t in ['A5s','ATs','AQ','AK','小Ax同花','A8','AQ、AJ、KJ、J9、77、KT、AT','A7o、A6o、AJo','AJs、KJs、KTs','AKo']:g='A系手牌'
 elif t in ['KQs','KQo']:g='K系手牌'
 elif t in ['JTs','QJs','QTs','T9s','Q9','Q7s、T7s','JTo、65s及缺牌练习']:g='Q、J及T系手牌'
 elif t in ['同花连张','65s','96s','64s、67s','54s、J7s、J6s、QJo','67o、78s、Q8o']:g='同花连张与低张牌'
 else:g='边缘牌与组合对比'
 groups[g].setdefault('children',{}).setdefault('attached',[]).append(h)
hands['children']={'attached':[g for g in groups.values() if children(g)]}
root['children']['attached'].insert(1,hands)
# 必要术语在同一图内解释，不另做预览文件。
terms=node('符号与使用方法')
for t,detail in [('s／o','s为同花，o为不同花；未注明花色时，不擅自补具体花色'),('位置','UTG枪口、HJ中后位、CO关煞位、BTN按钮、SB小盲、BB大盲；人数不同具体位置也会变'),('BB／有效筹码','BB为大盲单位；有效筹码按自己与目标对手较短的后手计算'),('open／3bet／4bet','open为首次加注；3bet为翻前再次加注；4bet为再加注回去'),('cbet／check-raise','cbet为翻前主动方翻后持续下注；check-raise为先过牌再加注'),('阅读顺序','通用分支学判断方法；具体组合按翻前、翻后与牌面展开。全部内容在本文件内，备注仅作来源核对'),('课程结论的边界','保留原课的筹码、位置和对手条件，不把正常尺度的结论套到异常大注或极紧范围'),('原文缺失','对未给出完整牌面或前后矛盾的内容已标注；不凭空补成固定打法')]:
  terms.setdefault('children',{}).setdefault('attached',[]).append({'id':uuid.uuid4().hex,'class':'topic','title':t,'children':{'attached':[node(detail)]}})
root['notes']={'plain':{'content':'本图依据会员目录全部87份PDF（712页）逐份提取和核对后整理，参考原Poker.xmind的情境→行动→原因→例外写法。来源是AI生成笔记，未观看视频。具体手牌内容保留课程条件；HUD、职业规划和保险等非本次学习重点不再单设分支。必要的跨玩法例子会注明锦标赛前提。\n\n符号与阅读：\n'+'\n'.join(c['title']+'：'+children(c)[0]['title'] for c in children(terms))}}
# 把符号说明放根备注，同时在每个需要解释的主干备注说明；不额外挤占学习主干。
# 逐份资料的处理记录在根备注中，避免形成“回看课程”分支。
usage={
1:('具体组合/TT；下注目的','口袋T转诈唬的目标范围与河牌尺度'),2:('具体组合/A8；抓诈赔率','单色面顶两对、前位诈唬与赔率校正'),3:('具体组合/44；纪律','多人暗三拿价值、松凶形象与控池'),4:('具体组合/QQ；抓诈','深筹码葫芦被超池再加注，形象不能替代范围'),5:('翻前/3bet；具体组合/KQo','赔率不能替代手牌质量，尺度结合人数和底池'),6:('具体组合/JJ；翻后cbet','低连张湿面超对的保护需求与范围劣势'),7:('翻前入池纪律','减少limp、少被动3bet、收紧不同花边缘牌'),8:('翻前尺度；翻后cbet','尺度别泄露牌力，未中可过牌，不为形象硬打'),9:('具体组合/99','中暗三后仍重估顺子和强加注范围'),10:('下注/小注','downbet保留边缘继续范围与后续计划'),11:('具体组合/同花连张','45s、89s及深度、位置差异'),12:('翻后/范围与坚果优势','K55与KK5的叠牌范围比较'),13:('具体组合/同花连张','同花与不同花不能只比较全下胜率'),14:('下注/超池','坚果优势、对手范围与转牌风险'),15:('翻后/范围优势','保留范围分布的决策含义，不保留图表数值'),16:('具体组合/ATs','完整翻前位置、挤压和翻后牌面条件'),17:('具体组合/KK','翻前尺度、深度与A高或低连张面'),18:('诈唬与抓诈','诈唬、抓诈取决于对手与EV，不以紧张刺激为目标'),19:('认识朋友/现场动作','动作时机、个人习惯与行为辅助信息'),20:('翻后/两对','相对牌力、主动权与多人池'),21:('具体组合/A5s','阻挡和可玩性；原文待补充部分不虚构'),22:('具体组合/AA','翻前造池、翻后控池'),23:('具体组合/同花连张；翻后/三条顺子','天顺的快打、混合过牌与更大顺子风险'),24:('下注/SPR；同花连张','筹码深度、隐含赔率与底池大小'),25:('具体组合/A5s、AJs、KJs、KTs；4bet','价值和诈唬选择、尺度与胜率实现'),26:('具体组合/TT','完整翻前节点与不同翻后牌面'),27:('具体组合/AQ','同花不同花、3bet和4bet、翻后中与不中'),28:('下注频率；认识朋友','保留连贯范围与标准策略基准，不建纯GTO理论分支'),29:('具体组合/QTs、QQ；阻挡注','前位中等牌力、支付目标与应对加注'),30:('具体组合/AT、KT、QT、JT、T9、T7','不同顶对踢脚、顺子潜力、位置与过牌'),31:('纪律/课程与比赛；复盘','十个观察方向合入复盘，保留过度针对某朋友的教训'),32:('下注/目的','中等摊牌牌力不混淆价值与诈唬'),33:('具体组合/AK；转牌小注','有无位置的两个小注例子'),34:('翻前/范围结构','limp例外、牌面覆盖与同桌范围结构'),35:('具体组合/QQ','完整翻前深度与多人、干湿、A或K牌面'),36:('具体组合/AK','翻前范围、翻后未中及过牌体系'),37:('翻前/小盲与大盲','位置、冷跟、挤压与limp例外'),38:('具体组合/KQs、KQo','同花不同花每个节点及翻后顶对'),39:('纪律/休息与情绪','朋友局目的、休息、EGO与控池'),40:('具体组合/ATs；下注尺度','对手open大小影响继续范围；原文错误牌力不沿用'),41:('具体组合/JJ','每类牌面、控池、raise与薄价值'),42:('具体组合/KQo、67o、78s、Q8o','低额局各尺度和针对性牌例'),43:('翻前/冷跟注','位置、身后挤压、弱玩家与冤家牌'),44:('诈唬/半诈唬与多街','翻牌与转河频率、持续下注计划'),45:('诈唬与抓诈/A高','什么时候跟、什么时候放弃'),46:('具体组合/99','完整位置、未中、中set与转牌高低张'),47:('诈唬/组合听牌','改善空间、位置与后续街停止条件'),48:('纪律/资金与休息','避免边缘资金压力，去掉锦标赛活动规划'),49:('具体组合/88','套池、深浅筹码与推回仅被强牌支付的区别'),50:('具体组合/99、Q7o、72o','同尺度不同牌面防守；去掉MDF数字分支'),51:('具体组合/96s、T9s、J8s、TT、A5s','四类阻挡用途，纠正错误顺子记法'),52:('具体组合/TT、Q9；阻挡逻辑','不阻挡失败听牌的抓诈，缺牌不补造'),53:('具体组合/Q7s、T7s','按行动线比较河牌诈唬，原花色矛盾注明'),54:('具体组合/AQ、AJ、KJ、J9、77、KT、AT','单张成顺后延迟价值；原Qx结论存疑'),55:('具体组合/AQ；翻后cbet','同牌不同位置与后门的区别'),56:('具体组合/22、JJ、KK、96s、99、小Ax、K7o','第一期问卷逐种手牌结论'),57:('具体组合/小Ax同花；下注/两条街','A顶对价值上限与三条街视角'),58:('纪律；诈唬准备','金额、波动与面子对决策的影响'),59:('具体组合/AA、TT；下注尺度','两种葫芦的不同尺度和阻挡注'),60:('具体组合/A2s、A4s、QJs、64s、67s、44','两份问卷均核对，重复结论合并并保留差异前提'),61:('下注/价值与诈唬范围','极化与融合的含义融入尺度选择'),62:('翻前/尺度','前位大小两种逻辑、桌况与范围'),63:('具体组合/JTs','完整open、两类3bet情境、4bet及翻后路线'),64:('认识朋友/高频cbet','区分真高频与只拿强牌下注'),65:('具体组合/65s','170BB的翻前、K67翻牌、J梅花转牌和河牌目标'),66:('具体组合/54s、J7s、J6s、QJo等','第三期问卷逐例，缺牌及非法90记法标注'),67:('翻后/低位叠牌','set与trips、774和JJ5的范围差别'),68:('认识朋友/实际摊牌','翻前松紧与主动性，删除HUD表'),69:('具体组合/T9s；认识朋友','同两对按对手类型跟弃，删除线上统计数值'),70:('认识朋友/再加注与继续习惯','用实际行为替代HUD，保留样本和位置局限'),71:('具体组合/A7o、A6o、AJo','摊牌价值及A花色对河牌诈唬的影响'),72:('具体组合/QQ、AK；转牌叠牌','KT4到T，随范围变化调整'),73:('翻后/多人；认识朋友','线下偏离、单挑前提与实际范围'),74:('具体组合/J9s、AKo；多人底池','多人紧度、无位置超对、隔离尺度'),75:('翻前/位置与范围结构','相邻位置、BTN、CO及两盲差异'),76:('翻后/多人；纪律','无法靠单一尺度消除多人，接受波动并收紧'),77:('纪律/舒服的级别与复盘','只保留生活承受力、机会成本，不建职业规划'),78:('认识朋友/按习惯调整','有证据才偏离、多人更谨慎'),79:('具体组合/AQ；诈唬停止条件','同一顶对相对价值与不适合的河牌'),80:('翻后/范围与坚果优势；JJ','超对并不保证低连张面的整体优势'),81:('具体组合/AKo；价值下注','顺子与听牌收费的风险回报，错误葫芦描述纠正'),82:('具体组合/22；尺度不敏感玩家','价值支付范围分街调整；原牌面矛盾不补造'),83:('具体组合/KQo；认识朋友','每街更新范围，缺失K13牌面标注'),84:('具体组合/QJo；诈唬停止','小翻牌接大转牌的适用条件，反复朋友局不机械用'),85:('具体组合/边缘牌','A8o、K9o、同花隔张、不同花连张'),86:('具体组合/小对子、QQ、Q9；纪律','86–89合集逐段核对；保留明确手牌与行动目的，去掉职业和保险细节')}
bydoc=[]
for d in docs:
 m=re.search(r'[（(]\s*(\d+)',d['file']);n=int(m[1]) if m else 86
 assert n in usage
 assert all(p.strip() for p in d['pages'])
 assert (base/'会员'/d['file']).exists()
 route,meaning=usage[n];bydoc.append({'file':d['file'],'pages':len(d['pages']),'route':route,'retained':meaning})
root['notes']['plain']['content']+='\n\n逐份覆盖记录（只记来源，学习正文均在图中）：\n'+'\n'.join(f"{d['file']}｜{d['pages']}页｜{d['route']}｜{d['retained']}" for d in bydoc)
# 将组合与主题的来源备注留在原位，不再造来源子分支。
for b in children(root):
 relevant=[d for d in bydoc if (b is hands and '具体组合' in d['route']) or (b is not hands and b['title'].split('：')[0] in d['route'])]
 b['notes']={'plain':{'content':'来源对应关系及逐份处理记录见中心主题备注。本分支正文全部是可展开的知识节点。\n'+ '\n'.join(d['file']+'：'+d['retained'] for d in relevant)}}
# 合并重复的“Q9”应对，删除与后续完整读取矛盾的旧“不知道答案”节点。
def prune(n):
 remove={'A84面对重注','Q458Q，三枪后被raise'}
 if 'children' in n:
  n['children']['attached']=[c for c in children(n) if c['title'] not in remove]
  for c in children(n):prune(c)
prune(root)
# 核心学习内容同一张图，默认展开主干，第二层及手牌收起以便查阅。
ids=[];titles=[];maxdepth=0

def walk(n,depth=0):
 global maxdepth
 ids.append(n['id']);titles.append(n['title']);maxdepth=max(maxdepth,depth)
 if depth>=2 and children(n):n['branch']='folded'
 else:n.pop('branch',None)
 for c in children(n):walk(c,depth+1)
walk(root)
sheet={'id':uuid.uuid4().hex,'class':'sheet','title':'朋友局知识与具体组合','rootTopic':root}
out=base/'Poker_朋友局完整学习笔记_v6.xmind'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,obj in [('content.json',[sheet]),('metadata.json',{'creator':{'name':'Codex'},'activeSheetId':sheet['id']}),('manifest.json',{'file-entries':{'content.json':{},'metadata.json':{}}})]:z.writestr(name,json.dumps(obj,ensure_ascii=False))
assert len(docs)==87 and sum(len(d['pages']) for d in docs)==712
assert set(d['file'] for d in docs)==set(p.name for p in (base/'会员').glob('*.pdf'))
assert len(ids)==len(set(ids))
assert len(children(root))==7
assert '回看课程' not in titles
assert zipfile.ZipFile(out).testzip() is None
(base/'tmp/pdfs/v6_coverage.json').write_text(json.dumps({'sources':bydoc,'nodes':len(ids),'branches':[c['title'] for c in children(root)],'hand_topics':[h['title'] for g in children(hands) for h in children(g)]},ensure_ascii=False,indent=2))
print(json.dumps({'output':str(out),'pdf_count':len(docs),'pages':712,'main_branches':len(children(root)),'hand_groups':len(children(hands)),'hand_topics':sum(len(children(g)) for g in children(hands)),'nodes':len(ids),'max_depth':maxdepth,'bytes':out.stat().st_size},ensure_ascii=False))
