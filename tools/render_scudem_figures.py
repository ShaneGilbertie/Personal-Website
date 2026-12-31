from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
root=Path(__file__).resolve().parents[1]/'public/projects/scudem'
(root/'matlab').mkdir(parents=True,exist_ok=True)
(root/'figures').mkdir(parents=True,exist_ok=True)
scripts=root/'matlab'
figs=root/'figures'
common="""% SCUDEM XI 2026, Problem B — Group Dynamics in Foraging
% Illustrative model parameters; not fitted field data. Team project.
clear; close all; clc;

lambda = 0.2; gamma = 0.1; beta = 2; mu = 1;
C = @(r) (1-r).*r.^2;
Sstar = @(r,a,d) (lambda+beta.*a.*C(r).*d)./ ...
    (lambda+gamma+(beta.*a+mu.*(1-a)).*C(r).*d);
baseline = lambda/(lambda+gamma);
critical = lambda*mu/(gamma*beta+lambda*mu);

purple = [0.38,0.25,0.49];
copper = [0.67,0.31,0.16];
slate = [0.20,0.31,0.40];
ink = [0.15,0.13,0.18];
fig = figure('Color','w','Units','pixels','Position',[100 100 900 560]);
ax = axes(fig); hold(ax,'on');
set(ax,'FontName','Arial','FontSize',15,'LineWidth',1, ...
    'XColor',ink,'YColor',ink,'GridAlpha',0.16,'Box','off', ...
    'ColorOrder',[purple;copper;slate]);
"""
end=lambda name:f"\nexportgraphics(fig,fullfile(fileparts(mfilename('fullpath')),'{name}.png'),'Resolution',220);\n"
sc={
'knowledge_dynamics':('01_knowledge_dynamics',"""r=2/3; a=0.8; d=1;
t=linspace(0,40,400);
A=lambda+beta*a*C(r)*d; B=gamma+mu*(1-a)*C(r)*d;
Se=A/(A+B);
initial=[0.05,0.35,0.90];
styles={'-','--','-.'};
for k=1:numel(initial)
    s0=initial(k);
    S=Se+(s0-Se).*exp(-(A+B).*t);
    plot(ax,t,S,'LineStyle',styles{k},'LineWidth',2.5, ...
        'DisplayName',sprintf('S(0) = %.2f',s0));
end
yline(ax,Se,':','Color',ink,'LineWidth',2, ...
    'DisplayName',sprintf('Equilibrium = %.3f',Se));
title(ax,'Convergence to stable knowledge','FontWeight','bold');
xlabel(ax,'Time (arbitrary units)'); ylabel(ax,'Knowledge fraction S(t)');
xlim(ax,[0 40]); ylim(ax,[0 1]); grid(ax,'on');
legend(ax,'Location','southoutside','NumColumns',2,'Box','off');
"""),
'separation_comparison':('02_separation_comparison',"""r=linspace(0,1,501);
plot(ax,r,C(r),'Color',purple,'LineWidth',2.5,'DisplayName','Cubic: r^2(1-r)');
plot(ax,r,r.*(1-r),'--','Color',copper,'LineWidth',2.5,'DisplayName','Quadratic: r(1-r)');
plot(ax,2/3,C(2/3),'o','MarkerSize',8,'MarkerFaceColor',purple,'MarkerEdgeColor',purple,'HandleVisibility','off');
plot(ax,1/2,1/4,'o','MarkerSize',8,'MarkerFaceColor',copper,'MarkerEdgeColor',copper,'HandleVisibility','off');
xline(ax,2/3,':','Color',purple,'LineWidth',1.7,'HandleVisibility','off');
xline(ax,1/2,':','Color',copper,'LineWidth',1.7,'HandleVisibility','off');
title(ax,'Communication opportunity vs. separation','FontWeight','bold');
xlabel(ax,'Normalized separation r'); ylabel(ax,'Communication opportunity C(r)');
xlim(ax,[0 1]); ylim(ax,[0 .28]); grid(ax,'on');
legend(ax,'Location','southoutside','NumColumns',2,'Box','off');
"""),
'accuracy_heatmap':('03_accuracy_heatmap',"""r=linspace(0,1,251); a=linspace(0,1,251); [R,Acc]=meshgrid(r,a);
Z=Sstar(R,Acc,1);
imagesc(ax,r,a,Z); axis(ax,'xy');
cmap=interp1([0 .5 1],[.30 .17 .44;.74 .38 .23;1 .91 .67],linspace(0,1,256));
colormap(ax,cmap); cb=colorbar(ax); cb.Label.String='Equilibrium knowledge S*';
cb.FontSize=14;
yline(ax,critical,'--','Color','w','LineWidth',2.4,'DisplayName','Beneficial accuracy threshold');
xline(ax,2/3,':','Color','w','LineWidth',2.4,'DisplayName','Maximum communication at r = 2/3');
title(ax,'Equilibrium knowledge across accuracy and separation','FontWeight','bold');
xlabel(ax,'Normalized separation r'); ylabel(ax,'Message accuracy a');
xlim(ax,[0 1]); ylim(ax,[0 1]);
legend(ax,'Location','southoutside','NumColumns',1,'Box','off','Color',[.22 .16 .28],'TextColor','w');
"""),
'detail_sensitivity':('04_detail_sensitivity',"""d=linspace(0,1,301); r=2/3; accuracies=[0.2,0.5,0.8];
styles={'-','--','-.'};
for k=1:numel(accuracies)
    a=accuracies(k);
    plot(ax,d,Sstar(r,a,d),'LineStyle',styles{k},'LineWidth',2.5, ...
        'DisplayName',sprintf('Accuracy a = %.1f',a));
end
yline(ax,baseline,':','Color',ink,'LineWidth',2,'DisplayName','No communication');
title(ax,'Effect of message detail on equilibrium','FontWeight','bold');
xlabel(ax,'Detail d'); ylabel(ax,'Equilibrium knowledge S*');
xlim(ax,[0 1]); ylim(ax,[.45 .85]); grid(ax,'on');
legend(ax,'Location','southoutside','NumColumns',2,'Box','off');
"""),
'equilibrium_vs_accuracy':('05_equilibrium_vs_accuracy',"""a=linspace(0,1,301); r=2/3; d=1;
plot(ax,a,Sstar(r,a,d),'Color',purple,'LineWidth',2.8,'DisplayName','With communication');
yline(ax,baseline,'--','Color',slate,'LineWidth',2,'DisplayName','No communication');
xline(ax,critical,':','Color',copper,'LineWidth',2,'DisplayName',sprintf('Critical accuracy = %.2f',critical));
plot(ax,critical,baseline,'o','Color',copper,'MarkerFaceColor',copper,'MarkerSize',8,'HandleVisibility','off');
title(ax,'Critical accuracy for beneficial communication','FontWeight','bold');
xlabel(ax,'Message accuracy a'); ylabel(ax,'Equilibrium knowledge S*');
xlim(ax,[0 1]); ylim(ax,[.4 .85]); grid(ax,'on');
legend(ax,'Location','southoutside','NumColumns',2,'Box','off');
""")
}
for filename,(plotname,body) in sc.items():
    (scripts/(filename+'.m')).write_text(common+body+end(plotname),encoding='utf-8')
