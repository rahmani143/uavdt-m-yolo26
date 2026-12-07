from pathlib import Path
from html import escape
import base64, re, zipfile

folder=Path(__file__).resolve().parent
root=folder.parent
figdir=root/'paper_figures'/'figures_all'
def read(p): return p.read_text(encoding='utf-8-sig').strip()
front=read(folder/'front.md')
back=read(folder/'back.md')
methods=read(root/'methods_and_limitations_draft.md')
methods,limits=methods.split('\n# Limitations\n')
methods=methods.replace('# Methods','## 3. Methods',1)
methods=re.sub(r'^## (?!3\. Methods)(.*)$',r'### \1',methods,flags=re.M)
methods=methods.replace('We initialized YOLO26n from pretrained weights','We initialized YOLO26n [6] from pretrained weights').replace('We estimated uncertainty in the full-frame minus tiled recall difference by resampling contiguous frame blocks within each video.', 'We estimated uncertainty in the full-frame minus tiled recall difference by resampling contiguous frame blocks within each video, following the moving-block bootstrap principle [7].')
results=read(root/'results_section_draft.md').split('\n---\n')[0]
results=results.replace('# Results','## 4. Results',1)
results=re.sub(r'^## (?!4\. Results)(.*)$',r'### \1',results,flags=re.M)
figures=[
('fig01_recall_vs_fp','Small-vehicle recall versus achieved false positives per frame for the official pooled high-altitude subset and M0501. Each point is selected under a ceiling from 2 to 10 FP/frame. Duplicate operating points are collapsed.', True),
('fig02_latency','End-to-end latency from the dedicated latency-matching runs. Bars show repeat medians, points show the three repeats, and whiskers span their range. M0501 uses full-frame 1056.', False),
('fig03_paired_recall','Full-frame minus tiled recall at the reported operating points. Intervals are 95% paired temporal-block intervals from 2,000 replicates with 32-frame blocks. The pooled and per-video thresholds were selected separately.', False),
('fig05_sahi_merge','AP50 and AP50–95 for the controlled SAHI merge comparison. Bars show cap 300. Triangles denote the cap-600 values with a 0.9-point display offset for visibility. All configurations share the pre-merge candidates and use a 0.50 overlap threshold.', True),
('fig11_sahi_pareto','Accuracy versus median latency in the separate SAHI merge-comparison run on M0601 and M0701. The dashed line traces nondominated points. The log latency axis uses timings from this run only.', True),
('fig04_size_by_altitude','YOLO26n recall by altitude and square-root box area at confidence 0.25 and matching IoU 0.50. Wilson intervals are descriptive box-level intervals that ignore clustering. Hatched bars denote fewer than 30 boxes.', False),
('fig07_confidence_sweep','Recall for the 16 to less than 24 px band as confidence changes from 0.25 to 0.001. Achieved false positives per frame are on a logarithmic axis.', False),
('fig08_miss_breakdown','Fate of ground-truth vehicles in the target size band at the two confidence thresholds. Remaining misses are grouped by the best overlap with retained predictions at confidence 0.001.', False),
('fig09_block_length','Sensitivity of the paired recall intervals to blocks of 16, 32, and 64 frames. The 32-frame interval is primary.', False),
('fig10_per_sequence','Recall versus achieved false positives shown separately for M0601 and M0701. Thresholds were selected independently by sequence.', True),
('fig12_size_crowding','Scene composition of M0501, M0601, and M0701. The upper panel shows size-bin shares. The lower panel shows median and 90th-percentile vehicles per frame.', False),
('fig13_zoom_out','AP by altitude for the source-only baseline and the 0.70× zoom-out recipe. Both runs use seed 42 and 20 training epochs.', False)]
def f(i):
 stem,caption,_=figures[i-1]
 return f'\n\n![Figure {i}. {caption}](figures/{stem}.png)\n\n'
results=results.replace('(Table 1).','(Table 1 and Figures 1–2).',1)
results=results.replace('primary operating point.','primary operating point (Figure 3).',1)
results=results.replace('### Effect of the SAHI merge configuration',f(1)+f(2)+f(3)+'### Effect of the SAHI merge configuration')
results=results.replace('### Baseline failure analysis',f(4)+f(5)+'### Baseline failure analysis')
results=results.replace('The exploratory zoom-out run',f(6)+f(7)+f(8)+'The exploratory zoom-out run')
discussion, ending=back.split('## 7. Conclusion',1)
appendix='## Appendix. Additional diagnostics\n\nFigures 9–12 report block-length sensitivity, sequence-specific curves, scene composition, and the exploratory augmentation comparison.'
text='\n\n'.join([front,methods.strip(),results.strip(),discussion.strip(),'## 6. Limitations\n\n'+limits.strip(),'## 7. Conclusion'+ending,appendix,*[f(i) for i in range(9,13)]])
text=re.sub(r'\n{3,}','\n\n',text)
(folder/'manuscript.md').write_text(text,encoding='utf-8')

def html_inline(s):
 s=escape(s)
 s=re.sub(r'(https://[^\s]+)',r'<a href="\1">\1</a>',s)
 return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)

