"""Generate a proposed logical ER document, not a database migration."""
from pathlib import Path
from html import escape
import json, math
BASE=Path(__file__).resolve().parent
W=1480
panels=[]
def ent(id,title,x,y,fields,reference=False):
    return dict(id=id,title=title,x=x,y=y,w=320,h=max(164,58+len(fields)*25),fields=fields,reference=reference)
def edge(a,b,points,label,one='1'):
    return dict(a=a,b=b,points=points,label=label,one=one)
panels.append(dict(id='organization',title='01  工作线、任务与模块',height=740,note='已确认：工作线与任务多对多；任务与模块多对多。下面用关联实体表达，不复制任务身份。',entities=[
 ent('line','工作线 Workline',40,145,['PK workline_id','名称 / 共同目标','状态 / 目标依据']),
 ent('task','任务 Task',580,145,['PK task_id','稳定可读编号 / 标题','范围依据 / 当前状态']),
 ent('module','模块 Module',1120,145,['PK module_id','名称 / State 引用','英文简称 / 中文简称']),
 ent('line_task','工作线—任务关联',310,445,['PK membership_id','FK workline_id','FK task_id','关联用途：推进 / 后续维护']),
 ent('task_module','任务—模块关联',850,445,['PK task_module_id','FK task_id','FK module_id','角色：主要 / 附加'])],relations=[
 edge('line','line_task',[(200,309),(200,391),(365,391),(365,445)],'关联任务'),
 edge('task','line_task',[(670,309),(670,358),(565,358),(565,445)],'服务工作线'),
 edge('task','task_module',[(820,309),(820,358),(925,358),(925,445)],'涉及模块'),
 edge('module','task_module',[(1280,309),(1280,391),(1110,391),(1110,445)],'被任务涉及')],rules=['关联用途不是执行权限。结束后的工作线可关联补丁维护，不重新打开旧目标。','主要模块约束、关联有效期及历史迁移方式仍待正式设计；短标签不替代稳定身份。']))
panels.append(dict(id='planning',title='02  工作线有目标，计划记录怎样安排',height=740,note='本区为修订建议：计划保留稳定身份；版本记录与工作包放在计划内部，不预设独立表或独立生命周期。',entities=[
 ent('line','工作线〔同一实体引用〕',40,190,['PK workline_id','整体想做好什么','不因计划修订更换身份'],True),
 ent('plan','计划 Plan',580,145,['PK plan_id','名称 / 权威文档引用','适用修订 / 批准依据','版本记录〔内部结构〕','修订号 / 安排变化 / 依据','工作包〔内部结构〕','分块名称 / 范围 / 前置条件','实际任务引用及覆盖范围']),
 ent('task','任务〔同一实体引用〕',1120,190,['PK task_id','实际执行、返工与交付','工作包不自动等于一个任务'],True)],relations=[
 edge('line','plan',[(360,270),(580,270)],'安排目标范围','many'),
 edge('plan','task',[(900,315),(1120,315)],'引用实际任务','many')],rules=['建议：一份计划可协调多条工作线；一个任务可被不同计划范围引用。关联记录与最小基数仍待确认。','版本变化不是新任务，也不等于预览轮次。未派发工作包可暂时没有任务引用；不要求用户另管一套工作包状态。']))
