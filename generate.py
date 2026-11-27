import json, os, urllib.request, html
from pathlib import Path
ROOT=Path(__file__).resolve().parent
USER='parasattt'
def api(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-readme'}
    if os.getenv('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path,headers=headers),timeout=30) as r: return json.load(r)
def stats():
    p=api('/users/'+USER); repos=[]; page=1
    while True:
        batch=api(f'/users/{USER}/repos?per_page=100&page={page}&type=owner'); repos+=batch
        if len(batch)<100: break
        page+=1
    return str(p['public_repos']),str(p['followers']),str(sum(r['stargazers_count'] for r in repos))
if __name__=='__main__':
    try: repos,followers,stars=stats()
    except Exception:
        if os.getenv('GITHUB_ACTIONS'): raise
        repos=followers=stars='Pending'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="570" viewBox="0 0 940 570">','<rect width="940" height="570" rx="12" fill="#161b22"/>','<g font-family="monospace" font-size="13" xml:space="preserve">']
    def t(x,y,s,c='#c9d1d9',size=13): parts.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}">{html.escape(s)}</text>')
    for i,line in enumerate((ROOT/'avatar.txt').read_text().splitlines()): t(18,49+i*15,line,'#c9d1d9',12)
    x=380
    t(x,48,'parasattt@github','#79c0ff',17); t(x,68,'─'*62,'#484f58')
    def row(y,label,value):
        t(x,y,label,'#ffa657'); t(x+len(label)*7.8,y,'·'*max(1,23-len(label)),'#484f58'); t(x+185,y,value,'#a5d6ff')
    for i,(k,v) in enumerate([('Name:','Parassat Dauletbai'),('Role:','iOS Developer'),('OS:','macOS'),('IDE:','Xcode, VS Code'),('Languages:','Swift, Java, Python'),('Tools:','Git, GitHub'),('Hobbies:','AI, Gaming, Football')]): row(91+i*25,k,v)
    t(x,291,'Contact ─────────────────────────────────────────','#c9d1d9'); row(316,'Email:','parasat.dauetbai@gmail.com'); row(341,'Phone:','87713823520'); row(366,'LinkedIn:','parassat-dauletbai-6953bb390')
    t(x,411,'GitHub Stats ────────────────────────────────────'); row(436,'Public repositories:',repos); row(461,'Stars:',stars); row(486,'Followers:',followers); t(x,528,'$ always learning, always building.','#7ee787')
    parts.append('</g></svg>'); (ROOT/'profile.svg').write_text('\n'.join(parts))