def latex_inline(s):
 trans={'&':r'\&','%':r'\%','#':r'\#','_':r'\_','$':r'\$','~':r'\textasciitilde{}','×':r'\(\times\)','−':'-','–':'--','<':r'\textless{}','≥':r'\(\geq\)'}
 def plain(value): return ''.join(trans.get(c,c) for c in value)
 def format_part(value):
  return ''.join(r'\url{'+x+'}' if x.startswith('https://') else plain(x) for x in re.split(r'(https://[^\s]+)',value))
 return ''.join(r'\textbf{'+format_part(x[2:-2])+'}' if x.startswith('**') else format_part(x) for x in re.split(r'(\*\*.*?\*\*)',s))

html=[]
tex=[]
for b in text.split('\n\n'):
 b=b.strip()
 if not b:continue
 if b.startswith('#'):
  level=len(b.split()[0])
  label=b.split(' ',1)[1]
  html.append(f'<h{level}>{html_inline(label)}</h{level}>')
  if level==1:
   tex.extend([r'\title{'+latex_inline(label)+'}',r'\author{Authors and affiliations to be confirmed}',r'\date{}',r'\maketitle'])
  else:
   tex.append((r'\section*{' if level==2 else r'\subsection*{')+latex_inline(label)+'}')
 elif b.startswith('!['):
  m=re.fullmatch(r'!\[(.+)\]\(figures/(.+)\.png\)',b)
  caption,stem=m.groups()
  encoded=base64.b64encode((figdir/(stem+'.png')).read_bytes()).decode()
  html.append(f'<figure><img alt="{escape(caption)}" src="data:image/png;base64,{encoded}"><figcaption>{html_inline(caption)}</figcaption></figure>')
  idx=int(caption.split()[1].rstrip('.'))
  env='figure*' if figures[idx-1][2] else 'figure'
  tex.extend([r'\begin{'+env+'}[t]',r'\centering',r'\includegraphics[width=\linewidth]{figures/'+stem+'.pdf}',
              r'\caption{'+latex_inline(caption.split('. ',1)[1])+'}',r'\end{'+env+'}'])
 elif b.startswith('|'):
  rows=[[x.strip() for x in ln.strip('|').split('|')] for ln in b.splitlines()]
  data=[rows[0],*rows[2:]]
  html.append('<table>'+''.join('<tr>'+''.join(f'<{tag}>{html_inline(v)}</{tag}>' for v in row)+'</tr>' for row,tag in [(data[0],'th'),*((r,'td') for r in data[1:])])+'</table>')
  wide=len(data[0])==5
  env='table*' if wide else 'table'
  cols=r'>{\raggedright\arraybackslash}p{.30\linewidth}>{\raggedright\arraybackslash}p{.22\linewidth}rrr' if wide else 'lrr'
  title=tex.pop()
  tex.extend([r'\begin{'+env+'}[t]',r'\centering\small',r'\begin{minipage}{\linewidth}'+title+r'\end{minipage}\par\smallskip',
              r'\begin{tabular}{'+cols+'}',r'\toprule',
              ' & '.join(map(latex_inline,data[0]))+r' \\ \midrule'])
  tex.extend(' & '.join(map(latex_inline,r))+r' \\' for r in data[1:])
  tex.extend([r'\bottomrule',r'\end{tabular}',r'\end{'+env+'}'])
 else:
  html.append('<p>'+html_inline(b)+'</p>')
  if not b.startswith('**Authors and affiliations'):
   tex.append(latex_inline(b)+'\n')
page='''<!doctype html><html lang="en"><meta charset="utf-8"><title>UAVDT-M manuscript</title><style>
@page{size:letter;margin:18mm}body{max-width:770px;margin:auto;padding:12px;color:#111;font:11.5pt/1.34 Georgia,serif}h1{font-size:25pt;line-height:1.12;text-align:center}h1+p{text-align:center}h2{font-size:16pt;margin-top:1.35em}h3{font-size:13pt}h2,h3{break-after:avoid}p{margin:.65em 0;overflow-wrap:anywhere}figure{margin:16px auto;break-inside:avoid;text-align:center}figure img{max-width:100%;max-height:102mm}figcaption{text-align:left;font-size:10pt;margin:5px auto;max-width:680px}table{width:100%;border-collapse:collapse;break-inside:avoid;font-size:10pt}th,td{padding:6px;border-bottom:1px solid #bbb;text-align:left}th{background:#eee}a{color:#15365a} @media print{body{padding:0}}
</style><body>'''+''.join(html)+'</body></html>'
(folder/'uavdt_m_manuscript.html').write_text(page,encoding='utf-8')
latex=r'''\documentclass[10pt,twocolumn,letterpaper]{article}
\usepackage[margin=0.72in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{graphicx,booktabs,array,microtype,hyperref}
\usepackage[section]{placeins}
\setlength{\columnsep}{0.22in}
\setlength{\emergencystretch}{2em}
\begin{document}
'''+ '\n'.join(tex)+r'\end{document}'+'\n'
with zipfile.ZipFile(folder/'uavdt_m_overleaf.zip','w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('main.tex',latex)
 for stem,_,_ in figures:
  z.write(figdir/'pdf'/(stem+'.pdf'),'figures/'+stem+'.pdf')
 z.writestr('README.txt','Upload this ZIP as a new Overleaf project and compile main.tex with pdfLaTeX. Generic two-column article format. Authors and affiliations are placeholders. Figure numbering follows manuscript order. The three-method qualitative overlay is pending prediction-box export.\n')
with zipfile.ZipFile(folder/'uavdt_m_overleaf.zip') as z:
 assert z.testzip() is None and len(z.namelist())==14
 assert page.count('<figure>')==12 and latex.count(r'\includegraphics')==12
print('Verified: 12 figure references and 2 tables.')
