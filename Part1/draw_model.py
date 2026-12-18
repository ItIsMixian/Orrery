from pathlib import Path
from html import escape
import json
P=Path(__file__).resolve().parent
W,H=5240,6600
S=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
def text(x,y,t,size=24,b=False):S.append(f'<text x="{x}" y="{y}" font-family="Noto Sans SC" font-size="{size}" fill="#000000"'+(' font-weight="bold"' if b else '')+'>'+escape(t)+'</text>')
def panel(x,y,num,title,subtitle):
 text(x+30,y+55,num+'  '+title,36,True);text(x+30,y+100,subtitle,22)
 S.append(f'<line x1="{x+30}" y1="{y+125}" x2="{x+2480}" y2="{y+125}" stroke="#000000" stroke-width="3"/>')
def node(x,y,name,pk,attrs=(),w=660):
 h=78+31*len(pk)+31*len(attrs)+14
 S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="#000000" stroke-width="2"/>');text(x+16,y+40,name,28,True)
 S.append(f'<line x1="{x}" y1="{y+57}" x2="{x+w}" y2="{y+57}" stroke="#000000" stroke-width="1.5"/>')
 for i,t in enumerate(pk):text(x+16,y+85+31*i,t,23)
 cut=y+68+31*len(pk)
 S.append(f'<line x1="{x}" y1="{cut}" x2="{x+w}" y2="{cut}" stroke="#000000" stroke-width="1.5"/>')
 for i,t in enumerate(attrs):text(x+16,cut+28+31*i,t,23)
 return (x,y,w,h)
def edge(a,b,ap='r',bp='l',dashed=False,via=None):
 def port(n,p):
  x,y,w,h=n;return {'r':(x+w,y+h/2),'l':(x,y+h/2),'t':(x+w/2,y),'b':(x+w/2,y+h)}[p]
 ax,ay=port(a,ap);bx,by=port(b,bp)
 if via is None:
  if abs(ay-by)<2 or abs(ax-bx)<2:pts=[(ax,ay),(bx,by)]
  elif ap in ['l','r'] and bp in ['l','r']:mx=(ax+bx)/2;pts=[(ax,ay),(mx,ay),(mx,by),(bx,by)]
  else:my=(ay+by)/2;pts=[(ax,ay),(ax,my),(bx,my),(bx,by)]
 else:pts=[(ax,ay)]+via+[(bx,by)]
 S.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="none" stroke="#000000" stroke-width="2"'+(' stroke-dasharray="10 7"' if dashed else '')+'/>');S.append(f'<circle cx="{bx}" cy="{by}" r="6" fill="#000000"/>')
def note(x,y,lines):
 for i,t in enumerate(lines):text(x,y+33*i,t,22)
text(40,60,'INSURANCE EDA — CASE MODEL AND EXPLICIT AMENDMENTS',44,True)
text(40,110,'Companion to the complete source redraw. Shared names denote ONE entity; boxes may be repeated for readability.',24)
text(40,155,'Solid = identifying; dashed = non-identifying; dot = child/many end. PK above separator. K_* expands below; never a new ID.',24)
text(40,197,'SOURCE = preserved structure. EXPANDED = explicit keys for compressed joins. AMENDED / NEW = our proposed changes.',24)

