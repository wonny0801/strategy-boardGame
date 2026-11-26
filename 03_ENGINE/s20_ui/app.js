"use strict";
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=String(text);if(cls)n.className=cls;return n};
const button=(text,fn,disabled=false)=>{const b=el("button",text);b.disabled=disabled;b.addEventListener("click",fn);return b};
const tabs=["게임판","거래소","군사","기술","정치","산업","국가 정보","행동 기록","규칙 도움말","설정"];
const names={ECON:"경제",POL:"정치",MIL:"군사",TECH:"기술",REINFORCE:"증원",NU:"궁극기"};
const colors=["#e5b258","#7bc89a","#e37c7c","#79a8e5"];
const actionNames={"ECON-H-CASH":"긴급 재정","ECON-H-PROD":"대규모 생산","ECON-U-CASH":"재정 확보","ECON-U-DISC":"무역 할인","ECON-M-PROD":"생산 투자","ECON-M-DISC":"소규모 무역","ECON-F":"기본 재정","ECON-GROWTH":"경제 성장","ECON-MARKET-TAKEOVER":"거래소 인수","POL-H":"대규모 민생 지원","POL-U":"민생 지원","POL-M-FIX":"정치 영향력 I","POL-M-SCALE":"정치 영향력 II","POL-F":"기본 지지율","POL-SPECIAL":"정치 업적","MIL-H-S":"군사 보정 강화","MIL-U-O":"원유 확보","MIL-M-B1":"군비 증강 I","MIL-M-B2":"군비 증강 II","MIL-F":"기본 군비","MIL-VICTORY":"군사 즉시 승리","TECH-H":"집중 연구","TECH-U":"연구 지원","TECH-M1":"연구 I","TECH-M2":"연구 II","TECH-F":"기본 연구","TECH-INNOV":"기술 혁신","REINFORCE-A":"증원 A","REINFORCE-B":"증원 B","NU-01":"국가 궁극기 I","NU-02":"국가 궁극기 II","NU-03":"국가 궁극기 I","NU-04":"국가 궁극기 II","NU-05":"국가 궁극기 I","NU-06":"국가 궁극기 II","NU-07":"국가 궁극기 I","NU-08":"국가 궁극기 II"};
const specialIds=new Set(["ECON-GROWTH","ECON-MARKET-TAKEOVER","POL-SPECIAL","TECH-INNOV","MIL-VICTORY"]);
const labels={VP:"★ VP",G:"● 골드",O:"◆ 원유",P:"♥ 지지율",B:"기본 군사",M:"⚔ 군사",R:"연구",Q:"생산 Q",workers:"일꾼",temp:"임시",objective:"선택 목표",used:"궁극기 사용",claimed:"보유 기술",rate:"생산 효율",I:"영향력",final_breakdown:"최종 점수"};
const fmt=x=>x==null?"미확인":typeof x==="object"?JSON.stringify(x):String(x);
const actionName=id=>actionNames[id]||id;
const isPlace=o=>typeof o==="string"&&o.startsWith("place ");
const placeId=o=>isPlace(o)?o.split(" ")[1]:null;
const choiceLabel=o=>{if(typeof o!=="string")return String(o);if(isPlace(o))return actionName(placeId(o))+" · "+placeId(o);
 const setup=view?.setup_catalog||{};
 if(/^N0[1-4]$/.test(o)&&setup.nations?.[o])return o+" · "+setup.nations[o].ability+" · 고정 목표 "+setup.nations[o].fixed_goal;
 if(/^NO-0[1-8]$/.test(o)&&setup.objectives?.[o]){
  const g=setup.objectives[o];
  return o+" · "+g.description+" · 달성시 "+g.final_vp+"VP · 기본 시작 "+g.initial_base_vp+"VP + 드래프트 순위 보정";
 }if(o.startsWith("purchase oil"))return "원유 구매 · "+o;if(o.startsWith("approve "))return "업적 승인 · "+o;if(o==="finish action")return "행동 종료";if(o==="continue action")return "계속 진행";return o};
