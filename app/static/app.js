let coins=[], demo=false, chart;
const $=id=>document.getElementById(id);
const money=v=>v==null?"—":new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",maximumSignificantDigits:6}).format(v);
const compact=v=>v==null?"—":new Intl.NumberFormat("en-US",{notation:"compact",maximumFractionDigits:2}).format(v);
async function api(url,opts={}){let r=await fetch(url,{headers:{"Content-Type":"application/json"},...opts});let j=await r.json().catch(()=>({}));if(!r.ok)throw Error(j.error||j.message||"Request failed");return j}
function notice(msg){$("notice").textContent=msg;$("notice").classList.remove("hidden")}
function hideNotice(){$("notice").classList.add("hidden")}
function setPage(p){document.querySelectorAll(".page").forEach(x=>x.classList.add("hidden"));$(p+"Page").classList.remove("hidden");document.querySelectorAll(".nav").forEach(x=>x.classList.toggle("active",x.dataset.page===p));$("pageTitle").textContent=({overview:"Market overview",markets:"Markets",watchlist:"Watchlist",portfolio:"Portfolio",alerts:"Price alerts",history:"Historical data",exports:"Data export"})[p]||p}
document.querySelectorAll(".nav").forEach(b=>b.onclick=()=>{setPage(b.dataset.page);loadPage(b.dataset.page)});
document.querySelectorAll("[data-goto]").forEach(b=>b.onclick=()=>{setPage(b.dataset.goto);loadPage(b.dataset.goto)});
async function loadMarkets(useDemo=false){
 demo=useDemo;
 try{
  let j=await api("/api/markets"+(demo?"?demo=1":""));coins=j.coins||[];
  $("providerPill").textContent=j.provider||"No provider";$("providerPill").className="pill "+(j.mode==="LIVE"?"":"muted");
  $("dataMode").textContent=j.mode||"OFFLINE";$("assetCount").textContent=coins.length||"—";
  $("lastUpdated").textContent=j.coins?.length?"Market snapshot received":"No market data";
  if(j.message)notice(j.message);else hideNotice();
  if(coins.length){$("topCap").textContent=compact(coins[0].market_cap);$("volume").textContent=compact(coins.reduce((s,c)=>s+(c.total_volume||0),0));renderTop();renderMarkets();fillCoinSelects();drawChart();}
  else {$("topCoins").innerHTML='<div class="hint">No market data. Check your connection or enable the labelled demo dataset.</div>';$("marketRows").innerHTML="";}
 }catch(e){notice(e.message)}
}
function renderTop(){ $("topCoins").innerHTML=coins.slice(0,5).map(c=>`<div class="coin-card"><div class="coinicon">${(c.symbol||"?").slice(0,3)}</div><b>${c.name}</b><small>${c.symbol}</small><strong>${money(c.current_price)}</strong><small class="${(c.price_change_percentage_24h||0)>=0?'positive':'negative'}">${c.price_change_percentage_24h==null?'—':c.price_change_percentage_24h.toFixed(2)+'%'}</small></div>`).join("")}
function renderMarkets(){
 let q=($("search")?.value||"").toLowerCase(), f=$("filter")?.value||"all", s=$("sort")?.value||"rank";
 let a=coins.filter(c=>(c.name||"").toLowerCase().includes(q)||(c.symbol||"").toLowerCase().includes(q));
 if(f==="gainers")a=a.filter(c=>(c.price_change_percentage_24h||0)>0);if(f==="losers")a=a.filter(c=>(c.price_change_percentage_24h||0)<0);
 a.sort((x,y)=>s==="price"?(y.current_price||0)-(x.current_price||0):s==="change"?(y.price_change_percentage_24h||0)-(x.price_change_percentage_24h||0):s==="cap"?(y.market_cap||0)-(x.market_cap||0):(x.market_cap_rank||99999)-(y.market_cap_rank||99999));
 $("marketRows").innerHTML=a.slice(0,100).map(c=>`<tr><td>${c.market_cap_rank??"—"}</td><td><div class="asset"><span class="coinicon">${c.symbol.slice(0,3)}</span>${c.name} <small>${c.symbol}</small></div></td><td>${money(c.current_price)}</td><td class="${(c.price_change_percentage_24h||0)>=0?'positive':'negative'}">${c.price_change_percentage_24h==null?'—':c.price_change_percentage_24h.toFixed(2)+'%'}</td><td>${compact(c.market_cap)}</td><td>${compact(c.total_volume)}</td><td><button class="smallbtn" data-add="${c.id}">☆ Save</button></td></tr>`).join("");
 document.querySelectorAll("[data-add]").forEach(b=>b.onclick=()=>{let c=coins.find(x=>x.id===b.dataset.add);api("/api/watchlist",{method:"POST",body:JSON.stringify({id:c.id,name:c.name,symbol:c.symbol})}).then(()=>notice(c.name+" added to watchlist")).catch(e=>notice(e.message))});
}
function drawChart(){let ctx=$("marketChart");if(!ctx)return;if(chart)chart.destroy();let a=coins.slice(0,10);chart=new Chart(ctx,{type:"line",data:{labels:a.map(x=>x.symbol),datasets:[{label:"Market cap USD",data:a.map(x=>x.market_cap||0),borderColor:"#318cff",backgroundColor:"rgba(49,140,255,.12)",fill:true,tension:.38,pointRadius:3}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{grid:{display:false}},y:{grid:{color:"rgba(130,160,200,.12)"},ticks:{callback:v=>compact(v)}}}}})}
function fillCoinSelects(){["portCoin","alertCoin"].forEach(id=>$(id).innerHTML=coins.map(c=>`<option value="${c.id}">${c.name} (${c.symbol})</option>`).join(""))}
async function loadPage(p){
 if(p==="watchlist"){let rows=await api("/api/watchlist");$("watchRows").innerHTML=rows.length?rows.map(x=>`<div class="listitem"><div><b>${x.name}</b><small>${x.symbol}</small></div><button class="smallbtn" data-delwatch="${x.coin_id}">Remove</button></div>`).join(""):"<div class='hint'>Your watchlist is empty. Save assets from Markets.</div>";document.querySelectorAll("[data-delwatch]").forEach(b=>b.onclick=async()=>{await api("/api/watchlist/"+b.dataset.delwatch,{method:"DELETE"});loadPage("watchlist")})}
 if(p==="portfolio"){let rows=await api("/api/portfolio");$("portfolioRows").innerHTML=rows.length?rows.map(x=>{let c=coins.find(z=>z.id===x.coin_id), val=c?.current_price*x.quantity;return `<div class="listitem"><div><b>${x.name} (${x.symbol})</b><small>${x.quantity} units · Cost ${money(x.purchase_price)}</small></div><div>${money(val)} <button class="smallbtn" data-delport="${x.id}">Remove</button></div></div>`}).join(""):"<div class='hint'>No holdings added yet.</div>";document.querySelectorAll("[data-delport]").forEach(b=>b.onclick=async()=>{await api("/api/portfolio/"+b.dataset.delport,{method:"DELETE"});loadPage("portfolio")})}
 if(p==="alerts"){let rows=await api("/api/alerts");$("alertRows").innerHTML=rows.length?rows.map(x=>`<div class="listitem"><div><b>${x.name} ${x.direction} ${money(x.target_price)}</b><small>${x.symbol} · ${x.enabled?"Enabled":"Paused"}</small></div><div><button class="smallbtn" data-toggle="${x.id}" data-enabled="${x.enabled?0:1}">${x.enabled?"Pause":"Enable"}</button> <button class="smallbtn" data-delalert="${x.id}">Delete</button></div></div>`).join(""):"<div class='hint'>No alerts configured.</div>";document.querySelectorAll("[data-toggle]").forEach(b=>b.onclick=async()=>{await api("/api/alerts/"+b.dataset.toggle,{method:"PATCH",body:JSON.stringify({enabled:b.dataset.enabled==="1"})});loadPage("alerts")});document.querySelectorAll("[data-delalert]").forEach(b=>b.onclick=async()=>{await api("/api/alerts/"+b.dataset.delalert,{method:"DELETE"});loadPage("alerts")})}
 if(p==="history"){let rows=await api("/api/history");$("historyRows").innerHTML=rows.length?rows.slice(0,100).map(x=>`<div class="listitem"><div><b>${x.name} (${x.symbol})</b><small>${x.timestamp} · ${x.provider}</small></div><strong>${money(x.price)}</strong></div>`).join(""):"<div class='hint'>No live snapshots stored yet. Use “Save live snapshot” when live data is connected.</div>"}
}
$("enableDemo").onclick=()=>loadMarkets(true);
$("refreshBtn").onclick=()=>loadMarkets(demo);
$("themeBtn").onclick=()=>document.body.classList.toggle("dark");
["search","sort","filter"].forEach(id=>$(id).addEventListener(id==="search"?"input":"change",renderMarkets));
$("addHolding").onclick=async()=>{let c=coins.find(x=>x.id===$("portCoin").value);if(!c)return;try{await api("/api/portfolio",{method:"POST",body:JSON.stringify({id:c.id,name:c.name,symbol:c.symbol,quantity:$("portQty").value,purchase_price:$("portBuy").value})});$("portQty").value="";$("portBuy").value="";loadPage("portfolio")}catch(e){notice(e.message)}};
$("addAlert").onclick=async()=>{let c=coins.find(x=>x.id===$("alertCoin").value);if(!c)return;try{await api("/api/alerts",{method:"POST",body:JSON.stringify({id:c.id,name:c.name,symbol:c.symbol,target_price:$("alertTarget").value,direction:$("alertDirection").value})});$("alertTarget").value="";loadPage("alerts")}catch(e){notice(e.message)}};
$("snapshotBtn").onclick=async()=>{try{let j=await api("/api/history/snapshot",{method:"POST"});notice("Saved live snapshot for "+j.saved+" assets.");loadPage("history")}catch(e){notice(e.message)}};
$("today").textContent=new Date().toLocaleDateString();
loadMarkets(false);
setInterval(()=>{if(!document.hidden)loadMarkets(demo)},60000);
