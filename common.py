import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, json
NAVY='#1f3a6e'; BLUE='#3b6fb6'; GREY='#9aa5b8'; ORANGE='#e08a2e'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlesize':13,'axes.edgecolor':'#888','figure.dpi':110})
def save(fig,name):
    fig.tight_layout(); fig.savefig(f'/tmp/rd/out/charts/{name}.png',dpi=110); plt.close(fig)
def dump(name,obj): json.dump(obj,open(f'/tmp/rd/out/{name}.json','w'),indent=1,default=float)