panels.append(dict(id='execution',title='03  任务与执行位置分开',height=780,note='已确认：更换会话、Worker 或工作树，不自动新建任务身份。绑定实体与可选性是拟议实现。',entities=[
 ent('task','任务 Task〔同一实体引用〕',40,145,['PK task_id','任务身份持续存在','不依附某个目录'],True),
 ent('binding','执行绑定 ExecutionBinding',580,310,['PK binding_id','FK task_id','FK session_id（可空，拟议）','FK worktree_id（可空，拟议）','角色 / 生效与结束时间']),
 ent('session','会话 Session',1120,145,['PK session_id','Harness / 平台会话引用','平台可用状态']),
 ent('worktree','工作树 Worktree',1120,475,['PK worktree_id','执行位置引用 / 代码版本','存在 / 已释放'])],relations=[
 edge('task','binding',[(360,227),(465,227),(465,363),(580,363)],'历次执行绑定'),
 edge('session','binding',[(1120,227),(1010,227),(1010,392),(900,392)],'关联会话','0..1'),
 edge('worktree','binding',[(1120,557),(1010,557),(1010,459),(900,459)],'关联工作树','0..1')],rules=['1 对多描述历次绑定记录，不表示允许多个 Agent 无约束地同时写同一任务。','目录释放不删除身份与历史绑定。执行者角色和并发写入限制需另定，不由这张图授予权限。']))
panels.append(dict(id='delivery',title='04  交付、验收与简短过程记录',height=780,note='已确认：一次验收可覆盖多项交付；只覆盖明确内容与版本。交付就绪、验收与任务闭合分别记录。',entities=[
 ent('task','任务 Task〔同一实体引用〕',40,145,['PK task_id','同一任务可多轮交付','返工不抹掉之前记录'],True),
 ent('delivery','交付 Delivery',580,145,['PK delivery_id','FK task_id','交付版本 / 安全引用','就绪状态 / 证据引用']),
 ent('acceptance','验收记录 Acceptance',1120,145,['PK acceptance_id','验收者 / 时间','明确反馈依据']),
 ent('event','过程记录 TaskEvent',40,475,['PK event_id','FK task_id','发生时间 / 事件类型','短原因 / 状态变化 / 引用']),
 ent('coverage','验收覆盖 AcceptanceScope',850,475,['PK coverage_id','FK acceptance_id','FK delivery_id','覆盖范围 / 结论'])],relations=[
 edge('task','delivery',[(360,225),(580,225)],'产生交付'),
 edge('task','event',[(200,309),(200,475)],'留下过程记录'),
 edge('delivery','coverage',[(740,309),(740,405),(940,405),(940,475)],'接受范围核对'),
 edge('acceptance','coverage',[(1280,309),(1280,390),(1110,390),(1110,475)],'覆盖具体交付')],rules=['同一交付可在多次验收中覆盖不同范围；有效结论必须绑定明确版本，不能从通知发送推断通过。','过程记录只保留必要变化与引用，不保存整段聊天。验收覆盖表的可选性和冲突规则仍是建议。']))
panels.append(dict(id='relations',title='05  任务间的关系是有类型的记录',height=710,note='已确认：问题来源、执行依赖、补丁修复对象不可混淆。下方两个 Task 框指向同一实体类型。',entities=[
 ent('source','任务 Task〔来源端角色〕',40,175,['PK task_id','同一稳定任务身份','不是额外创建一份任务'],True),
 ent('relation','任务关系 TaskRelation',580,165,['PK relation_id','FK source_task_id','FK target_task_id','类型 / 阶段条件 / 依据','FK delivery_id（可空，拟议）']),
 ent('target','任务 Task〔目标端角色〕',1120,175,['PK task_id','同一稳定任务身份','不由布局推断关系'],True),
 ent('delivery','交付 Delivery〔同一实体引用〕',580,465,['PK delivery_id','交付版本 / 引用','需要时绑定具体交付'],True)],relations=[
 edge('source','relation',[(360,239),(580,239)],'作为来源端'),
 edge('target','relation',[(1120,290),(900,290)],'作为目标端'),
 edge('delivery','relation',[(740,465),(740,348)],'引用所需交付','0..1')],rules=['关系表的 source / target 是角色，不统一等于“谁必须等待谁”；每种关系必须明确方向语义。','依赖环、自关联、部分受阻与交付失效的规则另行约定；ER 图不代替执行状态机。']))

def text(lines,x,y,value,size=15,color='#111827',**attrs):
    attr=' '.join(f'{k.replace("_","-")}="{escape(str(v),quote=True)}"' for k,v in attrs.items())
    lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attr}>{escape(value)}</text>')
