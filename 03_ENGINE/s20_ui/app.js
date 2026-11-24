"use strict";
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const names={ECON:"경제",POL:"정치",MIL:"군사",TECH:"기술",REINFORCE:"증원",NU:"궁극기"};
let view=null,busy=false,tab="게임판",last="";
const tabs=["게임판","거래소","군사","기술","정치","산업","국가 정보","행동 기록","규칙 도움말","설정"];
let detailNation=null;
const colors=["#e5b258","#7bc89a","#e37c7c","#79a8e5"];
const actionNames={"ECON-H-CASH":"긴급 재정","ECON-H-PROD":"대규모 생산","ECON-U-CASH":"재정 확보","ECON-U-DISC":"무역 할인","ECON-M-PROD":"생산 투자","ECON-M-DISC":"소규모 무역","ECON-F":"기본 재정","ECON-GROWTH":"경제 성장","ECON-MARKET-TAKEOVER":"거래소 인수","POL-H":"대규모 민생 지원","POL-U":"민생 지원","POL-M-FIX":"정치 영향력 I","POL-M-SCALE":"정치 영향력 II","POL-F":"기본 지지율","POL-SPECIAL":"정치 업적","MIL-H-S":"군사 보정 강화","MIL-U-O":"원유 확보","MIL-M-B1":"군비 증강 I","MIL-M-B2":"군비 증강 II","MIL-F":"기본 군비","MIL-VICTORY":"군사 즉시 승리","TECH-H":"집중 연구","TECH-U":"연구 지원","TECH-M1":"연구 I","TECH-M2":"연구 II","TECH-F":"기본 연구","TECH-INNOV":"기술 혁신","REINFORCE-A":"증원 A","REINFORCE-B":"증원 B"};
const specialIds=["ECON-GROWTH","ECON-MARKET-TAKEOVER","POL-SPECIAL","TECH-INNOV","MIL-VICTORY"];
function actionName(a){return actionNames[a]||"국가 궁극기"}
function choiceLabel(o){if(typeof o!=="string")return String(o);if(o.startsWith("place "))return actionName(o.split(" ")[1])+" · "+o.split(" ")[1];if(o.startsWith("purchase oil"))return "원유 구매 · "+o;if(o.startsWith("approve "))return "업적 승인 · "+o;if(o==="finish action")return "행동 종료 · "+o;if(o==="continue action")return "계속 · "+o;return o}

const labels={VP:"★ VP",G:"● 골드",O:"◆ 원유",P:"♥ 지지율",B:"기본 군사",M:"⚔ 군사",R:"연구",Q:"생산 Q",workers:"일꾼",temp:"임시",objective:"선택 목표",used:"궁극기 사용",claimed:"보유 기술",rate:"생산력",I:"영향력",final_breakdown:"최종 점수"};
function fmt(v){return v==null?"—":typeof v==="object"?JSON.stringify(v):String(v)}
function detail(n){detailNation=n;const d=$("detail-content"),s=view.state,p=s.players[n];d.replaceChildren(el("h2",(s.nation_names?.[n]||n)+" · "+n+" 공개 정보"));const grid=el("div",undefined,"detail-grid");for(const [k,v] of Object.entries(p))grid.append(el("p",(labels[k]||k)+" : "+fmt(v)));grid.append(el("p","산업 단계 "+fmt(s.industry_levels[n])),el("p","원유 가격 "+fmt(s.oil_prices?.[n])),el("p","원유 유지비 "+fmt(s.upkeep?.[n])));d.append(grid);if(!$("detail").open)$("detail").showModal()}
$("close-detail").addEventListener("click",()=>{$("detail").close();detailNation=null});
$("detail").addEventListener("close",()=>{detailNation=null});