let selectedNation=null;
let view=null,busy=false,tab="게임판",last="",detailNation=null,boardGroup="경제",choicePage=0;
const PAGE_SIZE=8;
const catalog=()=>view?.state?.public_catalog||{};
const choice=()=>view?.choice;
const livePlacementIndexes=()=>new Map((choice()?.controller==="AI"?[]:choice()?.options||[]).map((o,i)=>[placeId(o),i]).filter(([a])=>a));
function appendRows(node,entries){for(const [k,v] of entries){const p=el("p");p.append(el("strong",k+" : "),el("span",fmt(v)));node.append(p)}return node}
function section(parent,title,entries){const area=el("section",undefined,"detail-section");area.append(el("h3",title));appendRows(area,entries);parent.append(area);return area}
function detail(n){
 detailNation=n;const s=view.state,p=s.players[n],m=catalog().nations?.[n]||{};
 const d=$("detail-content");d.replaceChildren(el("h2",n+" 공개 정보"));
 section(d,"국가 특성 및 공개 목표",[
  ["고유 능력",m.ability||"현재 공개 자료에서 확인 불가"],
  ["고정 목표",m.fixed_goal?.description||"미확인"],
  ["고정 목표 현재 수치",m.fixed_goal?fmt(m.fixed_goal.current)+" / "+fmt(m.fixed_goal.target):"미확인"],
  ["선택 목표",m.optional_goal?.id||p.objective||"미확인"],
  ["선택 목표 조건",m.optional_goal?.description||"미확인"],
  ["선택 목표 진행",m.optional_goal?fmt(m.optional_goal.current)+" / "+fmt(m.optional_goal.target):"미확인"],
  ["목표 확정 판정","6R 최종 정산 시 엔진에서 수행"]]);
 section(d,"궁극기 (국가당 2종)",(m.ultimates||[]).map(u=>[u.id+" · "+u.effect,(u.used?"사용 완료":"미사용")+" · "+u.condition]));
 section(d,"보유 기술",[
  ...(m.technology||[]).map(t=>[t.id+" (단계 "+t.tier+")",t.effect.target+" +"+t.effect.amount]),
  ["TX-01 독점 기술",m.tx01_owned?"보유 · "+n:"미보유 · 소유국 "+(catalog().tx01?.owner||"없음")],
  ["TX-01 최종 VP",catalog().tx01?.vp_effect||"6R 정상 종료 시 R × 20% 내림 정수 VP"]
 ]);
 section(d,"자원·생산력·정치",[
  ["골드",p.G],["원유",p.O],["생산력 Q",p.Q],["골드 지급 효율",p.rate],["연구력",p.R],
  ["지지율",p.P],["정치 패널티",m.approval_status||"미확인"],["정치 영향력",s.influence?.[n]],
  ["기본 일꾼",p.workers],["임시 일꾼",p.temp],["산업 단계",s.industry_levels?.[n]]]);
 section(d,"군사·원유 유지비",[
  ["기본 군사력 B",p.B],["유효 군사력 M",p.M],
  ["군사 보정",m.military_modifiers?.map(t=>t.name+" "+t.value).join(" / ")||"미확인"],
  ["원유 유지비",s.upkeep?.[n]],["원유 구매 단가",s.oil_prices?.[n]]]);
 section(d,"점수 원천",[
   ["초기 VP",m.initial_vp??p.initial_vp??"미확인"],
   ["공개 이후 VP 변동 합계",m.vp_event_sum??"미확인"],
   ["현재 VP",p.VP],
   ["원장 합산 일치",m.vp_reconciled===true?"일치":m.vp_reconciled===false?"불일치 — 감사 필요":"미확인"],
   ["최종 정산 세부 원장",Object.keys(m.vp_breakdown||{}).length?fmt(m.vp_breakdown):"최종 정산 전"],
   ["공개 이벤트별 VP 변동",(m.public_vp_events||[]).length?m.public_vp_events.map(e=>"#"+e.step+" "+e.action+" "+(e.delta>0?"+":"")+e.delta).join(" / "):"현재 기록된 VP 변동 없음"]
 ]);
 if(!$("detail").open)$("detail").showModal();
}
$("close-detail").addEventListener("click",()=>{$("detail").close();detailNation=null});
$("detail").addEventListener("close",()=>{detailNation=null});
async function post(path,data){
 if(busy||!view)return;busy=true;render();
 try{
  const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-Session-Token":view.token},body:JSON.stringify(data)});
  $("transport-notice").textContent=r.ok?"입력 접수 — 엔진 결과 확인 중":"요청 거절: "+r.status;
 }catch(e){$("transport-notice").textContent="서버 연결 오류";}
 finally{await refresh();busy=false;render();if(view.choice?.id!==data.id||view.status!=="running")$("transport-notice").textContent="";}
}
function choose(id,index){
 const c=view.choice;
 if(!busy&&c?.id===id&&c.controller!=="AI")post("/api/choice",{id,index,revision:c.revision,generation:c.generation});
}
function choiceButton(o,i,c){const b=button(choiceLabel(o),()=>choose(c.id,i),busy);b.dataset.optionIndex=String(i);b.dataset.promptId=c.id;return b}
function renderChoices(){
 const c=view.choice,choices=$("choices");choices.dataset.promptId=c?.id||"";
 const prompt=$("prompt");
 if(c?.controller==="AI"){
  prompt.textContent=c.actor+" · AI 선택 중";
  choices.replaceChildren();
  return;
 }
 if(c){
  prompt.replaceChildren(el("span",c.caption)," · "+(c.actor||"공통/미지정")+" · "+(c.actor_source||"원본 prompt"));
 }else{
  prompt.textContent=view.status==="blocked"?(view.match?.mode!=="MANUAL"?"AI 대전 중단 · 운영자 기록을 확인하세요":"세션 중단 — 서버 로그 확인"):view.status==="aborted"?"게임을 안전하게 중단했습니다":view.status==="ended"?"게임 종료 "+view.state.ended:"선택 대기";
 }
 const cap=c?.caption||"";
 const specialized=(tab==="기술"&&cap.includes("technology tier"))||
  (tab==="정치"&&(cap.includes("vote on")||cap.includes("influence votes")||cap.includes("additional votes")))||
  (tab==="산업"&&(cap.includes("industry decision")||cap.includes("industry oil buy")))||
  false;
 const list=(c?.options||[]).map((o,i)=>({o,i})).filter(({o})=>!specialized&&(tab!=="게임판"||!isPlace(o)||!view.state.board?.some(a=>a.id===placeId(o))));
 const pageCount=Math.max(1,Math.ceil(list.length/PAGE_SIZE));choicePage=Math.min(choicePage,pageCount-1);
 const visible=list.slice(choicePage*PAGE_SIZE,(choicePage+1)*PAGE_SIZE);
 choices.replaceChildren(...visible.map(({o,i})=>choiceButton(o,i,c)));
 if(pageCount>1){const pager=el("div",undefined,"choice-page");
  pager.append(button("이전",()=>{choicePage--;renderChoices()},choicePage===0),el("span",(choicePage+1)+" / "+pageCount),button("다음",()=>{choicePage++;renderChoices()},choicePage===pageCount-1));
  choices.append(pager);
 }
 if(!specialized&&tab==="게임판"&&list.length===0&&(c?.options||[]).some(isPlace)){
  choices.append(el("p","게임판의 활성 행동칸에서 선택하세요. 다른 메뉴에서는 공통 선택을 사용할 수 있습니다."));
 }
}

