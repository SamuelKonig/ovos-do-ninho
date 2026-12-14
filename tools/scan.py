import re,json,sys
def scan_js(js):
    """yield (start,end,text) for literal text parts of JS strings (template parts split at ${})"""
    out=[];i=0;n=len(js)
    stack=[]  # for template nesting: each entry = brace depth counter
    def skip_regex_ok(prev):return prev in '(,=:[!&|?{};+-*%<>~^' or prev==''
    prev=''
    while i<n:
        c=js[i]
        if c=='/' and i+1<n and js[i+1]=='/':
            j=js.find('\n',i); i=n if j<0 else j; continue
        if c=='/' and i+1<n and js[i+1]=='*':
            j=js.find('*/',i+2); i=j+2; continue
        if c in '\'"':
            j=i+1
            while js[j]!=c:
                if js[j]=='\\': j+=1
                j+=1
            out.append((i+1,j,js[i+1:j],c)); i=j+1; prev='a'; continue
        if c=='`' or (c=='}' and stack and stack[-1]==0):
            if c=='}': stack.pop()
            j=i+1;start=j
            while True:
                if js[j]=='\\': j+=2; continue
                if js[j]=='`':
                    out.append((start,j,js[start:j],'`')); i=j+1; break
                if js[j]=='$' and js[j+1]=='{':
                    out.append((start,j,js[start:j],'`')); stack.append(0); i=j+2; break
                j+=1
            prev='a';continue
        if c=='{' and stack: stack[-1]+=1
        elif c=='}' and stack: stack[-1]-=1
        if c=='/' and skip_regex_ok(prev):
            # regex literal
            j=i+1;cls=False
            while j<n:
                if js[j]=='\\': j+=2; continue
                if js[j]=='[': cls=True
                elif js[j]==']': cls=False
                elif js[j]=='/' and not cls: break
                elif js[j]=='\n': break
                j+=1
            i=j+1; prev='a'; continue
        if not c.isspace(): prev=c
        i+=1
    return out
if __name__=='__main__':
    s=open(sys.argv[1]).read()
    a=s.rindex('<script>')+8;b=s.rindex('</script>')
    js=s[a:b]
    parts=scan_js(js)
    cand={}
    for st,en,t,q in parts:
        if re.search(r'[A-Za-zÀ-ú]{2,}',t) and (re.search(r'[À-ú]',t) or re.search(r'[a-zà-ú]{2,} ',t) or re.search(r' [a-zà-ú]{2,}',t) or re.fullmatch(r'[A-ZÀ-Ú][a-zà-ú]{2,}.*',t) or re.fullmatch(r'[A-ZÀ-Ú ]{4,}.*',t)):
            if re.search(r'^(rgba?\(|#|\d+px|[a-z-]+:[^ ]|M\d|[\w.-]+\.(js|png|woff2))',t):continue
            cand[t]=cand.get(t,0)+1
    json.dump(cand,open('/home/claude/i18n/cand.json','w'),ensure_ascii=False,indent=0)
    print(len(parts),len(cand))
