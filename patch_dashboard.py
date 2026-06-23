# Applies two changes to index.html in place:
#  1) recipient dropdown uses last-name display labels (value stays full group)
#  2) mobile devices load a capped row set so Safari doesn't crash
import re, sys
f = 'index.html'
h = open(f).read()

# --- 1: loadGroups uses {recipient_group, display} ---
old_lg = """async function loadGroups(){
  const { data } = await db.rpc('get_recipient_groups');
  if(data) fill('#f-group','All recipients', data.map(d=>d.recipient_group||d).filter(Boolean));
}"""
new_lg = """async function loadGroups(){
  const { data } = await db.rpc('get_recipient_groups');
  if(!data) return;
  const el=document.querySelector('#f-group'); const cur=el.value;
  el.innerHTML='<option value="">All recipients</option>'+
    data.filter(d=>d.recipient_group).map(d=>
      `<option value="${esc(d.recipient_group)}">${esc(d.display||d.recipient_group)}</option>`).join('');
  el.value=cur;
}"""
if old_lg in h: h = h.replace(old_lg, new_lg); print("ok: loadGroups relabeled")
else: print("WARN: loadGroups block not found (already patched?)")

# --- 2: mobile row cap ---
old_lim = "    p_sort: 'total', p_limit: 30000, p_offset: 0"
new_lim = "    p_sort: 'total', p_limit: (/iPhone|iPad|Android/i.test(navigator.userAgent)?1500:30000), p_offset: 0"
if old_lim in h: h = h.replace(old_lim, new_lim); print("ok: mobile row cap added")
else: print("WARN: p_limit line not found (already patched?)")

open(f,'w').write(h)
print("done")
