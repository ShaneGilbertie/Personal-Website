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
r=linspace(0,1,501);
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

exportgraphics(fig,fullfile(fileparts(mfilename('fullpath')),'02_separation_comparison.png'),'Resolution',220);
