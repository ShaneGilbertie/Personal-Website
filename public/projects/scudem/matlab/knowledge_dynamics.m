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
r=2/3; a=0.8; d=1;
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

exportgraphics(fig,fullfile(fileparts(mfilename('fullpath')),'01_knowledge_dynamics.png'),'Resolution',220);