# Produce equivalent web-ready renderings from exactly the same equations,
# parameters, domains and visual styles when MATLAB is not available.
plt.rcParams.update({'font.size':14,'axes.titlesize':17,'axes.labelsize':15,'axes.edgecolor':'#26212d','axes.labelcolor':'#26212d','xtick.color':'#26212d','ytick.color':'#26212d','font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.grid':True,'grid.alpha':.18,'legend.fontsize':12,'legend.frameon':False,'savefig.facecolor':'white'})
l,g,b,u=.2,.1,2,1
C=lambda r:(1-r)*r*r
S=lambda r,a,d:(l+b*a*C(r)*d)/(l+g+(b*a+u*(1-a))*C(r)*d)
base=l/(l+g);crit=l*u/(g*b+l*u)
purple,copper,slate,ink='#61407d','#ab4f29','#334f66','#26212d'
cols=[purple,copper,slate]; styles=['-','--','-.']
def create():
    f,ax=plt.subplots(figsize=(9,5.7),layout='constrained')
    return f,ax
def save(f,ax,name,title,x,y,legend=True,lim=None):
    ax.set(title=title,xlabel=x,ylabel=y)
    if lim: ax.set(xlim=lim[0],ylim=lim[1])
    if legend: ax.legend(loc='upper center',bbox_to_anchor=(.5,-.2),ncol=2)
    f.savefig(figs/(name+'.png'),dpi=180);plt.close(f)
