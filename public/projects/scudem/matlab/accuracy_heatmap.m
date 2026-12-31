% SCUDEM XI 2026, Problem B — Group Dynamics in Foraging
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
r=linspace(0,1,251); a=linspace(0,1,251); [R,Acc]=meshgrid(r,a);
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

exportgraphics(fig,fullfile(fileparts(mfilename('fullpath')),'03_accuracy_heatmap.png'),'Resolution',220);
