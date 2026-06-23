# Replaces the exportPDF() function in index.html with a robust layout that
# (a) keeps the total in a flex header next to the name (never pushed off-page),
# (b) wraps the year list full-width, (c) tightens spacing.
import re
f = 'index.html'
h = open(f).read()

new_fn = r'''function exportPDF(){
  const rows=VIEW.map((r,i)=>{
    const yrs=YEARS.filter(y=>r.by_year[y]).map(y=>`${y}: ${usd(r.by_year[y])}`).join('  ·  ');
    const meta=esc([ (r.address?r.address+', ':'')+esc(r.city)+', '+esc(r.state)+' '+esc(r.zip),
                     r.employer, r.occupation ].filter(Boolean).join('  ·  '));
    const split=(+r.fec_total>0&&+r.oh_total>0)?`  ·  FED ${usd(r.fec_total)} · OH ${usd(r.oh_total)}`:'';
    return `<div class="d">
      <div class="top"><span class="rk">#${i+1}</span><span class="nm">${esc(r.first_name)} ${esc(r.last_name)}</span><span class="tt">${usd(r.total)}</span></div>
      <div class="meta">${meta}</div>
      <div class="yr">${yrs}</div>
      <div class="ct">${r.num_contribs} contribution${r.num_contribs!=1?'s':''}${split}</div>
    </div>`;
  }).join('');
  const tot=VIEW.reduce((s,r)=>s+ +r.total,0), ct=VIEW.reduce((s,r)=>s+ +r.num_contribs,0);
  const filt=[S.group&&('Recipient: '+S.group),S.source&&('Source: '+S.source),S.zip&&('ZIP: '+S.zip),
    S.industry&&('Industry: '+S.industry),S.mega&&'Mega \u2265 $100K',S.search&&('Search: '+S.search)]
    .filter(Boolean).join('  ·  ')||'All target committees · Federal + Ohio';
  const w=window.open('','_blank');
  w.document.write(`<!DOCTYPE html><html><head><meta charset=utf-8><title>Itemized Donor Report</title>
  <style>
   @page{size:letter;margin:.5in}
   body{font-family:-apple-system,Helvetica,Arial,sans-serif;color:#1a1a1a;font-size:11px;margin:0}
   .h{border-bottom:2px solid #0e1016;padding-bottom:10px;margin-bottom:12px}
   .wm{font-weight:700;font-size:18px;letter-spacing:2px}.wm b{color:#c9962f}
   .ti{font-size:12px;color:#555;margin-top:2px}
   .mt{margin-top:7px;font-size:10.5px}.mt b{color:#000}
   .fl{margin-top:4px;font-size:9.5px;color:#666}
   .d{padding:5px 0;border-bottom:1px solid #e2e2e2;break-inside:avoid;page-break-inside:avoid}
   .top{display:flex;align-items:baseline;gap:8px}
   .rk{font-weight:700;color:#c9962f;font-size:12px;min-width:28px}
   .nm{font-weight:600;font-size:12px;flex:1}
   .tt{font-weight:700;font-size:13px;color:#0e1016;white-space:nowrap}
   .meta{color:#666;font-size:9px;margin:1px 0 0 28px;text-transform:uppercase}
   .yr{font-size:9px;color:#3a3a3a;margin:3px 0 0 28px;line-height:1.55}
   .ct{font-size:9px;color:#888;margin:2px 0 0 28px}
   @media print{.np{display:none}}
   .np{position:fixed;top:10px;right:10px;background:#0e1016;color:#fff;border:0;padding:8px 14px;border-radius:6px;cursor:pointer}
  </style></head><body>
  <button class="np" onclick="window.print()">Save as PDF</button>
  <div class="h"><div class="wm">ITEMIZED<b>.</b> <span style="font-weight:400;font-size:13px;color:#555">Donor Intelligence</span></div>
  <div class="ti">Individual Contributors · sorted by total · 2008–2026</div>
  <div class="mt"><b>${VIEW.length.toLocaleString()}</b> donors · <b>${usd(tot)}</b> total · <b>${ct.toLocaleString()}</b> contributions · Generated ${new Date().toLocaleDateString('en-US',{year:'numeric',month:'long',day:'numeric'})}</div>
  <div class="fl">${esc(filt)}</div></div>${rows}</body></html>`);
  w.document.close();
}'''

# match from 'function exportPDF(){' up to the line '}' immediately before '// ---------- wiring ----------'
pat = re.compile(r'function exportPDF\(\)\{.*?\n\}\n(?=\n// ---------- wiring)', re.S)
if pat.search(h):
    h = pat.sub(lambda m: new_fn+chr(10), h)
    open(f,'w').write(h)
    print("ok: exportPDF replaced")
else:
    print("WARN: exportPDF block not found - paste the file and I'll adjust")
