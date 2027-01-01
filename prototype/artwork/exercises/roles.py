"""Muscles to colour per exercise: the app's own roles, or Tenset's exercise records where the app has none yet. Writes roles.json."""
from paths import *
import json,glob
G=dict(glute_max='gluteus_maximus',triceps='triceps_brachii',front_delt='deltoid.anterior',biceps='biceps_brachii',adductors='adductors',chest='pectoralis_major',upper_back='upper_back',quads='quadriceps',obliques='obliques',lats='latissimus_dorsi',abs='rectus_abdominis',hamstrings='hamstrings',rear_delt='deltoid.posterior',upper_traps='trapezius',lower_back='erectors',side_delt='deltoid.lateral',serratus='serratus',rotator_cuff='upper_back',calves='calves',glute_med='abductors',tibialis='tibialis')
T={r['id']:r for r in (json.load(open(f)) for f in glob.glob(TENSET+'/data/exercises/*.json'))}
o={}
for m in json.load(open(REPO+'prototype/static/catalogue.json')):
    if m.get('primary'):o[m['id']]=dict(primary=m['primary'],secondary=m['secondary'],source='app',laterality=m['laterality']);continue
    if m['id'] not in T:continue
    r={'primary':[],'secondary':[]}
    for k,v in T[m['id']]['groups'].items():
        r[v]+=['forearm.flexors','forearm.extensors'] if k=='forearms' else [G[k]] if k in G else []
    r['secondary']=[x for x in dict.fromkeys(r['secondary']) if x not in r['primary']];r['primary']=list(dict.fromkeys(r['primary']));o[m['id']]=dict(r,source='tenset',laterality=m['laterality']);print(m['id'],m['name'],r)
json.dump(o,open('roles.json','w'))
