"use strict";
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const names={ECON:"경제",POL:"정치",MIL:"군사",TECH:"기술",REINFORCE:"증원",NU:"궁극기"};
let view=null,busy=false,tab="게임판",last="";
const tabs=["게임판","거래소","군사","기술","정치","산업","도움말"];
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
 $("phase").textContent=(s.round===undefined?"게임 준비":s.round+" / 6 라운드 · "+s.phase+" · "+(s.turn||""))+" · "+view.status;
 $("tabs").replaceChildren(...tabs.map(t=>{const b=button(t,()=>{tab=t;render()});if(t===tab)b.className="active";return b}));
 $("nations").replaceChildren(el("h2","국가 현황"));
 Object.entries(s.players||{}).forEach(([n,p],i)=>{const a=el("article");a.style.setProperty("--nation",["#e5b258","#7bc89a","#e37c7c","#79a8e5"][i]);a.append(el("h2",n+(s.turn===n?" · 현재 행동국":"")));const stats=el("div",undefined,"stats");for(const k of ["VP","G","O","P","B","M","R","Q"])stats.append(el("span",k+" "+p[k]));a.append(stats,el("p","일꾼 "+p.workers+" + "+p.temp+" · 목표 "+p.objective),el("p","산업 "+s.industry_levels[n]+" · 영향력 "+s.influence[n]));$("nations").append(a)});
 $("board").replaceChildren(el("h2",tab));
 if(view.status==="menu"){$("board").append(button("새 게임 시작",()=>post("/api/start",{}),busy)); }
 else if(tab==="게임판"){
 const groups=el("div",undefined,"groups");
 for(const [prefix,title] of Object.entries(names)){const g=el("div",undefined,"group"),tiles=el("div",undefined,"tiles");g.append(el("h2",title),tiles);
 for(const a of (s.board||[]).filter(a=>a.id.startsWith(prefix+"-"))){const index=(c?.options||[]).findIndex(o=>typeof o==="string"&&o.startsWith("place "+a.id+" :"));const owner=s.occupied?.[a.id],closed=s.closed?.includes(a.id);const b=button(a.id,()=>choose(c.id,index),index<0||busy);b.className=closed?"closed":owner?"occupied":index>=0?"active":"";b.append(el("small",closed?"폐쇄":owner?"점유 "+owner:index>=0?"선택 가능":"현재 선택 불가"),el("small",a.description));tiles.append(b)}groups.append(g)}$("board").append(groups);
 }else if(tab==="거래소")$("board").append(el("p","소유국 "+(s.market_owner||"없음")+" · 수수료 U "+(s.U??"—")));
 else if(tab==="군사")Object.entries(s.players||{}).sort((a,b)=>b[1].M-a[1].M).forEach(([n,p])=>$("board").append(el("article",n+" · 기본 B "+p.B+" · 보정 M "+p.M)));
 else if(tab==="기술")Object.entries(s.tech_owners||{}).forEach(([k,v])=>$("board").append(el("article",k+" · "+v)));
 else if(tab==="정치")$("board").append(el("article","공개 안건 "+(s.agenda_card||"없음")));
 else if(tab==="산업")Object.entries(s.industry_levels||{}).forEach(([n,v])=>$("board").append(el("article",n+" · 단계 "+v)));
 else $("board").append(el("p","시험 프로필: E25A/E26I trial, P10I provisional. 행동 판정은 엔진이 수행합니다. 새로고침은 현재 선택을 유지하지만 서버 종료는 복구되지 않습니다."));
 $("choices").dataset.promptId=c?.id||"";
 $("prompt").textContent=c?.caption||(view.status==="blocked"?"세션 중단 — 서버 로그 확인":view.status==="ended"?"게임 종료 "+s.ended:"선택 대기");
 $("choices").replaceChildren(...(c?.options||[]).map((o,i)=>button(String(o),()=>choose(c.id,i),busy)));
 $("events").replaceChildren(...(s.events||[]).map(e=>el("div",e.step+" · "+(e.player||"공통")+" · "+e.action)));
}
async function refresh(){try{const r=await fetch("/api/state",{cache:"no-store"});if(!r.ok)throw Error();const next=await r.json();if(view&&next.revision<view.revision)return;const key=JSON.stringify(next);view=next;if(key!==last){last=key;render()}else{$("notice").textContent=view.feedback||"";}}catch(e){$("transport-notice").textContent="서버에 연결할 수 없습니다."}}
refresh();setInterval(refresh,500);