# 01 Account
x,y=0,260;panel(x,y,'01','ACCOUNT / BILLING / MEMBERSHIP','Source composite identifiers retained; date-sensitive occurrences preserve history.')
a=node(40,y+170,'Account-h',['K_Account'],['Source account attributes retained'],600)
j=node(900,y+170,'Account_BillingAccount',['K_Account (FK)','K_Billing (FK)','RelationshipType, StartDate'],['Source billing attributes retained'],700)
b=node(1900,y+170,'BillingAccount-h',['K_Billing'],['Source billing attributes retained'],600)
edge(a,j);edge(b,j,ap='l',bp='r')
c=node(40,y+560,'Customer',['K_Customer'],['Same person across employers'],600)
m=node(900,y+560,'Account_Member',['K_Account (FK)','K_Customer (FK)','StartDate'],['EndDate'],700)
edge(c,m);edge(a,m,ap='b',bp='t',via=[(340,y+470),(1250,y+470)])
ali=node(1900,y+560,'AccountLegacyAlias',['K_Account (FK)','AliasSource, AliasID'],['Original name / address / contact values'],600)
alias_account=node(1900,y+400,'Account-h [alias reference]',['K_Account'],[],600)
edge(alias_account,ali,ap='b',bp='t')
ad=node(40,y+950,'AcctAdmin',['K_Admin'],['Source admin attributes retained'],600)
ac=node(900,y+950,'Acct_AcctAdmin [EXPANDED]',['K_Account (FK)','K_Admin (FK)','AdminRole (FK -> AdminRole.AdminRole)'],[],700)
role=node(1900,y+950,'AdminRole',['AdminRole'],['AdminDescription'],600)
edge(ad,ac);edge(role,ac,ap='l',bp='r')
# Account reference shown separate to avoid crossing the membership link
ar1=node(40,y+1330,'Account-h [member reference]',['K_Account'],[],600)
ar=node(900,y+1330,'AccountRelation [AMENDED]',['K_Account (member FK)','Master: complete K_Account (FK)','RelationshipType'],['RelationTypeDate','ADD MasterCompanyCode to master key'],700)
ar2=node(1900,y+1330,'Account-h [master reference]',['K_Account'],[],600)
edge(ar1,ar);edge(ar2,ar,ap='l',bp='r')
note(40,y+1740,['Account_Member: overlapping DIFFERENT employers allowed; rejoin = new StartDate; retain 13 months of history.',
'Ending employment must not delete Customer, policies or benefit recipients. Acct_AcctAdmin also references Account-h (K_Account).',
'Alias rows retain original source identity after merges; CompanyCode distinguishes otherwise equal-looking accounts.'])

# 02 Associate
x,y=2620,260;panel(x,y,'02','ASSOCIATE / LICENSING / REPORTING','Different WritingNumbers and SitCodes belong to the same person; broker/recruiter is a separate relationship.')
a=node(x+40,y+170,'Associate-h',['K_Associate'],['Source person attributes retained'],600)
w=node(x+900,y+170,'WritingNumber',['CompanyCode, WritingNumber'],['K_Associate (FK) / IssueDate'],700)
g=node(x+1900,y+170,'ManagerContract',['K_Manager'],['K_Associate (FK)','Parent*: complete K_Manager (FK)'],600)
edge(a,w,dashed=True);edge(w,g)
acc=node(x+40,y+620,'Account-h [reference]',['K_Account'],[],600)
aj=node(x+900,y+620,'Account_Associate',['K_Account (FK), K_Manager (FK)','StartDate'],['Role (FK -> AssociateRole)','StopDate'],700)
gr=node(x+1900,y+620,'ManagerContract [reference]',['K_Manager'],[],600)
edge(acc,aj);edge(gr,aj,ap='l',bp='r')
l=node(x+40,y+1030,'License',['K_License'],['IssueDate, ExpirationDate'],600)
lj=node(x+900,y+1030,'License_WritingNumber [EXPANDED]',['K_License (FK)','CompanyCode, WritingNumber (FK)'],[],700)
wr=node(x+1900,y+1030,'WritingNumber [reference]',['CompanyCode, WritingNumber'],[],600)
edge(l,lj);edge(wr,lj,ap='l',bp='r')
a1=node(x+40,y+1410,'Associate-h [origin reference]',['K_Associate'],[],600)
sj=node(x+900,y+1410,'AssocRelation',['K_Associate (origin FK)','K_Associate (related FK)','RelationType, RelationTypeDate'],['RelationTypeStopDate'],700)
a2=node(x+1900,y+1410,'Associate-h [related reference]',['K_Associate'],[],600)
edge(a1,sj);edge(a2,sj,ap='l',bp='r')
note(x+40,y+1740,['ManagerContract parent reference is NON-identifying and acyclic; source fields carry the complete Parent* key.',
'Licensing must match state, business line and event date. GovernmentAgency and Product-h are preserved in the full source view.',
'Account_Associate.Role remains non-key; role lookup and management-parent links are non-identifying.'])