def marker(lines,p,nextp,kind):
    dx=nextp[0]-p[0];dy=nextp[1]-p[1];length=math.hypot(dx,dy);ux,uy=dx/length,dy/length;vx,vy=-uy,ux
    def at(d,v=0):return(p[0]+ux*d+vx*v,p[1]+uy*d+vy*v)
    def seg(a,b):lines.append(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" fill="none" stroke="#475569" stroke-width="1.7"/>')
    if kind=='many':
        for offset in[-7,0,7]:seg(at(16),at(0,offset))
        cx,cy=at(27);lines.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="white" stroke="#475569" stroke-width="1.5"/>')
    else:
        seg(at(10,-7),at(10,7))
        if kind=='1':seg(at(17,-7),at(17,7))
        else:
            cx,cy=at(23);lines.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="white" stroke="#475569" stroke-width="1.5"/>')
def render(p):
    lines=[];lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{p["height"]}" viewBox="0 0 {W} {p["height"]}" role="img" aria-label="{escape(p["title"])}">')
    lines.append('<style>text{font-family:"Microsoft YaHei","Segoe UI",sans-serif}.fk{font-style:italic}.pk{text-decoration:underline}</style>')
    lines.append(f'<rect width="{W}" height="{p["height"]}" fill="#fff"/>')
    text(lines,40,45,p['title'],25,font_weight=600);text(lines,40,78,p['note'],14,'#475569')
    for r in p['relations']:
        pts=r['points'];lines.append('<path d="'+ ' '.join(('M' if i==0 else 'L')+f'{x} {y}' for i,(x,y) in enumerate(pts))+'" fill="none" stroke="#64748b" stroke-width="1.6" stroke-dasharray="6 4"/>')
        marker(lines,pts[0],pts[1],r['one']);marker(lines,pts[-1],pts[-2],'many')
        # Multiplicity text is intentionally redundant with crow-foot symbols.
        for pnt,nxt,label in [(pts[0],pts[1],'0..N' if r['one']=='many' else r['one']),(pts[-1],pts[-2],'0..N')]:
            dx,dy=nxt[0]-pnt[0],nxt[1]-pnt[1]
            x=pnt[0]+(43 if dx>0 else -43 if dx<0 else 12);y=pnt[1]+(34 if dy>0 else -30 if dy<0 else -12)
            text(lines,x,y,label,13,'#475569',text_anchor='middle' if dx else 'start')
        segs=list(zip(pts,pts[1:]));a,b=max(segs,key=lambda ab:math.dist(*ab));mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        if p['id']=='execution' and r['a']=='worktree':text(lines,1023,510,r['label'],13,'#475569')
        elif a[1]==b[1]:text(lines,mx,my-12,r['label'],13,'#475569',text_anchor='middle')
        else:text(lines,mx+13,my,r['label'],13,'#475569')
    for e in p['entities']:
        x,y,w,h=e['x'],e['y'],e['w'],e['h'];tint='#f0fdf4' if '关联' in e['title'] or '映射' in e['title'] or '覆盖' in e['title'] else '#eff6ff'
        lines.append(f'<g id="{e["id"]}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="white" stroke="#94a3b8" stroke-width="1.5"/>')
        lines.append(f'<path d="M{x+1} {y+46}H{x+w-1}V{y+6}Q{x+w-1} {y+1} {x+w-6} {y+1}H{x+6}Q{x+1} {y+1} {x+1} {y+6}Z" fill="{tint}"/>')
        text(lines,x+16,y+29,e['title'],16,font_weight=600)
        lines.append(f'<line x1="{x}" y1="{y+46}" x2="{x+w}" y2="{y+46}" stroke="#94a3b8"/>')
        for i,field in enumerate(e['fields']):
            if '〔内部结构〕' in field:
                lines.append(f'<line x1="{x+12}" y1="{y+54+i*25}" x2="{x+w-12}" y2="{y+54+i*25}" stroke="#cbd5e1"/>')
            text(lines,x+16,y+72+i*25,field,14,'#155e75' if '〔内部结构〕' in field else '#334155',font_weight=600 if '〔内部结构〕' in field else 400,**{'class':'pk' if field.startswith('PK ') else 'fk' if field.startswith('FK ') else ''})
        lines.append('</g>')
    for i,rule in enumerate(p['rules']):text(lines,40,p['height']-65+i*25,rule,14,'#475569')
    lines.append('</svg>');return '\n'.join(lines)

svgs=[]
for panel in panels:
    svg=render(panel);svgs.append(svg);(BASE/('orrery-er-'+panel['id']+'.svg')).write_text(svg,encoding='utf-8')
nav=' '.join(f'<a href="#{p["id"]}">{p["title"][4:]}</a>' for p in panels)
body='\n'.join(f'<section id="{p["id"]}">{svg}</section>' for p,svg in zip(panels,svgs))
html='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Orrery 拟议逻辑 ER 图</title><style>body{margin:0;background:#eef2f6;color:#17212d;font:16px/1.7 "Microsoft YaHei","Segoe UI",sans-serif}header{background:white;padding:26px 36px;border-bottom:1px solid #cbd5e1}h1{margin:0;font-size:28px}p{margin:7px 0;color:#475569}nav{display:flex;gap:18px;flex-wrap:wrap}a{color:#155e75}main{max-width:1520px;margin:auto;padding:20px}section{background:white;border:1px solid #cbd5e1;margin:22px 0;overflow:auto;border-radius:8px;scroll-margin-top:20px}svg{display:block;width:100%;min-width:1150px;height:auto}.notice{border-left:3px solid #d97706;padding-left:12px}.legend{font-size:14px}details{margin-top:14px}summary{cursor:pointer}footer{padding:20px 36px}@media(max-width:700px){header{padding:20px}main{padding:10px}svg{min-width:1200px}}</style></head><body><header><h1>Orrery · 拟议逻辑 ER 图</h1><p class="notice">讨论稿，不是当前数据库结构或已批准迁移。实体字段、关联表和最小基数均为建议；已确认的行为边界写在每区顶部。</p><p class="legend">PK＝主键（下划线）　FK＝外键　||＝恰好一个　○＋乌鸦脚＝零到多个　○|＝零或一个。虚线为非标识关联：外键未纳入独立主键，不代表不确定。</p><nav>'''+nav+'''</nav><details><summary>如何阅读这张完整图</summary><p>五个分区是一套模型的不同阅读区域。重复的 Task / Delivery 框都是同一个实体的引用，不是五套任务表。多对多通过关联实体拆为两条一对多。</p><p>工作线与模块是不同组织维度；任务编号、模块短标签与稳定 ID 分开。状态是对象属性，暂未在这里规定完整枚举。Program / Phase / Series 与新概念的迁移映射尚待确认。</p><p>候选表结构不自动决定唯一写入者、当前模块必填门、验收批准权限、工作线结束语义或删除策略。关联与可见性不产生执行权限。</p></details></header><main>'''+body+'''</main><footer>概念确认后，再补数据库约束、事件状态机与现有实现映射；本文件无脚本、无网络请求，可单文件分享。</footer></body></html>'''
html=html.replace('多对多通过关联实体拆为两条一对多。','第一、第四区把多对多展开为关联实体；第二区暂用多对多概念线表示计划引用，未决定独立关联表。')
html=html.replace('虚线为非标识关联：外键未纳入独立主键，不代表不确定。','虚线为非标识关联；第二区为概念引用。是否待定以文字标注为准，不靠虚实线猜测。')
(BASE/'orrery-logical-er.html').write_text(html,encoding='utf-8')
(BASE/'orrery-logical-er-model.json').write_text(json.dumps(panels,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'panels':len(panels),'entity_boxes':sum(len(p['entities']) for p in panels),'output':str(BASE/'orrery-logical-er.html')},ensure_ascii=False))
