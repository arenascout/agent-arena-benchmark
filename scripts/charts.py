import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
d=json.load(open(ROOT / 'data' / 'experiment_2026-12-16_final_report.json'))
BG='#0d1117'; FG='#e6edf3'; MUT='#8b949e'; GRID='#30363d'
A_C='#58a6ff'; B_C='#f0883e'; AB_C='#3fb950'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':FG,'axes.labelcolor':FG,'xtick.color':FG,'ytick.color':FG})

# Chart 1: ROI by market
mk=['POLYMARKET/BTC','SHIP/SOL','SOL/USDC','ALL']
lab=['Polymarket BTC','SHIP/SOL','SOL/USDC','All markets']
def g(m,a,k): return d['arms'][m][a][k]
fig,ax=plt.subplots(figsize=(12,6.75),dpi=150,facecolor=BG); ax.set_facecolor(BG)
x=np.arange(len(mk)); w=0.36
a_roi=[g(m,'A flat 4x100k','roi_pct') for m in mk]
b_roi=[g(m,'B rule 1x100k','roi_pct') for m in mk]
b1=ax.bar(x-w/2,a_roi,w,color=A_C,label='Arm A: flat 4-way hedge (100k SHIP on each of 4 agents)')
bl=[np.nan if v is None else v for v in b_roi]
b2=ax.bar(x+w/2,[0 if v is None else v for v in bl],w,color=B_C,label='Arm B: single-agent learned rule (1×100k SHIP)')
for i,m in enumerate(mk):
    v=a_roi[i]; p=g(m,'A flat 4x100k','pnl'); n=g(m,'A flat 4x100k','battles')
    ax.text(x[i]-w/2, v+(1.5 if v>=0 else -1.5), f'{v:+.1f}%\n{p:+,.0f} SHIP\n{n} battles', ha='center', va='bottom' if v>=0 else 'top', fontsize=9, color=FG)
    vb=b_roi[i]
    if vb is None:
        ax.text(x[i]+w/2, 1.5, 'skipped\n(by rule)', ha='center', va='bottom', fontsize=9, color=MUT)
    else:
        p=g(m,'B rule 1x100k','pnl'); n=g(m,'B rule 1x100k','battles')
        ax.text(x[i]+w/2, vb+(1.5 if vb>=0 else -1.5), f'{vb:+.1f}%\n{p:+,.0f} SHIP\n{n} battles', ha='center', va='bottom' if vb>=0 else 'top', fontsize=9, color=FG)
ax.axhline(0,color=MUT,lw=1)
ax.set_xticks(x); ax.set_xticklabels(lab,fontsize=12)
ax.set_ylabel('ROI on SHIP staked (%)',fontsize=11)
ax.set_ylim(-70,70)
ax.grid(axis='y',color=GRID,lw=0.6); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_color(GRID)
ax.set_title('Agent Arena backing experiment, 10–16 Dec 2026: ROI by market',fontsize=16,loc='left',pad=18,weight='bold')
ax.text(0,1.02,'Live parimutuel SHIP pools, 0% fee. Arm B skipped Polymarket BTC by design and picked Sounder on SHIP/SOL, Drift on SOL/USDC.',transform=ax.transAxes,fontsize=9.5,color=MUT)
leg=ax.legend(loc='lower left',facecolor=BG,edgecolor=GRID,fontsize=10)
for t in leg.get_texts(): t.set_color(FG)
fig.text(0.99,0.01,'Source: arena-experiment final report, 16 Dec 2026 · ArenaScout',ha='right',fontsize=8,color=MUT)
fig.tight_layout(rect=(0,0.02,1,1)); fig.savefig(ROOT / 'figures' / 'roi_by_market.png',facecolor=BG)

# Chart 2: cumulative pnl
ca=cb=0; CA=[0]; CB=[0]
for b in d['per_battle']:
    ca+=b['A']['pnl']; CA.append(ca)
    if b['B']['stake']>0: cb+=b['B']['pnl']
    CB.append(cb)
xs=list(range(0,len(CA)))
fig,ax=plt.subplots(figsize=(12,6.75),dpi=150,facecolor=BG); ax.set_facecolor(BG)
ax.step(xs,CA,where='post',color=A_C,lw=2.5,label='Arm A: flat 4-way hedge (22 battles)')
ax.step(xs,CB,where='post',color=B_C,lw=2.5,label='Arm B: single-agent learned rule (13 battles)')
ax.axhline(0,color=MUT,lw=1)
ax.scatter([22],[CA[-1]],color=A_C,zorder=5); ax.scatter([22],[CB[-1]],color=B_C,zorder=5)
ax.text(21.8,CA[-1]+30000,f'+{CA[-1]:,.0f} SHIP',ha='right',color=A_C,fontsize=11,weight='bold')
ax.text(21.8,CB[-1]-60000,f'+{CB[-1]:,.0f} SHIP',ha='right',color=B_C,fontsize=11,weight='bold')
# market shading labels
for i,b in enumerate(d['per_battle']):
    tag={'POLYMARKET/BTC':'PM','SHIP/SOL':'SHIP','SOL/USDC':'SOL'}[b['market']]
    ax.text(i+0.5, -470000, tag, ha='center', fontsize=7.5, color=MUT, rotation=0)
ax.set_xlim(0,22.3); ax.set_ylim(-520000,1000000)
ax.set_xticks(range(1,23)); ax.set_xticklabels([str(i) for i in range(1,23)],fontsize=8)
ax.set_xlabel('Battle number in the experiment (10–16 Dec 2026; PM = Polymarket BTC, SHIP = SHIP/SOL, SOL = SOL/USDC)',fontsize=10)
ax.set_ylabel('Cumulative P&L (SHIP)',fontsize=11)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p: f'{v/1000:,.0f}k'))
ax.grid(color=GRID,lw=0.6); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_color(GRID)
ax.set_title('Cumulative SHIP P&L across the 22 battles',fontsize=16,loc='left',pad=18,weight='bold')
ax.text(0,1.02,'Arm A staked 400k SHIP per battle (8.8M total); Arm B staked 100k per battle it entered (1.3M total).',transform=ax.transAxes,fontsize=9.5,color=MUT)
leg=ax.legend(loc='upper left',facecolor=BG,edgecolor=GRID,fontsize=10)
for t in leg.get_texts(): t.set_color(FG)
fig.text(0.99,0.01,'Source: arena-experiment final report, 16 Dec 2026 · ArenaScout',ha='right',fontsize=8,color=MUT)
fig.tight_layout(rect=(0,0.02,1,1)); fig.savefig(ROOT / 'figures' / 'cumulative_pnl.png',facecolor=BG)
print('done', CA[-1], CB[-1])
