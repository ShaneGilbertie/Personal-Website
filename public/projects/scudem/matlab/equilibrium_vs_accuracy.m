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
a=linspace(0,1,301); r=2/3; d=1;
plot(ax,a,Sstar(r,a,d),'Color',purple,'LineWidth',2.8,'DisplayName','With communication');
yline(ax,baseline,'--','Color',slate,'LineWidth',2,'DisplayName','No communication');
xline(ax,critical,':','Color',copper,'LineWidth',2,'DisplayName',sprintf('Critical accuracy = %.2f',critical));
plot(ax,critical,baseline,'o','Color',copper,'MarkerFaceColor',copper,'MarkerSize',8,'HandleVisibility','off');
title(ax,'Critical accuracy for beneficial communication','FontWeight','bold');
xlabel(ax,'Message accuracy a'); ylabel(ax,'Equilibrium knowledge S*');
xlim(ax,[0 1]); ylim(ax,[.4 .85]); grid(ax,'on');
legend(ax,'Location','southoutside','NumColumns',2,'Box','off');

exportgraphics(fig,fullfile(fileparts(mfilename('fullpath')),'05_equilibrium_vs_accuracy.png'),'Resolution',220);
