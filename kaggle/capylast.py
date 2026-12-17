import json,os,sys,urllib.request
K=os.environ["CAPY_API_KEY"]
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"Authorization":"Bearer "+K}),timeout=60))
for line in open(os.path.expanduser("~/Projects/context-rot/results/" + os.environ.get("EXP","exp8cpu") + "/threads.txt")):
    s,t=line.split(); st=get(f"https://api.capy.ai/api/v1/threads/{t}")["status"]
    items=[];cur=None
    while True:
        d=get(f"https://api.capy.ai/api/v1/threads/{t}/messages?limit=100"+(f"&after={cur}" if cur else ""))
        items+=d["items"]; cur=d.get("cursor")
        if not cur or not d["items"]: break
    a=[m for m in items if m["source"]=="assistant"]; txt=a[-1]["text"] if a else ""
    open(os.path.expanduser(f"~/Projects/context-rot/results/" + os.environ.get("EXP","exp8cpu") + f"/shard{s}.md"),"w").write(txt)
    print(s,st,len(items),a[-1]["createdAt"] if a else "",txt[:300].replace("\n"," | "))
