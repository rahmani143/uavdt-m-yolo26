from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re
r=Path('uavdt-m-yolo26/manuscript')
source=r/'ieee'
out=r/'ieee_six_page'
s=(source/'main.tex').read_text(encoding='utf-8')
parts=re.split(r'(\\section\{[^}]+\})',s)
head=parts[0]
sections={parts[i]:parts[i+1].strip() for i in range(1,len(parts),2)}
get=lambda n:sections[r'\section{'+n+'}']
results=get('Results')
figures={}
for m in re.finditer(r'\\begin\{figure\*?\}.*?\\end\{figure\*?\}',results,re.S):
    label=re.search(r'\\label\{(fig:f\d+)\}',m[0])[1]
    figures[label]=m[0]
def fig(i,h):
    return figures[f'fig:f{i}'].replace('.36',str(h)).replace('}[t]','}[!t]')
results=re.sub(r'\\begin\{(?:figure|table)\*?\}.*?\\end\{(?:figure|table)\*?\}', '',results,flags=re.S)
blocks=re.split(r'\\subsection\{[^}]+\}',results)
recall, merge, diagnostic=map(str.strip,blocks[1:])
recall=re.sub(r' \(Table~\\ref\{tab:t1\} and Figs',r' (Figs',recall)
merge=merge.replace(r' (Table~\ref{tab:t2})','').replace(r' (Fig.~\ref{fig:f5})','')
before, paired=recall.split('At operating points selected separately',1)
before=before.replace(r' (Fig.~\ref{fig:f3})','')
diag1,diag2=diagnostic.split('Lowering the threshold',1)
diag2,diag3=diag2.split('Among the 54,496',1)
diag3,aug=diag3.split('The exploratory zoom-out run',1)
def sub(t,body):return '\\subsection{'+t+'}\n'+body.strip()
def section(t,body):return '\\section{'+t+'}\n'+body.strip()
compact_results='\n\n'.join([
sub('Recall at Comparable False-Positive Rates and Latency',before+'\n\n'+fig(1,.24)+'\n'+fig(2,.23)),
sub('Paired Recall Differences and M0501 Check', 'At operating points selected separately'+paired+r' Figure~\ref{fig:f3} shows the paired differences.'+'\n\n'+fig(3,.22)),
sub('Vehicle Size and Altitude',diag1+'\n\n'+fig(6,.23)),
sub('SAHI Merge Ablation',merge+'\n\n'+fig(4,.24)),
sub('Confidence Sweep and Miss Analysis','Lowering the threshold'+diag2+'Among the 54,496'+diag3+'\n\n'+fig(7,.19)+'\n'+fig(8,.20)),
sub('Exploratory Scale Augmentation','The exploratory zoom-out run'+aug)
])
refs=s[s.index(r'\begin{thebibliography}'):]
discussion=get('Discussion').split('\n\n')
limitations=get('Limitations').split('\n\n')
tail='\n\n'.join([section('Discussion and Limitations',discussion[1]+'\n\n'+limitations[1]+'\n\n'+limitations[2]+'\n\n'+limitations[3]),section('Conclusion',get('Conclusion')),section('Reproducibility',get('Reproducibility').split(r'\FloatBarrier')[0]),refs])
front=head+'\n\n'+'\n\n'.join(section(n,get(n)) for n in ('Introduction','Related Work','Methods'))
new=front+'\n\n'+section('Results',compact_results)+'\n\n\\FloatBarrier\n'+tail
new=new.replace(r'\usepackage[hidelinks]{hyperref}',r'\usepackage[hidelinks]{hyperref}'+'\n'+r'\setcounter{topnumber}{3}'+ '\n'+r'\setcounter{dbltopnumber}{2}')
labels=set(re.findall(r'\\label\{([^}]+)\}',new))
assert set(re.findall(r'\\ref\{([^}]+)\}',new)) <= labels
names=re.findall(r'\\includegraphics\[[^\]]+\]\{([^}]+)\}',new)
assert len(names)==7
for n in names:
 p=out/n
 p.parent.mkdir(exist_ok=True)
 p.write_bytes((source/n).read_bytes())
(out/'main.tex').write_text(new,encoding='utf-8')
notes='''IEEE six-page target
Compile main.tex with pdfLaTeX. Figures are inserted in the corresponding Results subsections.
Retained: pooled operating curves, latency, paired recall intervals, size-by-altitude, SAHI merge ablation, confidence sweep, and miss breakdown.
Qualitative overlays still require prediction box export. The block-length, per-sequence, SAHI Pareto, size/crowding, and zoom-out charts remain available in the original figure set. Their key findings are included in text where relevant.
'''
(out/'README.txt').write_text(notes,encoding='utf-8')
with ZipFile(r/'uavdt_m_ieee_six_page.zip','w',ZIP_DEFLATED) as z:
 for n in ['main.tex','README.txt',*names]:z.write(out/n,n)
 print(z.namelist())
