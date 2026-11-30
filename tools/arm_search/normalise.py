"""Split a landed candidate into BASE (arm bodies without the searched local declarations) + STATE json for search.py.
usage: python tools/arm_search/normalise.py CAND.c BASE_OUT.c STATE_OUT.json"""
import sys,re,json
N=chr(10)
DECL=[('i','s32 i;'),('k','s32 k;'),('j','s32 j;'),('alpha','u32 alpha;'),('stepStart','s16 stepStart;'),('stepEnd','s16 stepEnd;'),
      ('count','s8 count;'),('done','s8 done;'),('cell','YMapSpriteCell *cell;'),('sprite','MaestroRenderNode* sprite;'),
      ('raster','RwRaster* raster;'),('position','YajimaVec2 position;'),('visible','s8 visible;'),('last','s8 last;')]
rev={d:n for n,d in DECL}
t=open(sys.argv[1]).read(); L=t.split(N)
hdr=[i for i,l in enumerate(L) if l=='{'][0]
sw=[i for i in range(hdr,len(L)) if L[i].startswith('    switch (')][0]
labels=[i for i in range(sw+2,len(L)) if re.match(r'^    (case \d+:|default:)\s*$',L[i])]
end=[i for i in range(len(L)-1,sw,-1) if L[i]=='    }'][0]
out=L[:sw+2]; state=[]
for idx,li in enumerate(labels):
    nxt=labels[idx+1] if idx+1<len(labels) else end
    body=L[li+1:nxt]; out.append(L[li]); st=[]
    if len(body)>1 and body[0]=='    {':
        k=1
        while k<len(body) and body[k].strip() in rev and body[k].startswith('        ') and not body[k].startswith('         '):
            st.append(rev[body[k].strip()]); k+=1
        body=[body[0]]+body[k:]
        # arms that the search wrapped itself (no original brace): unwrap when the matching closing brace is last line
    out.extend(body); state.append(st)
out.extend(L[end:])
open(sys.argv[2],'w').write(N.join(out)); json.dump(state,open(sys.argv[3],'w'))
print(sum(1 for s in state if s),'arms with searched locals')
