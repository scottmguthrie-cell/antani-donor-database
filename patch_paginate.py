# Client-side pagination: render 100/page (selectable 50/100/250/All) with
# prev/next + page indicator. Filtering/search/sort operate on full in-memory
# set and reset to page 1. Removes the need for any mobile row cap.
f='index.html'; h=open(f).read(); ok=0

# 1) pagination state
anc1="            years:true, sort:'total', dir:'desc' };"
if anc1 in h:
    h=h.replace(anc1, anc1+"\nS.page=1; S.pageSize=100;"); ok+=1; print("ok: pagination state")
else: print("WARN: state anchor missing")

# 2) ensure mobile loads all (drop any prior mobile cap; pagination handles the DOM)
import re
h=re.sub(r"p_sort: 'total', p_limit: \([^)]*\), p_offset: 0",
         "p_sort: 'total', p_limit: 30000, p_offset: 0", h)
# also neutralize the mobile year-off default so mobile gets the same view (grid still toggle-able)
h=h.replace("if(IS_MOBILE) S.years=false;","/* mobile uses pagination, full view */")
print("ok: mobile cap removed")

# 3) page controls markup right after the table
tbl='<table id="tbl" style="display:none"><thead id="thead"></thead><tbody id="tbody"></tbody></table>'
if tbl in h:
    pager=tbl+'''
  <div id="pager" style="display:none;align-items:center;gap:10px;padding:12px 4px;color:var(--mut);font-size:12px">
    <button class="btn" id="pg-first">« First</button>
    <button class="btn" id="pg-prev">‹ Prev</button>
    <span id="pg-info" class="mono"></span>
    <button class="btn" id="pg-next">Next ›</button>
    <button class="btn" id="pg-last">Last »</button>
    <span style="margin-left:12px">Per page:</span>
    <select id="pg-size">
      <option>50</option><option selected>100</option><option>250</option><option value="999999">All</option>
    </select>
  </div>'''
    h=h.replace(tbl,pager); ok+=1; print("ok: pager markup")
else: print("WARN: table markup missing")

# 4) renderTable -> render only the current page slice; fix absolute rank
old_body="""  const tb=document.getElementById('tbody');
  const frag=VIEW.map((r,i)=>{"""
new_body="""  const tb=document.getElementById('tbody');
  const ps=+S.pageSize, pages=Math.max(1,Math.ceil(VIEW.length/ps));
  if(S.page>pages)S.page=pages; if(S.page<1)S.page=1;
  const start=(S.page-1)*ps, slice=VIEW.slice(start,start+ps);
  renderPager(pages,start);
  const frag=slice.map((r,k)=>{ const i=start+k;"""
if old_body in h:
    h=h.replace(old_body,new_body); ok+=1; print("ok: renderTable paginated")
else: print("WARN: renderTable body not matched")

# 5) renderPager + wiring, injected before renderStats
anc5="function renderStats(){"
pager_fns='''function renderPager(pages,start){
  const p=document.getElementById('pager'); if(!VIEW.length){p.style.display='none';return;}
  p.style.display='flex';
  document.getElementById('pg-info').textContent=
    `${(start+1).toLocaleString()}\\u2013${Math.min(start+ +S.pageSize,VIEW.length).toLocaleString()} of ${VIEW.length.toLocaleString()}  (pg ${S.page}/${pages})`;
  document.getElementById('pg-first').disabled=document.getElementById('pg-prev').disabled=(S.page<=1);
  document.getElementById('pg-last').disabled=document.getElementById('pg-next').disabled=(S.page>=pages);
}
function gotoPage(n){S.page=n;renderTable();document.querySelector('.wrap').scrollTop=0;}
function wirePager(){
  document.getElementById('pg-first').onclick=()=>gotoPage(1);
  document.getElementById('pg-prev').onclick=()=>gotoPage(S.page-1);
  document.getElementById('pg-next').onclick=()=>gotoPage(S.page+1);
  document.getElementById('pg-last').onclick=()=>gotoPage(1e9);
  document.getElementById('pg-size').onchange=e=>{S.pageSize=e.target.value;S.page=1;renderTable();};
}
'''
if anc5 in h:
    h=h.replace(anc5,pager_fns+anc5); ok+=1; print("ok: pager functions")
else: print("WARN: renderStats anchor missing")

# 6) any filter/search/sort change resets to page 1: applyView sets page=1
anc6="  VIEW=rows;\n  renderStats(); renderTable();"
if anc6 in h:
    h=h.replace(anc6,"  VIEW=rows;\n  if(S._keepPage){S._keepPage=false;}else{S.page=1;}\n  renderStats(); renderTable();"); ok+=1; print("ok: reset-to-page-1")
else: print("WARN: applyView tail missing")

# 7) call wirePager at boot (after loadGroups(); load();)
if "wirePager();" not in h:
    h=h.replace("loadGroups();","wirePager();\nloadGroups();"); ok+=1; print("ok: boot wiring")

open(f,'w').write(h); print("done,",ok,"changes")
