import re,sys,os,requests
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0 (X11; Linux x86_64)"})
g,uid,out=sys.argv[1:4]; s.get(g)
u=s.post(g+"/file/"+uid,params={"source":"view_game","as_props":"1","after_download_lightbox":"true"}).json()["url"]
with s.get(u,stream=True) as r:
    r.raise_for_status()
    with open(out,"wb") as f:
        for c in r.iter_content(1<<20): f.write(c)
print(out,os.path.getsize(out))
