"""Gate existing hover effects by input capability, preserving other selectors."""
import re
def _tokens(text,delimiter):
    quote=None;comment=False;depth=0;i=0
    while i<len(text):
        char=text[i]
        if comment:
            if text[i:i+2]=='*/':comment=False;i+=2;continue
        elif quote:
            if char=='\\':i+=2;continue
            if char==quote:quote=None
        elif text[i:i+2]=='/*':comment=True;i+=2;continue
        elif char in ('"',"'"):quote=char
        elif char=='(':depth+=1
        elif char==')':depth-=1
        elif depth==0 and char in delimiter:yield i,char
        i+=1

def _selectors(text):
    start=0;out=[]
    for i,char in _tokens(text,','):out.append(text[start:i]);start=i+1
    out.append(text[start:]);return out

def gate_hover(css):
    tokens=list(_tokens(css,'{}'));position=0;index=0;out=[]
    while index<len(tokens):
        opening,kind=tokens[index]
        if kind!='{':index+=1;continue
        depth=1;end=index+1
        while end<len(tokens) and depth:
            depth+=1 if tokens[end][1]=='{' else -1;end+=1
        if depth:raise ValueError('Unbalanced stylesheet')
        closing=tokens[end-1][0];head=css[position:opening];body=css[opening+1:closing]
        clean=re.sub(r'/\*[\s\S]*?\*/','',head).lstrip()
        if clean.startswith(('@media','@supports','@layer','@container')):
            out.append(head+'{'+gate_hover(body)+'}')
        elif clean.startswith('@'):
            out.append(head+'{'+body+'}')
        elif ':hover' in head:
            selectors=_selectors(head);hover=[s for s in selectors if ':hover' in s];rest=[s for s in selectors if ':hover' not in s]
            if rest:out.append(','.join(rest)+'{'+body+'}')
            out.append('@media (hover: hover) and (pointer: fine){'+','.join(hover)+'{'+body+'}}')
        else:out.append(head+'{'+body+'}')
        position=closing+1;index=end
    out.append(css[position:]);return ''.join(out)
