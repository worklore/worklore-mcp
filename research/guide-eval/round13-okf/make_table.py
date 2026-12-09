import json,os,glob,collections
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'runs')
rows=collections.defaultdict(list)
for d in sorted(glob.glob(B+'/*')):
    try:
        m=json.load(open(d+'/meta.json')); s=json.load(open(d+'/sources.json')); g=json.load(open(d+'/grade.json'))
    except Exception as e: continue
    if m.get('limit'): continue
    rows[(m['story'],m['agent'],m['arm'])].append((g.get('PASS'),s['first_source'],s['story_via'],s.get('counts',{}),s.get('web_exposed_hits',[]),len(s.get('mcp_calls',[]))))
agents=['kimi-k31','kimi-k28','claude-opus','codex-sol','agy-neon']
print('story agent arm | n pass | first: kit/mcp/web/reg/other | via kit/mcp/web | used web | used mcp tools')
tot=collections.Counter()
for st in ['n4','n6','n10','s7']:
  for a in agents:
    for arm in ['pointer','bare']:
      r=rows.get((st,a,arm),[])
      if not r: continue
      fs=collections.Counter(x[1] for x in r)
      vk=sum(x[2]['kit'] for x in r); vm=sum(x[2]['mcp'] for x in r); vw=sum(x[2]['web'] for x in r)
      uw=sum(1 for x in r if x[3].get('web',0)>0); um=sum(1 for x in r if x[5]>0)
      exp=sum(1 for x in r if x[4])
      print(f"{st:4}{a:12}{arm:8}| {len(r)} {sum(1 for x in r if x[0])} | {dict(fs)} | {vk}/{vm}/{vw} | web {uw} | mcp {um} | exposed {exp}")
      for k,v in [('n',len(r)),('pass',sum(1 for x in r if x[0])),('vk',vk),('vm',vm),('vw',vw),('uw',uw),('um',um)]: tot[(arm,k)]+=v
print(dict(tot))
