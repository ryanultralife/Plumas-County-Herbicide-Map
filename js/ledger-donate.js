/* Copied from index.html by build/gen_state_app.py. Edit index.html, then run that script. */
/* ===== Transparency ledger (added) ===== */
var LEDGER_SEED={"sample": false, "org": "Plumas Grassroots Collective", "updated": "2026-07-08", "currency": "USD", "note": "Donations open soon. Until then this page tracks the project's real startup costs — each bill listed with its reference. To protect privacy, the individual workers and contractors who do project work are shown by role or code (e.g. Founder, Field tech A); organizations and every dollar amount are shown in full. Once giving is live, every donation and reimbursement appears here too.", "donations": [], "expenses": [{"date": "2026-07-08", "payee": "GoDaddy — spraymapca.org domain registration, 1 yr (founder-paid)", "bucket": "Operations", "amount": 10.19, "via": "Card (founder)", "src": "", "srcLabel": "GoDaddy order #4131715574"}], "hours": []};
var _ledgerLoaded=false;
function loadLedger(){
  if(_ledgerLoaded) return; _ledgerLoaded=true;
  fetch('/data/ledger.json',{cache:'no-store'})
    .then(function(r){ if(!r.ok) throw 0; return r.json(); })
    .then(function(d){ window._ledgerData=d; renderLedger(d); if(window.refreshDonationTotals){try{window.refreshDonationTotals();}catch(e){}} })
    .catch(function(){ var _s=(typeof LEDGER_SEED!=='undefined'?LEDGER_SEED:{}); window._ledgerData=_s; renderLedger(_s); if(window.refreshDonationTotals){try{window.refreshDonationTotals();}catch(e){}} });
}
function _money(n){ n=+n||0; return (n<0?'-$':'$')+Math.abs(n).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2}); }
function _m0(n){ n=+n||0; return (n<0?'-$':'$')+Math.abs(n).toLocaleString(undefined,{maximumFractionDigits:0}); }
function _n1(n){ return (+n||0).toLocaleString(undefined,{maximumFractionDigits:1}); }
function _esc(s){ s=(s==null?'':''+s); return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
function _srcLink(x){
  if(!x||!x.src) return '<span class="src">&mdash;</span>';
  var lbl=_esc(x.srcLabel||'Source');
  return '<a href="'+_esc(x.src)+'" target="_blank" rel="noopener">'+lbl+' &#8599;</a>';
}
function renderLedger(d){
  d=d||{}; var don=d.donations||[],exp=d.expenses||[],hrs=d.hours||[];
  var gross=0,fees=0; don.forEach(function(x){gross+=(+x.gross||0);fees+=(+x.fees||0);});
  var net=gross-fees;
  var spent=0,byB={Operations:0,Testing:0,Admin:0};
  exp.forEach(function(x){var a=+x.amount||0;spent+=a;if(byB[x.bucket]!=null)byB[x.bucket]+=a;});
  var cash=net-spent;
  var hours=0,labor=0; hrs.forEach(function(x){var h=+x.hours||0,r=+x.rate||0;hours+=h;labor+=h*r;});
  var dUn=0,dRe=0; don.forEach(function(x){var n=(+x.gross||0)-(+x.fees||0); if(x.type==='Restricted-Testing')dRe+=n; else dUn+=n;});
  function pct(a){return spent>0?(100*a/spent).toFixed(1)+'%':'0.0%';}
  var h='';
  /* Who's behind the project — mission & vision (Plumas Grassroots Collective). */
  h+=(function(){var C=window.DONATE_CONFIG||{};var ps=C.projects||[];if(!ps.length)return '';var tot=ps.reduce(function(s,p){return s+(+p.raised||0);},0);var rows=ps.map(function(p){return '<div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #eef1ee"><span>'+p.name+'</span><b>$'+(+p.raised||0)+'</b></div>';}).join('');return '<div class="card" style="border-left:4px solid #3f7fe0"><div class="ltitle">Donations received &mdash; by effort</div><div class="lsub">Real gifts to date, allocated to the effort each donor chose'+(C.raisedAsOf?' &middot; as of '+C.raisedAsOf:'')+' (via PayPal).</div>'+rows+'<div style="display:flex;justify-content:space-between;padding:9px 0 0;font-size:15px"><span><b>Total</b></span><b>$'+tot+'</b></div><p class="note" style="margin-top:8px">A manually updated snapshot from our PayPal donation pages; refreshed periodically. Per-gift receipts will appear in the ledger below as the accounting is published.</p></div>';})();h+='<div class="card" style="border-left:4px solid #2E5E3A">';
  h+='<div class="ltitle">Plumas Grassroots Collective</div>';
  h+='<div class="lsub">The community effort behind SprayMap California &mdash; a registered California nonprofit.</div>';
  h+='<p><b>Mission.</b> A community-based organization dedicated to promoting environmental stewardship, public health, civic engagement, and sustainable land management in Plumas County. Through education, research, collaboration, and community action, we work to empower residents to participate in decisions affecting the future of our forests, watersheds, wildlife, and communities.</p>';
  h+='<p><b>Vision.</b> A healthy and resilient Plumas County where informed citizens, thriving ecosystems, and strong local communities work together for future generations.</p>';
  h+='<p style="margin-bottom:6px"><b>Core values</b></p><div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px">'
   +['Transparency','Community participation','Scientific integrity','Environmental stewardship','Local leadership','Respectful dialogue','Accountability']
      .map(function(v){return '<span class="bdg" style="background:#2E5E3A">'+v+'</span>';}).join('')+'</div>';
  h+='<p><b>What we do.</b> Environmental monitoring &mdash; tracking herbicide &amp; pesticide applications, monitoring water, and maintaining publicly accessible data resources like this map &mdash; alongside community education, forest &amp; watershed stewardship, civic engagement, and youth leadership.</p>';
  h+='<p><b>Contact.</b> Questions, a tip about spraying near you, or want to get involved? Email <a href="mailto:spraymapca@gmail.com?subject='+encodeURIComponent('SprayMap California — contact')+'">spraymapca@gmail.com</a> &middot; <a class="xfollow" href="https://x.com/SprayMap" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>@SprayMap</a></p>';
  h+='<p class="note" style="font-style:italic;margin-top:8px">Local Voices. Healthy Lands. Strong Communities.</p>';
  h+='</div>';
  h+='<div class="ltitle">Transparency Ledger</div>';
  if(d.sample){
    h+='<div style="background:#fff3cd;border:2px solid #d9a400;border-radius:8px;padding:10px 14px;margin:10px 0;font-weight:600;color:#6b5200">SAMPLE DATA &mdash; the entries below are illustrative placeholders showing the format this ledger will use, <u>not real transactions</u>. Linked documents are stubs. This banner comes down when real donations and receipts are published.</div>';
    h+='<div class="lsub">This is how the ledger will work: every dollar in, every dollar out, and every hour billed, each linked to its source document.</div>';
  } else {
    h+='<div class="lsub">'+_esc(d.note||'Every dollar in, every dollar out, and every hour billed — each figure links to its source document.')+'</div>';
  }
  h+='<div class="lupd">'+(d.sample?'Sample':'Last updated '+_esc(d.updated||''))+(d.org?' &middot; '+_esc(d.org):'')+'</div>';
  h+='<div class="kpis">';
  h+='<div class="kpi"><div class="n">'+_m0(net)+'</div><div class="l">Net donations received</div></div>';
  h+='<div class="kpi"><div class="n">'+_m0(spent)+'</div><div class="l">Total spent</div></div>';
  h+='<div class="kpi"><div class="n">'+_m0(cash)+'</div><div class="l">Cash on hand</div></div>';
  h+='<div class="kpi"><div class="n">'+_n1(hours)+'</div><div class="l">Hours logged</div></div>';
  h+='</div>';
  h+='<div class="card"><h2>Where the money goes</h2><p class="sub">Spending by purpose.</p>';
  h+='<table><tr><th style="text-align:left">Purpose</th><th>Spent</th><th>% of spend</th></tr>';
  [['Operations (incl. billed hours)','Operations'],['Testing (labs, supplies, contractors)','Testing'],['Admin (fees, filings, insurance)','Admin']].forEach(function(b){
    h+='<tr><td style="text-align:left">'+b[0]+'</td><td>'+_m0(byB[b[1]])+'</td><td>'+pct(byB[b[1]])+'</td></tr>';});
  h+='<tr class="tot"><td style="text-align:left">Total</td><td>'+_m0(spent)+'</td><td>'+(spent>0?'100%':'0%')+'</td></tr></table>';
  h+='<p class="note">Donations restricted to testing: '+_m0(dRe)+' &middot; unrestricted: '+_m0(dUn)+'. Logged labor value: '+_m0(labor)+' at a blended '+(hours>0?_money(labor/hours):'$0.00')+'/hr.</p></div>';
  h+='<div class="card"><h2>Donations in</h2><p class="sub">Net = gross minus platform &amp; processing fees.</p>';
  h+='<table><tr><th>Date</th><th style="text-align:left">Source</th><th>Gross</th><th>Fees</th><th>Net</th><th style="text-align:left">Type</th><th style="text-align:left">Doc</th></tr>';
  don.slice().reverse().forEach(function(x){var n=(+x.gross||0)-(+x.fees||0);
    h+='<tr><td>'+_esc(x.date)+'</td><td style="text-align:left">'+_esc(x.source)+'</td><td>'+_money(x.gross)+'</td><td>'+_money(x.fees)+'</td><td>'+_money(n)+'</td><td style="text-align:left">'+_esc(x.type||'')+'</td><td style="text-align:left">'+_srcLink(x)+'</td></tr>';});
  if(!don.length) h+='<tr><td colspan="7" style="text-align:center;color:#999">No donations logged yet.</td></tr>';
  h+='</table></div>';
  h+='<div class="card"><h2>Expenses out</h2><p class="sub">Every payment, tagged by purpose, with a source document.</p>';
  h+='<table><tr><th>Date</th><th style="text-align:left">Payee / description</th><th style="text-align:left">Bucket</th><th>Amount</th><th style="text-align:left">Doc</th></tr>';
  exp.slice().reverse().forEach(function(x){
    h+='<tr><td>'+_esc(x.date)+'</td><td style="text-align:left">'+_esc(x.payee)+'</td><td style="text-align:left"><span class="bdg b'+_esc(x.bucket)+'">'+_esc(x.bucket)+'</span></td><td>'+_money(x.amount)+'</td><td style="text-align:left">'+_srcLink(x)+'</td></tr>';});
  if(!exp.length) h+='<tr><td colspan="5" style="text-align:center;color:#999">No expenses logged yet.</td></tr>';
  h+='</table></div>';
  h+='<div class="card"><h2>Hours logged</h2><p class="sub">Labor contributed; $ value = hours &times; board-approved rate. Cash actually paid for this work appears under Expenses &rarr; Operations, so nothing is double-counted.</p>';
  h+='<table><tr><th>Date</th><th style="text-align:left">Person</th><th style="text-align:left">Task</th><th>Hours</th><th>Rate</th><th>$ value</th><th style="text-align:left">Doc</th></tr>';
  hrs.slice().reverse().forEach(function(x){var hh=+x.hours||0,r=+x.rate||0;
    h+='<tr><td>'+_esc(x.date)+'</td><td style="text-align:left">'+_esc(x.person)+'</td><td style="text-align:left">'+_esc(x.task)+'</td><td>'+_n1(hh)+'</td><td>'+_money(r)+'</td><td>'+_money(hh*r)+'</td><td style="text-align:left">'+_srcLink(x)+'</td></tr>';});
  if(!hrs.length) h+='<tr><td colspan="7" style="text-align:center;color:#999">No hours logged yet.</td></tr>';
  h+='</table></div>';
  h+='<div class="card"><p class="note">'+_esc(d.note||'')+'</p></div>';
  document.getElementById('ledgerWrap').innerHTML=h;
  collapsifyCards(document.getElementById('ledgerWrap'));
}

/* ===== Donate feature (added) ===== */
window.DONATE_CONFIG = {
  comingSoon: false,
  raisedAsOf: 'Aug 17, 2026',   /* online card giving not live yet. Flip to false once a platform URL is set (per-project url, or a campaign url below used with a designation). */
  platform: 'givebutter',
  givebutterCampaignUrl: '',
  donorboxUrl: '',
  title: 'Support Plumas Grassroots Collective',
  blurb: 'Choose the project your gift supports. Every dollar in and every bill out is listed, with its receipt, on the Transparency tab. Contact writes spraymapca@gmail.com. Network adds you to the mailing and action list for events and work parties.',
  projects: [
    {id:'spraymap', name:'SprayMap California', desc:'Keep the public pesticide map and records work running — hosting, data, and CPRA/FOIA requests.', url:'https://www.paypal.com/donate/?hosted_button_id=9Y4PFVUKA8ECJ', raised:0},
    {id:'water',    name:'Water testing',       desc:'Independent testing of local water for the herbicides no agency currently screens for.', url:'https://www.paypal.com/donate/?hosted_button_id=933QFJD3Q4PZL', raised:5},
    {id:'grazing',  name:'Goat grazing',        desc:'Back the Genesee Valley goat fuel-reduction pilot — pesticide-free brush and fire-fuel control.', url:'https://www.paypal.com/donate/?hosted_button_id=DVX547VFHJXJW', raised:0}
  ]
};
(function(){
  var C = window.DONATE_CONFIG;
  var bubble = document.createElement('button');
  bubble.id = 'donateBubble'; bubble.type = 'button';
  bubble.setAttribute('aria-label','Donate, contact, or join the network');
  bubble.innerHTML = '<span class="dheart">&#10084;</span> Donate / Contact / Network';
  bubble.onclick = openDonate;
  document.body.appendChild(bubble);
  var overlay = document.createElement('div');
  overlay.id = 'donateOverlay';
  overlay.innerHTML =
    '<div id="donateModal" role="dialog" aria-modal="true" aria-labelledby="donateTitle">' +
      '<button id="donateClose" type="button" aria-label="Close">&times;</button>' +
      '<h2 id="donateTitle"></h2>' +
      '<p id="donateBlurb"></p>' +
      '<div id="donateBody"></div>' +
      '<p id="donateFoot">Plumas Grassroots Collective is a registered California nonprofit. Every gift and expense is posted on the Transparency tab.</p>' +
    '</div>';
  document.body.appendChild(overlay);
  overlay.addEventListener('click', function(e){ if(e.target===overlay) closeDonate(); });
  document.getElementById('donateClose').onclick = closeDonate;
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') closeDonate(); });
  var loaded = false;
  function buildBody(){
    var body = document.getElementById('donateBody');
    document.getElementById('donateTitle').textContent = C.title;
    document.getElementById('donateBlurb').textContent = C.blurb;
    var _foot=document.getElementById('donateFoot');
    var live = !C.comingSoon, plat=(C.givebutterCampaignUrl||C.donorboxUrl||'');
    var h='<p style="margin:0 0 10px;font-size:13px;color:#555">Pick the project your gift supports:</p>';
    (C.projects||[]).forEach(function(pr){
      var act;
      if(pr.url){ act='<a class="donateBtn" style="margin-top:8px;padding:10px" target="_blank" rel="noopener" href="'+pr.url+'">Give to '+pr.name+' &rarr;</a>'; }
      else if(live && plat){ act='<a class="donateBtn" style="margin-top:8px;padding:10px" target="_blank" rel="noopener" href="'+plat+(plat.indexOf('?')<0?'?':'&')+'designation='+encodeURIComponent(pr.name)+'">Give to '+pr.name+' &rarr;</a>'; }
      else { act='<a class="donateBtn" style="margin-top:8px;padding:10px;background:#3f7f4e" href="mailto:spraymapca@gmail.com?subject='+encodeURIComponent('Donation — '+pr.name)+'">Pledge / give to this project &rarr;</a>'; }
      h+='<div style="border:1px solid #e2e6e2;border-radius:10px;padding:12px 14px;margin-bottom:10px">'+
         '<div style="font:bold 15px Arial;color:#1d3f27">'+pr.name+'</div>'+
         '<div style="font-size:12.5px;color:#555;margin:3px 0 2px">'+pr.desc+'</div>'+'<div style="font-size:12px;color:#2E5E3A;font-weight:600;margin:2px 0 0">Raised so far: $'+(pr.raised||0)+'</div>'+act+'</div>';
    });
    if(C.raisedAsOf){ var _tot=(C.projects||[]).reduce(function(s,p){return s+(+p.raised||0);},0); h+='<p class="donateHint" style="text-align:center;margin-top:2px">Raised to date: $'+_tot+' across all efforts &middot; as of '+C.raisedAsOf+' (via PayPal).</p>'; } if(C.comingSoon){ h+='<p class="donateHint" style="text-align:center;margin-top:2px">Online card giving opens shortly &mdash; until then &ldquo;pledge / give&rdquo; reaches us and we&rsquo;ll arrange it, or write <a href="mailto:spraymapca@gmail.com">spraymapca@gmail.com</a>.</p>'; }
    h+='<div style="margin-top:16px;padding-top:14px;border-top:1px solid #e2e6e2">'+
      '<div style="font:bold 15px Arial;color:#1d3f27">Contact</div>'+
      '<div style="font-size:12.5px;color:#555;margin:3px 0 8px">Questions, a tip about spraying near you, or a correction to the map.</div>'+
      '<a class="donateBtn contact" href="mailto:spraymapca@gmail.com?subject='+encodeURIComponent('SprayMap California — contact')+'">Email spraymapca@gmail.com</a>'+
      '<a class="xfollow" href="https://x.com/SprayMap" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>@SprayMap on X</a>'+
      '</div>'+
      '<div style="margin-top:14px">'+
      '<div style="font:bold 15px Arial;color:#1d3f27">Network</div>'+
      '<div style="font-size:12.5px;color:#555;margin:3px 0 8px">Current events, work parties, and the action list. We add you to our list. Your email stays private: never published, shared or sold.</div>'+
      '<label class="donateCheck" for="netName">Name</label>'+
      '<input id="netName" class="donateField" type="text" autocomplete="name" placeholder="Your name">'+
      '<label class="donateCheck" for="netEmail">Email</label>'+
      '<input id="netEmail" class="donateField" type="email" autocomplete="email" placeholder="you@example.com">'+
      '<label class="donateCheck"><input id="netMail" type="checkbox" checked> Mailing list — events and updates</label>'+
      '<label class="donateCheck"><input id="netAction" type="checkbox" checked> Action list — work parties</label>'+
      '<input id="netWebsite" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px">'+
      '<p id="netErr" class="donateHint" style="display:none;color:#a33;margin:6px 0"></p>'+
      '<p id="netOk" class="donateHint" style="display:none;color:#2E5E3A;font-weight:600;margin:6px 0"></p>'+
      '<button type="button" class="donateBtn network" id="netJoin" style="margin-top:8px">Join the network</button>'+
      '</div>';
    if(_foot) _foot.style.display='';
    body.innerHTML=h;
    var join=document.getElementById('netJoin');
    if(join) join.onclick=joinNetwork;
  }
  function joinNetwork(){
    var name=(document.getElementById('netName').value||'').trim();
    var email=(document.getElementById('netEmail').value||'').trim();
    var mail=document.getElementById('netMail').checked;
    var action=document.getElementById('netAction').checked;
    var err=document.getElementById('netErr');
    if(!name||!email||email.indexOf('@')<1){
      if(err){ err.style.display='block'; err.textContent='Add your name and email so we can put you on the list.'; }
      return;
    }
    var lists=[];
    if(mail) lists.push('mailing list (events and updates)');
    if(action) lists.push('action list (work parties)');
    if(!lists.length) lists.push('the network');
    if(err) err.style.display='none';
    var ok=document.getElementById('netOk'), btn=document.getElementById('netJoin');
    /* Saved straight to the private network_signups table via /api/network-signup.
       If that fails (offline, server down), fall back to the old email so nobody is lost. */
    function viaEmail(){
      var bodyTxt='Please add me to the SprayMap network.\n\nName: '+name+'\nEmail: '+email+'\nLists: '+lists.join('; ')+'\n';
      window.location.href='mailto:spraymapca@gmail.com?subject='+encodeURIComponent('Add me to the SprayMap network')+'&body='+encodeURIComponent(bodyTxt);
    }
    var codes=[]; if(mail) codes.push('mailing'); if(action) codes.push('action');
    if(btn){ btn.disabled=true; btn.textContent='Adding you\u2026'; }
    fetch('/api/network-signup',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({name:name,email:email,lists:codes,website:(document.getElementById('netWebsite')||{}).value||''})})
      .then(function(r){ return r.json().then(function(j){ return {r:r,j:j}; }); })
      .then(function(x){
        if(!x.r.ok||!x.j||!x.j.ok){ if(x.r.status===400&&err){ err.style.display='block'; err.textContent=(x.j&&x.j.error)||'Check your name and email.'; if(btn){btn.disabled=false;btn.textContent='Join the network';} return; } throw 0; }
        if(btn) btn.style.display='none';
        if(ok){ ok.style.display='block'; ok.textContent=x.j.status==='unsubscribed'?'This email asked to be taken off the list earlier. Write spraymapca@gmail.com and we\u2019ll add you back.':x.j.status==='updated'?'You\u2019re already on the list. We\u2019ve updated your choices.':'You\u2019re on the list. Thank you!'; }
      })
      .catch(function(){ if(btn){btn.disabled=false;btn.textContent='Join the network';} viaEmail(); });
  }
  function openDonate(){ buildBody(); if(window.refreshDonationTotals){try{window.refreshDonationTotals();}catch(e){}} overlay.style.display='flex'; document.body.style.overflow='hidden'; }
  function closeDonate(){ overlay.style.display='none'; document.body.style.overflow=''; }
  window.openDonate=openDonate; window.closeDonate=closeDonate; window._rebuildDonate=buildBody; window.refreshDonationTotals=function(){ try{ if(typeof SB_URL==='undefined'||typeof SB_KEY==='undefined')return; fetch(SB_URL+'/rest/v1/donation_totals?select=effort,gross,updated_at',{headers:{apikey:SB_KEY,Authorization:'Bearer '+SB_KEY}}).then(function(r){return r&&r.ok?r.json():null;}).then(function(rows){ if(!rows||!rows.length)return; var by={},mx=null; rows.forEach(function(x){ by[x.effort]=+x.gross||0; if(!mx||x.updated_at>mx)mx=x.updated_at; }); (C.projects||[]).forEach(function(p){ if(by[p.name]!=null)p.raised=by[p.name]; }); if(mx){ try{ C.raisedAsOf=new Date(mx).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'}); }catch(e){} } C.raisedLive=true; try{ var ov=document.getElementById('donateOverlay'); if(ov&&ov.style.display==='flex')buildBody(); }catch(e){} try{ var lv=document.getElementById('ledgerview'); if(lv&&lv.style.display!=='none'&&typeof renderLedger==='function')renderLedger(window._ledgerData||{}); }catch(e){} }).catch(function(){}); }catch(e){} }; try{window.refreshDonationTotals();}catch(e){}
})();
