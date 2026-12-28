#!/usr/bin/env python3
"""userpage.py [FOLDER...] : keeps a game page to what a player needs. No scene descriptions, no comparison with the Dreamcast
version, no story of how it was built. Build notes go to source/BUILD.md. Without folders: every game page. Run it on any new page."""
import re,sys,glob,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DROP_DETAILS=re.compile(r'New in|differs|left out|can.t do|smaller|simpler|one picture has|different',re.I)
DROP=re.compile(r'\[Dreamcast version\]|[Dd]reamcast version.s own|(?:on|than|as) the Dreamcast(?:\'s)?\b(?! (?:itself|VMU))|\(Dreamcast:|By calculation|is a calculation|We estimate|by the same method|graphics chip isn.t in|loudness|Nobody has listened to (?:it|version \d+|its sound) ?(?:yet)?\b|Two builds|LUFS|got quieter|It is the same number as in version|The number, the pictures and the length are the same as before|In the new look|[Ii]n version \d+ it was|That happens with version|film of version|That version was built|test version that draws|The source is in the folder|This was found with|The number and the version stay|so its numbers can.t be compared|^This is our \[PC')
KEEP_SCENE=re.compile(r'few pictures|don.t mean|watch shows|takes? longer|pictures are left out|terminal|flash',re.I)
def sentences(s): return re.split(r'(?<=[.!?])\s+(?=[A-Z*\[])|(?<=[.!?]\*\*)\s+(?=[A-Z*\[])',s)
def prose(body,ver,name):
    out=[]
    for block in re.split(r'\n\s*\n',body.strip('\n')):
        if not block.strip(): continue
        if block.lstrip().startswith(('|','```','![','#','<')): out.append(block); continue
        items=[]
        for item in re.split(r'\n(?=- |\d+\. )',block):
            m=re.match(r'(- |\d+\. )',item); mark=m[1] if m else ''; txt=item[len(mark):]
            keep=[]; lines=False
            for s in sentences(' '.join(l.strip() for l in txt.split('\n'))):
                old=re.search(r'Version (\d+) (?:ran|needed|had|scored)\b',s)
                if DROP.search(s) or (re.search(r'by (?:our )?calculation',s) and not re.search(r'too (?:heavy|slow)',s)) or (old and ver and old[1]!=ver): continue
                keep.append(s)
            if keep: items.append(mark+' '.join(keep))
        if items: out.append('\n'.join(items))
    return '\n\n'.join(out)
def clean(path):
    t=open(path).read(); d=os.path.dirname(path)
    ver=(re.search(r'^# .*, version (\d+)',t)or[0,''])[1]; name=(re.search(r'^# (.*?) Benchmark',t)or[0,''])[1]
    # build notes move next to the source
    build=[]
    def take(m): build.append(m[1].strip()); return ''
    if os.path.isdir(d+'/source'):
        t=re.sub(r'(?s)<details>\s*<summary><b>Build</b></summary>(.*?)</details>\n*',take,t)
        t=re.sub(r'(?s)(?m)^## Build\n(.*?)(?=^## |\Z)',take,t)
    t=re.sub(r'(?s)<details>\s*<summary><b>(.*?)</b></summary>.*?</details>\n*',lambda m:'' if DROP_DETAILS.search(m[1]) else m[0],t)
    parts=re.split(r'(?m)^(## .*)\n',t); head=parts[0]; secs=[[parts[i],parts[i+1]] for i in range(1,len(parts),2)]
    extra=[]
    for h,b in secs:
        if h=='## The scenes':
            for s in sentences(' '.join(l for l in b.split('\n') if l and not l.startswith(('|','-','<')))):
                if KEEP_SCENE.search(s) and not DROP.search(s): extra.append(s.strip())
    secs=[s for s in secs if s[0]!='## The scenes' and not s[0].startswith('## What is different from the Dreamcast')]
    # intro: everything up to the pictures
    h=head.split('\n\n'); title,nav=h[0],h[1]; rest='\n\n'.join(h[2:])
    rest=prose(rest,ver,name)
    o=title+'\n\n'+nav+'\n\n'+rest+'\n'
    for h,b in secs:
        if h!='## License': b=prose(b,ver,name)
        if h=='## The result page' and extra: b+='\n\n'+' '.join(dict.fromkeys(extra))
        if h=='## Checked': h='## Where it runs'
        if h=='## Where it runs' and not b.strip(): b='Not run on a handheld yet.'
        o+='\n%s\n\n%s\n'%(h,b.strip('\n'))
    o=re.sub(r'\n{3,}','\n\n',o)
    if build:
        p=d+'/source/BUILD.md'
        open(p,'w').write('# Build\n\n'+'\n\n'.join(build)+'\n')
    open(path,'w').write(o)
if __name__=='__main__':
    for f in ([os.path.join(a,'README.md') for a in sys.argv[1:]] or sorted(glob.glob(ROOT+'/*/*/README.md'))): clean(f)