/* S20-UI-3: decisions are derived exclusively from the live engine prompt. */
function decisionCards(parent, heading, predicate, describe) {
 const c=choice(), opts=c?.controller==="AI"?[]:c?.options||[];
 const matches=opts.map((option,index)=>({option,index})).filter(({option})=>predicate(option,c));
 if(!matches.length)return false;
 const region=el("section",undefined,"specialized-decisions");
 region.append(el("h3",heading+" · "+(c.actor||"결정권자 확인 중")));
 region.append(el("p","현재 엔진 prompt의 선택지만 표시합니다. 클릭 시 동일한 원본 option index를 제출합니다."));
 const cards=el("div",undefined,"specialized-grid");
 for(const {option,index} of matches){
  const info=describe(option,index,c);
  const b=button(info.title,()=>choose(c.id,index),busy);
  b.className="specialized-card";
  b.dataset.promptId=c.id;
  b.dataset.optionIndex=String(index);
  b.append(el("small",info.detail||String(option)));
  cards.append(b);
 }
 region.append(cards);parent.append(region);return true;
}
function setupDecisions(parent){
 const c=choice();if(!c||c.controller==="AI")return;
 const caption=c.caption||"",setup=view.setup_catalog||{};
 let title=null,values=[];
 if(caption.includes("Draft next nation")){
  title="국가 선택";values=["N01","N02","N03","N04"].map(id=>{
   const info=setup.nations?.[id]||{};
   return {id,description:(info.ability||"고유 특성 미확인")+" · 고정 목표 "+(info.fixed_goal||"미확인")+
    " · 달성 시 "+(info.fixed_goal_vp??"미확인")+"VP"};
  });
 }else if(caption.includes("public objective")){
  title="공개 추가 목표";values=Object.entries(setup.objectives||{}).map(([id,info])=>({
   id,description:info.description+" · 최종 달성 "+info.final_vp+"VP · 시작 기본 "+info.initial_base_vp+"VP + 국가 선택 순서 보정"
  }));
 }else if(caption.includes("choose unclaimed action number")){
  title="행동 순서";values=[1,2,3,4].map(id=>({id,description:"선택된 번호는 해당 라운드에서 다시 사용할 수 없습니다."}));
 }
 if(!title)return;
 parent.append(el("p","로컬 공유 화면 · 4인 고정 · 6라운드 · 서버 재시작 복구 미지원 · "+(setup.match?.profile||"E25A/E26I 시험용 / P10I 임시")));
 const region=el("section",undefined,"specialized-decisions");
 region.append(el("h3",title+" · "+(c.actor||"준비 단계")));
 region.append(el("p","현재 엔진이 제공한 선택 가능 카드를 클릭하십시오. 선택 불가 카드는 비활성화됩니다."));
 const grid=el("div",undefined,"specialized-grid");
 const options=new Map(c.options.map((option,index)=>[String(option),index]));
 for(const entry of values){
  const allowed=options.has(String(entry.id));
  const index=options.get(String(entry.id));
  const item=button("",()=>choose(c.id,index),busy||!allowed);
  item.className="setup-card";
  item.dataset.promptId=c.id;
  if(allowed)item.dataset.optionIndex=String(index);
  item.dataset.available=String(allowed);
  item.append(el("strong",String(entry.id)+(allowed?" · 선택 가능":" · 현재 선택 불가")));
  item.append(el("small",entry.description));
  grid.append(item);
 }
 region.append(grid);parent.append(region);
}
function technologyDecisions(parent){
 const c=choice();if(c?.controller==="AI"||!c?.caption?.includes("technology tier"))return;
 const m=c.caption.match(/tier (\d+)/), tier=Number(m?.[1]||0);
 const cards=(catalog().technology_tiers||[]).find(t=>t.tier===tier)?.cards||[];
 decisionCards(parent,"기술 "+tier+"단계 실제 선택",()=>true,o=>{
  const id=String(o).split(" ")[0], card=cards.find(x=>x.id===id);
  return {title:id+" · "+(card?.owner?"선점 "+card.owner:"선택 가능"),
   detail:card?("연구력 기준 "+(catalog().technology_tiers||[]).find(t=>t.tier===tier)?.threshold+" · "+card.target+" +"+card.amount):String(o)};
 });
}
function politicalDecisions(parent){
 const c=choice();if(!c||c.controller==="AI")return;
 const cap=c.caption||"";
 if(cap.includes("vote on")){
  decisionCards(parent,"정치 투표",o=>o==="FOR"||o==="AGAINST",o=>({title:o==="FOR"?"찬성 FOR":"반대 AGAINST",detail:"투표 결과는 엔진이 확정하며 미공개 중간 집계는 표시하지 않습니다."}));
 }else if(cap.includes("influence votes")||cap.includes("additional votes")){
  decisionCards(parent,cap.includes("additional")?"골드 추가 투표 비용 선택":"영향력 사용량 선택",()=>true,o=>({title:String(o)+"표",detail:cap.includes("additional")?"표당 50G · 실제 선택 가능 수량":"엔진이 허용한 영향력 수량"}));
 }
}
function industryDecisions(parent){
 const c=choice(), cap=c?.caption||"";
 if(cap.includes("industry decision")){
  decisionCards(parent,"산업 발전 결정",o=>["develop","purchase oil","pass"].includes(o),o=>({
   title:{"develop":"산업 발전","purchase oil":"원유 구매","pass":"산업 패스"}[o],
   detail:o==="develop"?"현재 조건으로 엔진이 허용한 발전":"선택한 작업만 엔진에 제출합니다. 기존 원자적 구매는 취소하지 않습니다."
  }));
 }else if(cap.includes("industry oil buy")){
  decisionCards(parent,"산업 원유 구매 수량",()=>true,o=>({title:String(o)+"개 구매",detail:"엔진 원본 구매 수량 선택"}));
 }
}