f,ax=create(); t=np.linspace(0,40,400);A=l+b*.8*C(2/3);B=g+u*.2*C(2/3);se=A/(A+B)
for i,s0 in enumerate([.05,.35,.90]): ax.plot(t,se+(s0-se)*np.exp(-(A+B)*t),color=cols[i],ls=styles[i],lw=2.6,label=f'S(0) = {s0:.2f}')
ax.axhline(se,color=ink,ls=':',lw=2,label=f'Equilibrium = {se:.3f}')
save(f,ax,'01_knowledge_dynamics','Convergence to stable knowledge','Time (arbitrary units)','Knowledge fraction S(t)',lim=((0,40),(0,1)))
f,ax=create();r=np.linspace(0,1,501);ax.plot(r,C(r),color=purple,lw=2.6,label='Cubic: r²(1−r)');ax.plot(r,r*(1-r),color=copper,ls='--',lw=2.6,label='Quadratic: r(1−r)')
for x,v,col in [(2/3,4/27,purple),(.5,.25,copper)]:ax.axvline(x,color=col,ls=':',lw=1.7);ax.scatter(x,v,color=col,s=40,zorder=4)
save(f,ax,'02_separation_comparison','Communication opportunity vs. separation','Normalized separation r','Communication opportunity C(r)',lim=((0,1),(0,.28)))
f,ax=create();r=np.linspace(0,1,251);a=np.linspace(0,1,251);R,Aa=np.meshgrid(r,a)
cmap=LinearSegmentedColormap.from_list('scudem',['#4d2b70','#bd613b','#ffe8ab']);im=ax.imshow(S(R,Aa,1),extent=[0,1,0,1],origin='lower',aspect='auto',cmap=cmap)
ax.grid(False);ax.axhline(crit,color='white',ls='--',lw=2.2);ax.axvline(2/3,color='white',ls=':',lw=2.2)
ax.text(.02,crit+.035,'Critical accuracy = 0.50',color='white',fontsize=12,weight='bold',bbox={'facecolor':'#34263c','alpha':.8,'edgecolor':'none','pad':4})
ax.text(2/3+.02,.06,'r = 2/3',color='white',fontsize=12,weight='bold',bbox={'facecolor':'#34263c','alpha':.8,'edgecolor':'none','pad':4})
f.colorbar(im,ax=ax,label='Equilibrium knowledge S*')
save(f,ax,'03_accuracy_heatmap','Equilibrium knowledge across accuracy and separation','Normalized separation r','Message accuracy a',False)
f,ax=create();d=np.linspace(0,1,301)
for i,a in enumerate([.2,.5,.8]):ax.plot(d,S(2/3,a,d),color=cols[i],ls=styles[i],lw=2.6,label=f'Accuracy a = {a:.1f}')
ax.axhline(base,color=ink,ls=':',lw=2,label='No communication')
save(f,ax,'04_detail_sensitivity','Effect of message detail on equilibrium','Detail d','Equilibrium knowledge S*',lim=((0,1),(.45,.85)))
f,ax=create();a=np.linspace(0,1,301);ax.plot(a,S(2/3,a,1),color=purple,lw=2.8,label='With communication');ax.axhline(base,color=slate,ls='--',lw=2,label='No communication');ax.axvline(crit,color=copper,ls=':',lw=2,label=f'Critical accuracy = {crit:.2f}');ax.scatter(crit,base,color=copper,s=45,zorder=4)
save(f,ax,'05_equilibrium_vs_accuracy','Critical accuracy for beneficial communication','Message accuracy a','Equilibrium knowledge S*',lim=((0,1),(.4,.85)))
assert np.isclose(C(2/3),4/27)
assert np.isclose(S(2/3,crit,1),base)
assert np.allclose(S(0,a,1),base)
assert np.allclose(S(1,a,1),base)
print('Rendered all 5 figures; cubic optimum and equilibrium threshold verified.')
