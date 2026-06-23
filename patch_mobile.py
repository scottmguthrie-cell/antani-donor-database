# Mobile #1: load ALL donors on mobile (no cap) but start with the heavy year
# grid collapsed (toggle still works). Desktop unchanged.
f='index.html'; h=open(f).read()
ok=0

# detect mobile once, near the state object
anchor="            years:true, sort:'total', dir:'desc' };"
if anchor in h:
    repl=("            years:true, sort:'total', dir:'desc' };\n"
          "const IS_MOBILE=/iPhone|iPad|iPod|Android/i.test(navigator.userAgent);\n"
          "if(IS_MOBILE) S.years=false;")
    h=h.replace(anchor,repl); ok+=1; print("ok: mobile flag + default year-off")
else: print("WARN: state anchor not found")

# remove the row cap (load everything on mobile now that grid is off)
cap_new="    p_sort: 'total', p_limit: (/iPhone|iPad|Android/i.test(navigator.userAgent)?1500:30000), p_offset: 0"
cap_old="    p_sort: 'total', p_limit: 30000, p_offset: 0"
if cap_new in h:
    h=h.replace(cap_new,"    p_sort: 'total', p_limit: 30000, p_offset: 0"); ok+=1; print("ok: mobile cap removed (loads all)")
elif cap_old in h:
    print("note: cap already 30000 (no mobile cap present)"); ok+=1
else: print("WARN: p_limit line not found")

# make the year-columns toggle button reflect the off state on mobile at load
btn='<span class="tog on" id="t-years">⊞ Year columns</span>'
if btn in h:
    repl=('<span class="tog on" id="t-years">⊞ Year columns</span>\n'
          '  <script>if(/iPhone|iPad|iPod|Android/i.test(navigator.userAgent)){var _ty=document.getElementById("t-years"); if(_ty) _ty.classList.remove("on");}</script>')
    h=h.replace(btn,repl); ok+=1; print("ok: toggle button shows off on mobile")
else: print("WARN: t-years button not found")

open(f,'w').write(h)
print("done,",ok,"changes")