# 03 Contract
x,y=0,2220;panel(x,y,'03','CONTRACT / BENEFIT / PREMIUM ALLOCATION','Commissions follow a SitCode chain; production credit follows a geographical chain.')
c=node(40,y+170,'Contract-h',['K_Contract'],['Source policy attributes retained'],600)
b=node(900,y+170,'ContractBenefit',['K_Benefit'],['Source benefit attributes retained'],700)
p=node(1900,y+170,'ContractPremium',['K_Premium'],['AnnualizedPremium'],600)
edge(c,b);edge(b,p)
g=node(40,y+580,'ManagerContract [reference]',['K_Manager'],[],600)
j=node(900,y+580,'Premium_MgmtContract',['K_Premium (FK)','K_Manager (FK)'],['Amount, CommissionRate, PMR_C_Fields'],700)
pr=node(1900,y+580,'ContractPremium [reference]',['K_Premium'],[],600)
edge(g,j);edge(pr,j,ap='l',bp='r')
geo=node(40,y+1010,'CoordPositionProdChain',['K_Geo'],['EndDate'],600)
pj=node(900,y+1010,'CoordPosition_ProductionAsset',['K_Premium (FK)','K_Geo (FK)'],['ProductionCreditSplitPercentage'],700)
pr2=node(1900,y+1010,'ContractPremium [reference]',['K_Premium'],[],600)
edge(geo,pj);edge(pr2,pj,ap='l',bp='r')
note(40,y+1410,['Full composite references identify the exact premium, SitCode arrangement and dated geographical position.',
'Preserve previous sale attribution when John / Luis / Adi add benefits or service the policy in successive years.',
'All unchanged product hierarchy, policy subtypes, claims and remittance entities are included in the full source redraw.'])

#04Customer
x,y=2620,2220;panel(x,y,'04','CUSTOMER / CONTRACT ROLES / SELECTIVE BENEFITS','The policy owner, payer and benefit recipient are separate roles; family is represented explicitly.')
p=node(x+40,y+170,'Party [AMENDED endpoint]',['PartyID'],['PERSON or TRUST; see panel 05'],600)
j=node(x+900,y+170,'ContractingPartyInRole [AMENDED]',['K_Contract (FK), PartyID (FK)','Role (FK), StartDate'],['EndDate'],700)
c=node(x+1900,y+170,'Contract-h [reference]',['K_Contract'],[],600)
edge(p,j);edge(c,j,ap='l',bp='r')
a=node(x+40,y+610,'Customer',['K_Customer'],[],600)
b=node(x+900,y+610,'BenefitForBenefitingParty [EXPANDED]',['K_Benefit (FK)','K_Customer (FK)'],[],700)
cb=node(x+1900,y+610,'ContractBenefit [reference]',['K_Benefit'],[],600)
edge(a,b);edge(cb,b,ap='l',bp='r')
a1=node(x+40,y+1030,'Customer [first role]',['K_Customer'],[],600)
r=node(x+900,y+1030,'CustomerRelation',['K_Customer (first FK)','K_Customer (related FK)'],['RelationToCustomer, StartDate, EndDate'],700)
a2=node(x+1900,y+1030,'Customer [related role]',['K_Customer'],[],600)
edge(a1,r);edge(a2,r,ap='l',bp='r')
note(x+40,y+1410,['ContractingPartyInRole.Role references ContractingPartyRole; each party may hold multiple different roles.',
'BenefitForBenefitingParty chooses recipients per BENEFIT: only the son receives the disease rider.',
'The same Customer may receive benefits under several contracts; family links never grant coverage automatically.'])

#05Trust/billing
x,y=0,3830;panel(x,y,'05','PROPOSED AMENDMENTS — TRUST AND BILLING','NEW entities below solve case requirements; they are not claimed to exist in the source blueprint.')
pa=node(900,y+170,'Party [NEW]',['PartyID'],['PartyType: PERSON / TRUST'],700)
pe=node(40,y+520,'PersonParty [NEW]',['PartyID (PK, FK -> Party)'],['K_Customer (FK, UNIQUE)'],700)
tr=node(1750,y+520,'TrustParty [NEW]',['PartyID (PK, FK -> Party)'],['TrustName'],700)
# subtype links omit dot and specify 1:1 via notes; blackdots would imply1:N
for bx in [390,2100]:
 S.append(f'<polyline points="1250,{y+324} 1250,{y+430} {bx},{y+430} {bx},{y+520}" fill="none" stroke="#000000" stroke-width="2"/>')
note(40,y+820,['Each Party has exactly ONE matching subtype: total and disjoint. Each subtype row belongs to exactly one Party.',
'PERSON maps to one existing Customer (at most one PersonParty per Customer); TRUST has a name without a fake birth date.',
'Owner and payer are contract roles. A trust can pay while Daddy Warbucks owns the policy. Original Customer keys remain.'])
b0=node(40,y+1060,'Account_BillingAccount [reference]',['K_ABA'],[],700)
bs=node(1050,y+1060,'AccountBillingScope [NEW]',['K_ABA (FK)','BillingLineOfBusiness (FK)','EmployeeCategory'],['EndDate'],1050)
edge(b0,bs)
note(40,y+1400,['BillingLineOfBusiness -> Product-h.LineOfBusiness; EmployeeCategory = ALL / SALARIED / HOURLY (design assumption).',
'Use explicit scopes for FSA / life / A&H and salaried/hourly billing; do NOT reinterpret DepartmentCode silently.',
'Scope period = [K_ABA.StartDate, EndDate), NULL ongoing. No competing ALL/specific or multiple active destinations without a split.'])