function settlementValue(v){
 if(v===null)return "null";
 if(Array.isArray(v))return v.map(settlementValue).join(" / ");
 if(typeof v==="object")return Object.entries(v).map(([k,x])=>k+": "+settlementValue(x)).join(" / ");
 return String(v);
}
const settlementAtom=(a,separator)=>a.map(settlementValue).join(separator);
function renderSettlements(parent){
 const rounds=view.state?.round_settlements||[];
 if(!rounds.length){parent.append(el("p","아직 엔진 ROUND_END 정산 기록이 없습니다."));return;}
 const wrap=el("section",undefined,"settlements");
 wrap.append(el("h3","완료된 라운드 정산 · 엔진 이벤트 기준"));
 for(const [position,r] of rounds.entries()){
  const details=el("details",undefined,"settlement-entry");
  if(position===rounds.length-1)details.open=true;
  details.append(el("summary",r.round+"라운드 · 정산 이벤트 #"+r.step+" · 안건 "+(r.agenda_result||"없음")));
  section(details,"거래소 수수료",[["U 정산 직전",r.U_before],["U 정산 직후",r.U_after],["해당 라운드 실제 생성",(r.U_created_events||[]).reduce((sum,e)=>sum+e.amount,0)]]);
  if(r.U_created_events?.length)section(details,"원유 구매 수수료 생성 근거",r.U_created_events.map(e=>["이벤트 #"+e.step+" · "+e.nation,"U +"+e.amount]));
  if(r.temp_expire_events?.length)section(details,"정산 직전 임시 일꾼 소멸 원장",r.temp_expire_events.map(e=>["이벤트 #"+e.step+" · "+e.nation,"임시 일꾼 -"+e.amount]));
  for(const [n,p] of Object.entries(r.nations||{})){
   section(details,n+" · 정산 후 변화",[
    ["골드 변화",p.gold_change],["원유 변화",p.oil_change],
    ["기본 군사력 변화",p.base_military_change],
    ["지지율 변화",p.approval_change],["VP 변화",p.vp_change],
    ["다음 생산 골드 효율",p.next_gold_rate],["정산 시 임시 일꾼 소멸",p.temp_workers_expired],["영향력 변화",p.influence_change]
   ]);
  }
  if(r.atoms?.length)section(details,"정산 원자 기록",r.atoms.map((a,i)=>["#"+(i+1),settlementAtom(a," · ")]));
  if(r.industry?.length)section(details,"당 라운드 산업 결과",r.industry.map((e,i)=>[e.nation+" · "+e.action+" #"+(i+1),e.effects?.map(x=>settlementAtom(x,":")).join(" / ")||"패스"]));
  wrap.append(details);
 }
 parent.append(wrap);
}