async function post(path,data){
 if(busy)return;busy=true;render();
 try{const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-Session-Token":view.token},body:JSON.stringify(data)});if(!r.ok)$("transport-notice").textContent="요청 거절: "+r.status;else $("transport-notice").textContent="입력 접수 — 엔진 처리 결과 확인 중";}
 catch(e){$("transport-notice").textContent="서버 연결 오류";}finally{await refresh();busy=false;render();if(view.choice?.id!==data.id||view.status!=="running")$("transport-notice").textContent="";}
}
function choose(id,index){if(!busy&&view.choice?.id===id)post("/api/choice",{id,index});}
function button(label,fn,disabled=false){const b=el("button",label);b.disabled=disabled;b.addEventListener("click",fn);return b}
function render(){
 const s=view.state,c=view.choice;
 $("notice").textContent=view.feedback||"";
 $("notice").dataset.revision=String(view.revision);
 $("phase").textContent=(s.round===undefined?"게임 준비":s.round+" / 6 라운드 · "+s.phase+" · "+(s.turn||""))+" · "+view.status+" · 결정권자 "+(c?.actor||"—");
 $("tabs").replaceChildren(...tabs.map(t=>{const b=button(t,()=>{tab=t;render()});if(t===tab)b.className="active";return b}));
 $("nations").replaceChildren();
 Object.entries(s.players||{}).sort(([a],[b])=>a.localeCompare(b)).forEach(([n,p],i)=>{const a=el("article");a.dataset.nation=n;a.style.borderColor=colors[i];a.dataset.active=String(s.turn===n);a.dataset.decider=String(c?.actor===n);const title=button(["◆","●","▲","■"][i]+" "+(s.nation_names?.[n]||n)+" "+n,()=>detail(n));title.className="nation-title";a.append(title,el("small",(s.turn===n?"현재 행동국 ":"")+(c?.actor===n?"실제 결정권자":"")));const stats=el("div",undefined,"stats");for(const k of ["VP","G","O","P","workers","temp","M","R"])stats.append(el("span",labels[k]+" "+fmt(p[k])));stats.append(el("span","산업 "+fmt(s.industry_levels[n])));a.append(stats);$("nations").append(a)});
 $("board").replaceChildren(el("h2",tab));
 if(view.status==="menu"){$("board").append(button("새 게임 시작",()=>post("/api/start",{}),busy)); }
 else if(tab==="게임판"){
 const groups=el("div",undefined,"groups");
 for(const [prefix,title] of Object.entries(names)){const g=el("div",undefined,"group"),tiles=el("div",undefined,"tiles");g.append(el("h2",title),tiles);
 for(const a of (s.board||[]).filter(a=>a.id.startsWith(prefix+"-"))){const index=(c?.options||[]).findIndex(o=>typeof o==="string"&&o.startsWith("place "+a.id+" :"));const owner=s.occupied?.[a.id],closed=s.closed?.includes(a.id);const b=button((actionName(a.id))+" · "+a.id,()=>choose(c.id,index),index<0||busy);b.className=closed?"closed":owner?"occupied":index>=0?"active":"";b.append(el("small",closed?"영구 폐쇄":owner?"● 일꾼 · 점유 "+owner:a.round_locked?"라운드 미개방":index>=0?"선택 가능":"현재 선택 불가"),el("small",(a.unlimited?"무제한 · ":"")+a.description));tiles.append(b)}groups.append(g)}$("board").append(groups);
 }else if(tab==="거래소"){$("board").append(el("p","소유국 "+(s.market_owner||"없음")+" · 수수료 U "+(s.U??"—")),el("p","구매 및 인수 승인은 현재 엔진 선택을 이용합니다."));for(const [n,p] of Object.entries(s.players||{}))$("board").append(el("article",n+" · 골드 "+p.G+" · 원유 "+p.O+" · 구매 단가 "+fmt(s.oil_prices?.[n])));}
 else if(tab==="군사"){ $("board").append(el("p","군사 특수칸: "+fmt(s.occupied?.["MIL-VICTORY"])+" · 즉시 승리 조건과 판정은 엔진 기준")); Object.entries(s.players||{}).sort((a,b)=>b[1].M-a[1].M).forEach(([n,p])=>$("board").append(el("article",n+" · 기본 B "+p.B+" · 유효 M "+p.M+" · 유지비 "+fmt(s.upkeep?.[n])+" · 보정 S "+fmt(p.S)+" / C "+fmt(p.C)))); }
 else if(tab==="기술")Object.entries(s.tech_owners||{}).forEach(([k,v])=>$("board").append(el("article",k+" · "+v)));
 else if(tab==="정치")$("board").append(el("article","공개 안건 "+(s.agenda_card||"없음")+" · 의장 "+fmt(s.agenda_chair)));
 else if(tab==="산업")Object.entries(s.industry_levels||{}).forEach(([n,v])=>$("board").append(el("article",n+" · 단계 "+v)));
 else if(tab==="국가 정보"){for(const n of Object.keys(s.players||{}))$("board").append(button(n+" 공개 상세",()=>detail(n)))}
 else if(tab==="행동 기록"){const events=el("div");events.id="events";$("board").append(events)}
 else if(tab==="설정")$("board").append(el("p","로컬 공유 화면 · 1920×1080 기준 · 서버 재시작 복구 미지원"));
 else $("board").append(el("p","시험 프로필: E25A/E26I trial, P10I provisional. 행동 판정은 엔진이 수행합니다. 새로고침은 현재 선택을 유지하지만 서버 종료는 복구되지 않습니다."));
 $("choices").dataset.promptId=c?.id||"";
 $("prompt").textContent=c?.caption||(view.status==="blocked"?"세션 중단 — 서버 로그 확인":view.status==="ended"?"게임 종료 "+s.ended:"선택 대기");
 $("choices").replaceChildren(...(c?.options||[]).map((o,i)=>{const b=button(choiceLabel(o),()=>choose(c.id,i),busy);b.dataset.index=i;return b}));
 $("events")?.replaceChildren(...(s.events||[]).map(e=>el("div",e.step+" · "+(e.player||"공통")+" · "+e.action)));
}
async function refresh(){try{const r=await fetch("/api/state",{cache:"no-store"});if(!r.ok)throw Error();const next=await r.json();if(view&&next.revision<view.revision)return;const key=JSON.stringify(next);view=next;if(key!==last){last=key;render()}else{$("notice").textContent=view.feedback||"";}}catch(e){$("transport-notice").textContent="서버에 연결할 수 없습니다."}}
refresh();setInterval(refresh,500);