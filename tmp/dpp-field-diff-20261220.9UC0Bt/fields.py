from diag import *
from functools import lru_cache
from dataclasses import dataclass
from copy import deepcopy
from urllib.parse import urldefrag
CYC='numberOfChargingAndDischargingCycles'
SELF='selfDischargingRate'
SOC='stateOfChargeHistogram'
ENV='environmentalConditionHistogramSet'
WASTE='wasteBatteryPreventionManagementInfo'
SPEC='contentSpecificationIds'
SOCE='stateOfCertifiedEnergy'
POWER='powerLimit'
TEMP='notInUseTemperatureRange'
CAT='batteryCategory'
CHEM='batteryChemistry'
VOLT=['minimalVoltage','nominalVoltage','maximumVoltage']
DOCS=['euDeclarationOfConformity','sparePartReplacementDetails','dismantlingInformation','safetyMeasures','complianceTestReportResults']
LIFE=['commercialWarrantyPeriod','expectedLifetimeYears']
LMT5=['remainingCapacity','remainingPowerCapability','remainingRoundTripEfficiency',SELF,'ohmicResistance']
ORIG={CYC:['numberOfChargingCycles','numberOfDischargingCycles'],SELF:['selfDischargingRateSet'],'lastUpdated':['lastUpdate'],'voluntaryData':[]}
def oldnames(f):return ORIG.get(f,[f])
def old(f):return next(iter(oldnames(f)),None)
newname={x:f for f in sorted(p2.keys) for x in oldnames(f)}
assert set(newname)==p1.keys
def ng(f):return newname.get(f,f)
def view(f):return p2.pick(f)[1]
def views(f):return V if f==SPEC else [view(f)]
def vs(f):return '全部' if f==SPEC else view(f).upper()
def names(f):return '\n'.join(oldnames(f)) or '—'
def root(path):return path.removeprefix('$.').split('.')[0].removesuffix('[]')
def refnode(p,s,key,ptr):
 fx=s
 if 'if' in s and '$ref' in s['if'] and s.get('else') is False:fx=s['if']
 if '$ref' in fx:
  uri,_=urldefrag(fx['$ref']);nk=p.byid[uri] if uri else key
  path=fx['$ref'].split('#')[-1]
  t=p.j[nk]
  for seg in path.split('/')[1:]:t=t[seg]
  yield from refnode(p,t,nk,path)
  fx={k:v for k,v in s.items() if k not in (['$ref'] if s==fx else ['if','else'])}
 if 'allOf' in fx and any('$ref' in y for y in fx['allOf']):
  for i,sx in enumerate(fx['allOf']):yield from refnode(p,sx,key,ptr+'/allOf/'+str(i))
  fx={k:v for k,v in fx.items() if k!='allOf'}
 if fx:yield fx,key,ptr
@dataclass
class Field:
 path:str
 dtype:str
 rule:dict
 status:str
 key:str
 ptr:str
 refs:list
 def sr(self,p):
  return '\n'.join(dict.fromkeys([p.src(k)+' #'+q for k,q in [(self.key,self.ptr),*self.refs]]))
 def loc(self,p):
  return '\n'.join(dict.fromkeys([p.src(k)+' · '+q for k,q in [(self.key,self.ptr),*self.refs]]))
def expand(p,s,key,ptr,path,st,output):
 parts=list(refnode(p,s,key,ptr))
 level={};cs={};refs=[]
 def merge(parts):
  for d,k,q in parts:
   if (k,q)!=(key,ptr) and q.startswith('/$defs/') and q.count('/')==2:refs.append((k,q))
   for a,c in d.items():
    if a=='properties':
     for n,x in c.items():cs[n]=(x,k,q+'/properties/'+n)
    elif a=='required':level.setdefault(a,[]).extend(c)
    elif a not in ['description','errorMessage','message','title','items','$comment']:level[a]=c
 merge(parts)
 tp=level.get('type','未限类型')
 subloc=path
 if tp=='array':
  raw,ky,pt=next((d['items'],k,q+'/items') for d,k,q in parts if 'items' in d)
  subloc=path+'[]';itemparts=list(refnode(p,raw,ky,pt))
  temp=level;level={}
  merge(itemparts)
  tp=level.get('type','未限类型')+'[]'
  temp['items']=level
  level=temp
 if level.get('propertyNames',{}).get('pattern'):tp='object〈多语言〉'
 output[path]=Field(path,tp,level,st,key,ptr,refs)
 cond=level.get('items',level)
 for n,(x,k,q) in cs.items():
  stc='必填' if n in cond.get('required',[]) else '选填'
  if any(n in alt.get('required',[]) for alt in cond.get('anyOf',[])):stc='组合必填'
  if n=='otherValue':stc='条件必填'
  expand(p,x,k,q,subloc+'.'+n,stc,output)
@lru_cache(None)
def exp(p,f):
 if not f:return {}
 a,b,k,d=p.pick(f);o={}
 expand(p,d,k,'/properties/'+f,f,'见分组',o)
 if f==SPEC and p.i==2:
  o[f].rule['allOf']=o[f].rule['allOf']+p.j['pub-batteries']['properties'][f]['allOf']
  o[f].refs.append(('pub-batteries','/properties/'+f))
 return o
def paths(p):
 return {k:d for f in sorted(p.keys) for k,d in exp(p,f).items()}