function terminalResult(parent){
 const state=view.state||{}, record=view.record_status||{};
 const end=state.ended||null, heading=end==="NORMAL"?"정상 6라운드 경기 종료":end==="MILITARY"?"군사 즉시 종료":view.status==="aborted"?"운영자 중단":view.status==="blocked"?"운영 장애":"종료 상태 확인";
 section(parent,heading,[
  ["종료 유형",end||view.status],
  ["종료 라운드",state.round],
  ["군사 승리 국가",end==="MILITARY"?(state.terminal_outcome?.winner||"엔진 결과 미확인"):"해당 없음"],
  ["정상 경기 공식 승자",end==="NORMAL"?(state.terminal_outcome?.winner||"판정 자료 부족"):"해당 없음"],
  ["정상 경기 판정 규칙",end==="NORMAL"?(state.terminal_outcome?.rule_id||"미확인"):"해당 없음"],
  ["종료 원장 이벤트",state.terminal_outcome?.source_event_step??"미확인"],
  ["마지막 공개 경기 단계",state.phase],
  ["운영 기록 ID",record.id||"확인 불가"],
  ["JSON 기록 저장",record.saved?"성공":record.save_failed?"실패 · 운영자 확인":"저장 미확인"],
  ["판정 권위","엔진이 제공한 결과만 표시하며 UI에서 승자를 계산하지 않음"]
 ]);
 renderSettlements(parent);
 if(end==="NORMAL"){
  const outcome=state.terminal_outcome||{};
  const valid=outcome.status==="CONFIRMED"&&outcome.ranking?.length===4;
  const nations=valid?outcome.ranking.map(x=>[x.nation,state.players[x.nation],x]):Object.entries(state.players||{}).map(([n,p])=>[n,p,null]);
  parent.append(el("p",valid?"공식 승자 "+outcome.winner+" · DEC-057":"공식 정상 승자 판정 불가 · "+(outcome.reason||"권위 자료 부족")));
  for(const [n,p,result] of nations){
   const m=catalog().nations?.[n]||{};
   section(parent,(result?result.rank+"위 · ":"")+n+" · 최종 VP "+p.VP,[
    ["초기 VP",result?.initial_vp??m.initial_vp??p.initial_vp],
    ["6R 행동 번호",result?.action_order??"권위 부족"],
    ["공개 점수 변화",m.vp_event_sum],
    ["점수 원장 대조",m.vp_reconciled?"일치":"미확인 또는 불일치"],
    ["최종 목표/정치/TX-01 세부 점수",Object.keys(m.vp_breakdown||{}).length?m.vp_breakdown:"엔진이 세부 항목을 제공하지 않음"]
   ]);
  }
  parent.append(el("p",valid?"공식 순위: 최종 VP 높은 순 → 초기 VP 낮은 순 → 6R 행동 번호 큰 순":"판정 불가 상태에서는 비공식 순위를 부여하지 않습니다."));
 }else if(end==="MILITARY"){
  const winner=state.terminal_outcome?.winner;
  const stats=state.players?.[winner];
  if(stats)section(parent,"군사 즉시 승리 · "+winner,[
   ["엔진 종료 이벤트","MILITARY_AUTO_END · step "+state.terminal_outcome.source_event_step],
   ["유효 군사력 M",stats.M],["기본 군사력 B",stats.B],
   ["종료 시 원유 O",stats.O],["승리 판정","엔진 이벤트 기록 기준"]
  ]);
  else parent.append(el("p","실제 엔진의 군사 승리 국가를 확인할 수 없어 미확인 상태로 표시합니다."));
  parent.append(el("p","MILITARY 종료에서는 정상 6라운드 최종 정산을 추가하지 않습니다."));
 }
}