#06inheritance
x,y=2620,3830;panel(x,y,'06','PROPOSED AMENDMENT — COMMISSION ENTITLEMENTS','Original sale / commission attribution stays intact; dated entitlement records identify the recipients.')
a=node(x+40,y+230,'Associate-h [origin]',['K_Associate'],['Historical origin is retained'],600)
j=node(x+900,y+230,'CommissionEntitlement [NEW]',['Origin*: K_Associate (FK)','Recipient*: K_Customer (FK)','StartDate'],['EndDate, Share'],700)
c=node(x+1900,y+230,'Customer [recipient]',['K_Customer'],['Actual recipient identity'],600)
edge(a,j);edge(c,j,ap='l',bp='r')
note(x+40,y+660,['One associate may have multiple recipients; one recipient may inherit from multiple associates.',
'Walt -> wife and son; Dave -> the same son. Each origin-recipient pair is identified separately.',
'0 < Share <= 1; active shares per origin <= 1. If fully assigned, sum = 1 (explicit design assumption).',
'Intervals are [StartDate, EndDate), with NULL EndDate ongoing; no overlapping duplicate origin-recipient periods.',
'Entitlement applies to commissions payable to the origin during the period; policy-specific scope would need another relation.',
'No invented percentages or dates are attributed to the teacher. No cascade deletion of origin, recipient or past allocations.'])
note(x+40,y+1060,['SOURCE / AMENDMENT BOUNDARY',
'Preserve all untouched source entities and fields using the complete source board and dictionary.',
'These six panels add explicit case-level interpretation, expanded compressed joins and necessary amendments.',
'They are NOT a claim that every unchanged blueprint attribute fits in the case overview.',
'All repeated entity names reference the same entity; key aliases below are column sets, never surrogate identifiers.'])

# Fullkeylegend
Y=5500;text(40,Y,'COMPLETE KEY EXPANSIONS — logical shorthand only',36,True)
keys=[('K_Account','AccountName, AccountName2, LocationAddress1, LocationAddress2, LocationCity, LocationState, LocationZip, CompanyCode'),('K_Billing','BAcctName, BAcctName2, BillingAddress1, BillingAddress2, BillingCity, BillingState, BillingZip'),('K_Customer','CustLastName, CustFirstName, CustMiddleInitial, CustSuffix, CustDOB'),('K_Associate','AssocLastName, AssocFirstName, AssocMiddleInitial, AssocSuffix, AssocDOB'),('K_Admin','AdminLastName, AdminFirstName, AdminMiddleInitial, AdminSuffix, AdminAddress1, AdminAddress2, AdminCity, AdminState, AdminZip'),('K_Contract','ContractNumber, LineOfBusiness, SeriesName, PlanName'),('K_Benefit','K_Contract + RiderName'),('K_Premium','K_Contract + RiderName + PremiumCode'),('K_Manager','SitCode, CompanyCode, WritingNumber, Level, IssueDate'),('K_Geo','TerritoryName, StateOperationName, StateOperationDivisionName, RegionName, DistrictName, StateCode, StartDate'),('K_License','LicenseState, LicenseNumber, AgencyID, LineOfBusiness'),('K_ABA','K_Account + K_Billing + RelationshipType + StartDate')]
for i,(k,v) in enumerate(keys):text(50,Y+70+i*54,k+' = '+v,24)
text(40,Y+790,'Role-prefixed references import EVERY component. Shared columns are stored once; two different roles require distinct column names.',24)
text(40,Y+835,'AccountRelation master fields: MasterAcctName / MasterAcctName2 / MasterAcctAddress1 / MasterAcctAddress2 / MasterAcctCity / MasterAcctState / MasterAcctZip / MasterCompanyCode.',23)
text(40,Y+880,'ContractingPartyRole and AssociateRole keep source Role identifiers. A lookup FK below the key separator is non-identifying.',24)
text(40,Y+930,'Parent and child minimum participation follows explicit report constraints, not the black-dot symbol alone.',24)
S.append('</svg>');(P/'diagram.svg').write_text('\n'.join(S),encoding='utf8')
(P/'key_aliases.json').write_text(json.dumps(dict(keys),indent=2),encoding='utf8')
print(P)