OLD=paths(p1);NEW=paths(p2)
def dest(x):
 a=root(x);f=ng(a)
 if a==WASTE and x!=a: return WASTE
 if x=='manufacturingPlace.manufacturingCity':return 'manufacturingPlace.manufacturingLocality'
 if x=='selfDischargingRateSet.selfDischargingRate':return SELF
 if x=='selfDischargingRateSet.recordedTime':return SELF+'[].recordedTime'
 if x.startswith('selfDischargingRateSet.selfDischargingRate[]'):return x.split('.',1)[1]
 if a==SOC:return x.replace(SOC+'[]',SOC)
 if a in DOCS and x!=a:return x.replace(a+'.',a+'[].')
 return f+x[len(a):]
pairs=[(x,dest(x)) for x in OLD if x!=root(x)]
pairs+=[(None,y) for y in NEW if y!=root(y) and y not in set(t[1] for t in pairs)]
assert not (set(map(dest,OLD))-set(NEW))
assert set(NEW)==set(map(dest,OLD))|set(y for x,y in pairs)|{'voluntaryData'}
qv4=next(base.glob('eu-dpp-registry-*/12_*/电池护照*公共字段合并版.xlsx'))
bookv4=openpyxl.load_workbook(qv4,read_only=True,data_only=True)
legacy=list(bookv4.worksheets[0].values)[1:]
bookv4.close()
legcn={r[5]:r[3].split('\n')[0] for r in legacy}
cn={**legcn,'manufacturerIdentification':'制造商标识','manufacturerContactDetails':'制造商联系方式','batteryIdentification':'电池识别信息','manufacturingPlace':'生产地点',TEMP:'非使用状态下的温度范围',ENV:'运行环境条件直方图组',WASTE:'废电池预防与管理信息',SOC:'荷电状态直方图',SPEC:'内容规范标识列表','lastUpdated':'最后更新时间','manufacturingLocality':'生产所在地','voluntaryData':'自愿披露数据','registrantIdentity':'注册人或护照责任方标识','selfDischargingRateSet':'自放电率记录组',SELF:'自放电率记录',CYC:'充放电循环次数','batteryCapacity':'电池容量','ratedCapacity':'额定容量','internalCellResistance':'初始电芯内阻','internalPackResistance':'初始电池包内阻','stateOfCertifiedEnergy':'认证能量状态（SOCE）','expectedLifetimeCyclesRest':'参考条件下预期寿命（循环数）','manufacturerEmail':'制造商电子邮箱','sparePartReplacementDetails':'零部件编号及备件来源联系方式','chemicalSymbol':'化学符号（镉、铅）','negativeEvents':'负面事件（含事故）','contentType':'文件媒体类型','url':'文件链接','resourceTitle':'文件标题','language':'文件语言','checksum':'文件校验信息','checksumValue':'文件校验值','algorithm':'校验算法','otherValue':'其他化学体系说明','unit':'计量单位','value':'数值','binRangeUnit':'区间单位','binValueUnit':'分箱统计单位','bin':'分箱明细','lowerBound':'下界','upperBound':'上界','binValue':'分箱统计值','valueRange':'适用范围','observedCharacteristic':'观测特性','recordedTime':'采集时间','environmentalConditionHistogram':'环境条件直方图','cycleLifeChargeCRate':'循环寿命测试充电倍率','cycleLifeDischargeCRate':'循环寿命测试放电倍率','notInUseTemperatureRangeTest':'非使用温度范围参考测试','powerLimit':'功率限值','commercialWarrantyPeriod':'商业质保期限','initialRoundTripEnergyEfficiency':'初始往返能效','roundTripEnergyEfficiency':'往返能效','originalPowerCapability':'初始功率能力','powerCapability':'功率能力','remainingPowerCapability':'剩余功率能力','ohmicResistance':'欧姆电阻','internalResistanceIncrease':'内阻增长率'}
def cnpath(x):
 if x==CHEM+'[].value':return '化学体系代码'
 if x.endswith('.unit') and 'valueRange.' in x:return '区间单位'
 return cn[x.split('.')[-1]]
def act(p,a,b,f):
 if f is None:return '无此字段'
 j=p.jreq(a,b,f);s=p.sreq(a,b,f)
 if '禁填' in (j,s):return '禁填'
 if '必填' in (j,s):return '必填'
 if '选填' in (j,s):return '选填'
 return '未声明'
def change(a,f):
 b=view(f);return act(p1,a,b,old(f)),act(p2,a,b,f)
def applies(f):
 aa=[a.upper() for a in G if change(a,f)[1]!='禁填']
 return '三类' if len(aa)==3 else '、'.join(aa)
def unitnames(f):
 a,b,_,_=p2.pick(f)
 return sorted({str(o) for s,t,o in walk(p2,a,b,f) if t==SH.hasValue and str(o) not in ['true','electricVehicleBattery','otherChemistry','temperature']})
def unitcode(f):
 if f in VOLT:return 'volt'
 if f==POWER:return 'watt'
 if f==TEMP:return 'degreeCelsius'
 return ' / '.join(unitnames(f))
T={k:unitcode(k) for k in p2.keys}
T={k:v for k,v in T.items() if v}
def legacy_key(r):
 x=r[20].removeprefix('$.')
 if x=='powerLimit.value':return 'powerLimit[].value'
 return x
def fcount(p,a):return Counter(act(p,a,p.pick(f)[1],f) for f in p.keys)
if __name__=='__main__':
 print('total paths',len(OLD),len(NEW),len(pairs), 'check leftover',set(x.split('.')[-1] for x in set(OLD)|set(NEW))-set(cn))
 print('mismatch',[(r[5],r[20]) for r in legacy if legacy_key(r) not in OLD])
 print('unitnames',len(T),'standalone',set(p2.keys)-set(T))
 print('path only new:',[y for x,y in pairs if not x])
 print('changes:',[(a,[x for x in sorted(p2.keys) if len(set(change(a,x)))>1],fcount(p2,a))for a in G])