function board(){
 const s=view.state,c=view.choice,available=livePlacementIndexes();
 const switcher=el("div",undefined,"board-categories");
 Object.values(names).forEach(title=>{const b=button(title,()=>{boardGroup=title;render()});b.className=boardGroup===title?"active":"";switcher.append(b)});
 $("board").append(switcher);
 const holder=el("div");holder.id="board-groups";$("board").append(holder);renderBoard();
}
function renderBoard(){
 const s=view.state,c=view.choice,available=livePlacementIndexes(),holder=$("board-groups");
 if(!holder)return;holder.replaceChildren();
 const groupKey=Object.keys(names).find(k=>names[k]===boardGroup)||"ECON";
 const all=(s.board||[]).filter(a=>a.id.startsWith(groupKey+"-"));
 const tiles=el("div",undefined,"tiles board-tiles");
 for(const a of all){
  const idx=available.get(a.id),owner=s.occupied?.[a.id],closed=s.closed?.includes(a.id);
  const availableNow=idx!==undefined&&!busy,locked=a.round_locked,ult=a.id.startsWith("NU-");
  const b=button(actionName(a.id)+" · "+a.id,()=>choose(c.id,idx),!availableNow);
  b.dataset.actionId=a.id;if(idx!==undefined)b.dataset.optionIndex=String(idx);if(c)b.dataset.promptId=c.id;
  b.className=closed?"closed":owner?"occupied":availableNow?"active":"unavailable";
  let state=closed?"영구 폐쇄":owner?"● "+owner+" 일꾼 점유":locked?"라운드 미개방":availableNow?"선택 가능":ult?"소유 국가·조건 또는 사용 상태 확인 필요":"현재 선택 불가";
  b.append(el("small",state),el("small",(a.unlimited?"무제한 · ":"")+(specialIds.has(a.id)?"특수 행동 · ":"")+(a.description||"상세 조건 미확인")));
  b.title=a.description||state;tiles.append(b);
 }
 holder.append(tiles);
 if(!all.length)holder.append(el("p","현재 표시 가능한 행동칸이 없습니다."));
}
function render(){
 if(!view)return;
 const s=view.state,c=view.choice;
 $("notice").textContent=view.feedback||"";$("notice").dataset.revision=String(view.revision);
 $("phase").textContent=(s.round===undefined?"게임 준비":s.round+" / 6 라운드 · "+s.phase+" · "+(s.turn||""))+" · "+view.status+" · 결정권자 "+(c?.actor||"—");
 $("tabs").replaceChildren(...tabs.map(t=>{const b=button(t,()=>{tab=t;choicePage=0;render()});if(t===tab)b.className="active";return b}));
 $("nations").replaceChildren();
 Object.entries(s.players||{}).sort(([a],[b])=>a.localeCompare(b)).forEach(([n,p],i)=>{
  const a=el("article");a.dataset.nation=n;a.style.borderColor=colors[i];a.dataset.active=String(s.turn===n);a.dataset.decider=String(c?.actor===n);a.classList.toggle("decider",c?.actor===n);
  const title=button(["◆","●","▲","■"][i]+" "+n,()=>detail(n));title.className="nation-title";
  a.append(title,el("small",(view.match?.controllers?.[n]||"HUMAN")+" · "+(s.turn===n?"현재 행동국 ":"")+(c?.actor===n?"실제 결정권자":"")));
  const stats=el("div",undefined,"stats");for(const k of ["VP","G","O","P","workers","temp","M","R"])stats.append(el("span",labels[k]+" "+fmt(p[k])));
  stats.append(el("span","산업 "+fmt(s.industry_levels?.[n])));a.append(stats);$("nations").append(a);
 });
 $("board").replaceChildren(el("h2",tab));
 if(["ended","aborted","blocked"].includes(view.status)){
  terminalResult($("board"));
  renderChoices();
  return;
 }
 if(view.status==="menu"){
  const board=$("board");
  board.append(button("새 게임 시작",()=>post("/api/start",{}),busy));
  board.append(el("p","4인 수동 플레이"),el("h3","싱글플레이 AI 대전"));
  const seats=el("div",undefined,"specialized-grid");
  for(const n of Object.keys(view.setup_catalog.nations)){
   const seat=button(n,()=>{selectedNation=n;render()},busy);
   seat.classList.toggle("active",n===selectedNation);
   seat.setAttribute("aria-pressed",String(n===selectedNation));seats.append(seat);
  }
  board.append(seats,el("p",selectedNation?"선택 국가 "+selectedNation:"조작할 국가를 선택하세요"),
   button("AI 대전 시작",()=>post("/api/start",{mode:"SINGLE_PLAYER",nation:selectedNation}),busy||!selectedNation));
 }
 else if(tab==="게임판"){
  if(view.match?.draft){
   const match=view.match;
   $("board").append(el("p","드래프트 순서 · "+match.draft.map(n=>n+" "+match.controllers[n]+
    (match.initial_vp[n]===undefined?"":" · 시작 "+match.initial_vp[n]+" VP")).join(" → ")));
  }
  setupDecisions($("board"));board();
 }

 else if(tab==="거래소"){
  const m=catalog().market_acquisition||{};
  section($("board"),"거래소 현황",[["소유국",s.market_owner||"없음"],["누적 수수료 U",s.U],["거래소 인수 조건",m.description||"정보 미제공"],["수수료 정산",m.fee_rule||"정보 미제공"],["인수 가능 상태",m.available?"현재 미인수 (예약·승인 조건은 엔진 확인)":"이미 인수됨"]]);
  for(const [n,p] of Object.entries(s.players||{}))section($("board"),n+" 구매 정보",[["골드",p.G],["원유",p.O],["현재 구매 단가",s.oil_prices?.[n]]]);
  const available=(c?.options||[]).filter(o=>typeof o==="string"&&(o.startsWith("purchase oil")||o.startsWith("approve ECON-MARKET-TAKEOVER")));
  $("board").append(el("p",available.length?"현재 선택 패널에서 구매·승인을 실행할 수 있습니다.":"현재 prompt에 구매·승인 선택이 없습니다. 해당 행동 경계에서 엔진 선택으로 제공됩니다."));
 }
 else if(tab==="군사"){
  const rank=catalog().military_rank||Object.keys(s.players||{}).sort((a,b)=>s.players[b].M-s.players[a].M);
  $("board").append(el("p",catalog().military_victory?.description||"군사 즉시 승리 판정은 엔진 권한입니다."));
  $("board").append(el("p","군사 특수칸 점유: "+fmt(s.occupied?.["MIL-VICTORY"])));
  const cards=el("div",undefined,"military-cards");$("board").append(cards);
  rank.forEach((n,i)=>{const p=s.players[n],v=catalog().military_victory?.public_checkpoints?.[n];const flag=x=>x?"공개 기준 충족":"공개 기준 미충족";
   section(cards,(i+1)+"위 · "+n,[["기본 군사력 B",p.B],["유효 군사력 M",p.M],["보정 S / C",fmt(p.S)+" / "+fmt(p.C)],["원유 유지비",s.upkeep?.[n]],["점유 여부",s.occupied?.["MIL-VICTORY"]===n?"점유":"미점유"],["4R 이후",v?flag(v.round_open):"미확인"],["군사 특수칸 예약",v?flag(v.reserved):"미확인"],["M 125 이상",v?flag(v.effective_at_least_125):"미확인"],["다른 3국 군사력 합 초과",v?flag(v.exceeds_other_three_sum):"미확인"],["원유 유지비 충족",v?flag(v.oil_upkeep_covered):"미확인"],["실제 승리","자기 행동 완료 시 엔진 판정"]])
  });
 }
 else if(tab==="기술"){
  technologyDecisions($("board"));
  for(const t of catalog().technology_tiers||[])section($("board"),"기술 단계 "+t.tier+" · 연구력 "+t.threshold,t.cards.map(a=>[a.id,a.target+" +"+a.amount+" · "+(a.owner||"미선점")]));
  const tx=catalog().tx01||{};
  section($("board"),"TX-01 · 독점 최상위 기술 (일반 단계 카드와 별개)",[
   ["소유국",tx.owner||"미소유"],
   ["획득 연구력 기준",tx.research_threshold??"미확인"],
   ["최종 연구력 비례 VP 효과",tx.vp_effect||"미확인"],
   ["정산 단계",tx.scoring_phase||"6라운드 정상 종료"],
   ["취득/보상 판정","기존 엔진의 독점 판정 및 최종 정산 적용"]
  ]);
 }
 else if(tab==="정치"){politicalDecisions($("board"));section($("board"),"정치 공개 상태",[["안건",s.agenda_card||"미공개"],["의장",s.agenda_chair||"미확정"],["시험 안건 효과",s.agenda_details?.effect||"미공개"],["승인 상태",s.agenda_details?.trial_status||"미공개"],["공개 안건 처리 결과",s.agenda_result==="FOR"?"FOR 통과":s.agenda_result==="AGAINST"?"AGAINST 부결 · 효과 없음":s.agenda_result==="TIE_VOID"?"TIE_VOID 동률 무효 · 효과 없음":"미정 · 투표 중 또는 아직 시작 전"],["영향력",s.influence||{}]]);}
 else if(tab==="산업"){
  industryDecisions($("board"));
  $("board").append(el("p","산업 단계 1~5 · E26I 시험 승인만 적용 · 실제 발전 가능 여부는 원본 엔진의 현재 선택지가 결정합니다."));
  for(const cost of catalog().industry_costs||[])$("board").append(el("article",cost.level+"단계 · 기본 "+cost.G+"G / "+cost.O+"O / "+cost.I+"I · 보상 "+cost.VP+"VP"));
  for(const [n,v] of Object.entries(s.industry_levels||{}).sort(([a],[b])=>a===c?.actor?-1:b===c?.actor?1:a.localeCompare(b))){
   const q=s.industry_previews?.[n];
   if(!q||q.completed){
    section($("board"),n+" · 현재 산업 단계 "+v,[["다음 발전",q?.completed?"5단계 완료":"현재 산업 선택 단계가 아니거나 정보 미제공"]]);
   }else{
    section($("board"),n+" · 현재 "+v+"단계 → "+q.next_level+"단계",[
     ["기본 골드",q.base_gold],["공개 안건 할인",q.agenda_discount],
     ["영향력 필요/보유",q.influence_cost+" / "+q.influence_available],
     ["골드 대체 비용",q.influence_gold_replacement],
     ["총 발전 골드 비용",q.total_gold_cost],["골드 부족량",q.gold_shortage],["원유 비용",q.oil_cost],["원유 부족량",q.oil_shortage],
     ["현재 골드/원유",q.gold_owned+" / "+q.oil_owned],
     ["발전 VP 보상",q.reward_vp],
     ["실제 합법 선택","엔진 pending prompt의 develop / purchase oil / pass 기준"]
    ]);
   }
  }
 }
 else if(tab==="국가 정보")Object.keys(s.players||{}).forEach(n=>$("board").append(button(n+" 공개 상세",()=>detail(n))));
 else if(tab==="행동 기록"){renderSettlements($("board"));const events=el("div");events.id="events";$("board").append(events)}
 else if(tab==="설정")$("board").append(el("p","로컬 공유 화면 · 1920×1080 기준 · 서버 재시작 복구 미지원"));
 else $("board").append(el("p","E25A/E26I 시험 승인, P10I 임시. 모든 행동은 엔진이 판정하며 메뉴 열람은 게임 상태를 변경하지 않습니다."));
 renderChoices();
 $("events")?.replaceChildren(...(s.events||[]).map(e=>el("div",e.step+" · "+(e.player||"공통")+" · "+e.action)));
}
async function refresh(){
 try{
  const r=await fetch("/api/state",{cache:"no-store"});if(!r.ok)throw Error();
  const next=await r.json();if(view&&next.revision<view.revision)return;
  const key=JSON.stringify(next);view=next;if(key!==last){last=key;choicePage=0;render()}else{$("notice").textContent=view.feedback||"";}
 }catch(e){$("transport-notice").textContent="서버에 연결할 수 없습니다.";}
}
refresh();setInterval(refresh,500);
