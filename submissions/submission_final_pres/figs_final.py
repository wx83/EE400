import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
O=Path('/gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit/outputs'); F=Path('/gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit/submission_m4/figures')
INK,GRID='#343A3A','#C1C1C1'; PROG={'ME':'#6B7F9E','ATC':'#A97878','TOTN':'#B47B57'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,
 'axes.edgecolor':GRID,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':200,'savefig.bbox':'tight'})
t=pd.read_csv(O/'bertopic_loop_dev/topics_mcs50.csv').set_index('topic')
sel=[(23,'Pakistan'),(30,'Egypt'),(28,'Euro debt crisis'),(20,'Syria'),(24,'Iran nuclear'),(8,'Football'),(3,'Music'),(2,'Books'),(6,'Film'),(5,'Schools'),(7,'Space & science')]
fig,ax=plt.subplots(figsize=(7.6,5.6)); y=np.arange(len(sel)); h=.26
for i,p in enumerate(['ME','ATC','TOTN']):
    ax.barh(y+(i-1)*h,[t.loc[k,'share_'+p]*100 for k,_ in sel],height=h,color=PROG[p],label=p)
ax.set_yticks(y); ax.set_yticklabels([f'{n} ({t.loc[k,"npmi"]:.2f})' for k,n in sel]); ax.invert_yaxis()
ax.set_xlabel("% of the program's loops in the topic"); ax.legend(frameon=False,loc='lower right')
ax.grid(axis='x',color=GRID,ls='--',lw=.8); ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig(F/'fig9_bertopic_topics_by_program.png'); plt.close()
m=['Always\nPOLITICS','LDA K=8\n(v1)','NMF K=8\n(v1)','ZSC\nNLI','ZSC\nembedding']
mic=[.258,.468,.561,.579,.652]; mac=[.056,.390,.366,.524,.603]
col=['#F2F2F2','#F9E9DC','#F3F5F1','#F3EFF7','#E8EFF4']; edge=['#9A9A9A','#B6815F','#7B8F73','#9B85B6','#657C99']
fig,ax=plt.subplots(figsize=(8.2,4.8)); x=np.arange(len(m)); w=.38
b1=ax.bar(x-w/2,mic,w,color=col,edgecolor=edge,lw=1.8,label='micro-F1')
b2=ax.bar(x+w/2,mac,w,color=edge,edgecolor=edge,lw=1.8,label='macro-F1')
for b,v in list(zip(b1,mic))+list(zip(b2,mac)): ax.text(b.get_x()+b.get_width()/2,v+.012,f'{v:.2f}',ha='center',fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(m); ax.set_ylim(0,.75); ax.set_ylabel('F1 on the 50 test transcripts')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor='white',edgecolor=INK,label='micro-F1 (light bar)'),Patch(facecolor=INK,label='macro-F1 (dark bar)')],frameon=False,loc='upper left')
ax.grid(axis='y',color=GRID,ls='--',lw=.8); ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig(F/'fig10_zsc_vs_topic_models.png'); plt.close(); print('ok')
