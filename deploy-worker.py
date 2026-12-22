#!/usr/bin/env python3
"""把 index.html（历史上的今天）部署到 Cloudflare Worker feiyang88-game（feiyang88.cv 托管）。
/today.json 由 Worker 实时拉取 feiyang-loc-site 仓库每日更新的 today.json（边缘缓存1小时），
拉取失败时回退到部署时内嵌的 today.json 副本。"""
import base64, json, pathlib, subprocess, sys
here = pathlib.Path(__file__).parent
html = (here / "index.html").read_bytes()
fallback = (here / "today.json").read_text(encoding="utf-8")
b64 = base64.b64encode(html).decode()
script = f'''const B=Uint8Array.from(atob("{b64}"),c=>c.charCodeAt(0));
const FALLBACK={json.dumps(fallback)};
export default {{ async fetch(req) {{
  const u=new URL(req.url);
  if(u.pathname==="/today.json") {{
    try {{
      const r=await fetch("https://raw.githubusercontent.com/yuex88/feiyang-loc-site/main/today.json",{{cf:{{cacheTtl:3600,cacheEverything:true}}}});
      if(r.ok) return new Response(await r.text(),{{headers:{{"content-type":"application/json; charset=utf-8","cache-control":"public, max-age=3600"}}}});
    }} catch(e) {{}}
    return new Response(FALLBACK,{{headers:{{"content-type":"application/json; charset=utf-8","cache-control":"public, max-age=300"}}}});
  }}
  if(u.pathname!=="/"&&u.pathname!=="/index.html") return Response.redirect(u.origin+"/",302);
  return new Response(B,{{headers:{{"content-type":"text/html; charset=utf-8","cache-control":"public, max-age=3600, stale-while-revalidate=86400"}}}});
}} }};'''
code = f'''async () => {{
 const script = {json.dumps(script)};
 const form=new FormData();
 form.append("metadata", new Blob([JSON.stringify({{main_module:"worker.js",compatibility_date:"2026-01-01"}})],{{type:"application/json"}}));
 form.append("worker.js", new Blob([script],{{type:"application/javascript+module"}}),"worker.js");
 const r=await cloudflare.request({{method:"PUT",path:`/accounts/${{accountId}}/workers/scripts/feiyang88-game`,body:form}});
 return {{success:r.success}};
}}'''
args = pathlib.Path("/tmp/cf-worker-args.json")
args.write_text(json.dumps({"code": code}))
r = subprocess.run(["/opt/hatch/bin/cloudflare","execute","--arguments-json",args.read_text()],capture_output=True,text=True)
print(r.stdout[-500:], r.stderr[-200:], file=sys.stderr)
