from pathlib import Path
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / 'assets/experiments'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 13, 'svg.fonttype': 'none', 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False})
COLORS = {'vanilla': '#64748B', 'lcl': '#598BE7', 'ape': '#10BD35', 'ape_no_lcl': '#9A1C6B', 'gru': '#D97706'}
LABELS = {'vanilla': 'TD-JEPA', 'lcl': 'MetaBFM', 'ape': 'AdaBFM', 'ape_no_lcl': r'AdaBFM$_{-\mathrm{LCL}}$', 'gru': 'GRU-TD-JEPA'}

def save(fig, name):
    for ext in ['svg', 'png', 'pdf']:
        fig.savefig(OUT / f'{name}.{ext}', dpi=200, bbox_inches='tight', pad_inches=.08, facecolor='white')
    svg = OUT / f'{name}.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    plt.close(fig)


rows = list(csv.DictReader((OUT / 'paper_summary_values.csv').open()))
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.5), sharey=True)
for ax, benchmark in zip(axes, ['PointMaze', 'AntMaze large']):
    for j, method in enumerate(['vanilla', 'lcl', 'ape']):
        for k, protocol in enumerate(['Zero-shot', 'Reward-free CT']):
            r = next(r for r in rows if r['benchmark'] == benchmark and r['method'] == method and r['protocol'] == protocol)
            x = j + (k-.5)*.32
            ax.bar(x, float(r['mean']), .3, color=COLORS[method], alpha=.33 if k == 0 else 1)
            ax.errorbar(x, float(r['mean']), float(r['error']), fmt='none', color='#334155', capsize=2, lw=1)
    ax.set(ylim=(0, 100), xticks=range(3), xticklabels=[LABELS[m] for m in ['vanilla', 'lcl', 'ape']])
    ax.set_title(benchmark, loc='left', fontsize=16, pad=15)
    ax.grid(axis='y', alpha=.13); ax.set_axisbelow(True)
axes[0].set_ylabel('Success (%)')
from matplotlib.patches import Patch
fig.legend([Patch(color='#64748B', alpha=.33), Patch(color='#64748B')], ['Zero-shot', 'Reward-free CT'], loc='upper center', bbox_to_anchor=(.55, 1.1), ncol=2, frameon=False)
fig.subplots_adjust(wspace=.24)
save(fig, 'navigation_transfer')

ablation = [('Task-only', 44.17, 3.54), ('Random-feasible', 47.50, 3.54), ('SF disagreement', 46.67, 2.36), ('Context error', 45.00, 2.36), ('Belief ER', 56.70, 2.90)]
fig, ax = plt.subplots(figsize=(5, 3.5))
for i, (label, value, sd) in enumerate(ablation):
    ax.barh(i, value, color='#10BD35' if i == 4 else '#CBD5E1', height=.65)
    ax.errorbar(value, i, xerr=sd, fmt='none', color='#334155', capsize=3, lw=1)
    ax.text(value+sd+1, i, f'{value:.1f}', va='center', fontsize=12)
ax.set(yticks=range(5), yticklabels=[x[0] for x in ablation], xlim=(0, 67), xlabel='Success (%)')
ax.invert_yaxis(); ax.grid(axis='x', alpha=.13); ax.set_axisbelow(True)
save(fig, 'navigation_collection')
(OUT / 'navigation_collection_values.json').write_text(json.dumps(ablation, indent=2))

fig, ax = plt.subplots(figsize=(6.5, 3.2))
methods = ['vanilla', 'gru', 'lcl', 'ape', 'ape_no_lcl']
for j, m in enumerate(methods):
    for k, protocol in enumerate(['Zero-shot', 'Reward-free CT']):
        r = next(r for r in rows if r['benchmark'] == 'G1 humanoid' and r['method'] == m and r['protocol'] == protocol)
        x = j + (k-.5)*.32
        ax.bar(x, float(r['mean']), .30, color=COLORS[m], alpha=.33 if k == 0 else 1)
        ax.errorbar(x, float(r['mean']), float(r['error']), fmt='none', color='#334155', capsize=2, lw=1)
ax.set(ylim=(0, 102), ylabel='Tracking success (%)', xticks=range(5), xticklabels=['TD-JEPA', 'GRU-TD', 'MetaBFM', 'AdaBFM', LABELS['ape_no_lcl']])
ax.tick_params(axis='x', labelsize=10)
ax.grid(axis='y', alpha=.13); ax.set_axisbelow(True)
fig.legend([Patch(color='#64748B', alpha=.33), Patch(color='#64748B')], ['Zero-shot', 'RF CT · 5,000 updates'], loc='upper center', bbox_to_anchor=(.55, 1.06), ncol=2, frameon=False, fontsize=11)
save(fig, 'g1_overall')

progress = list(csv.DictReader((OUT / 'locomotion_progression_values.csv').open()))
fig, axes = plt.subplots(1, 2, figsize=(7.3, 3.4))
for ax, family in zip(axes, ['morphology', 'friction']):
    for method in ['vanilla', 'lcl', 'ape']:
        rr = [r for r in progress if r['environment'] == 'halfcheetah' and r['family'] == family and r['method'] == method]
        x, y, sd = [np.array([float(r[k]) for r in rr]) for k in ['interactions', 'mean', 'sample_sd']]
        ax.plot(x/1000, y, color=COLORS[method], lw=2.2, label=LABELS[method])
        ax.fill_between(x/1000, y-sd, y+sd, color=COLORS[method], alpha=.10, lw=0)
    ax.axhline(0, color='#94A3B8', lw=.7)
    ax.set(title=family.capitalize(), xlabel='Interactions (×1,000)', xticks=[0, 5, 10])
    ax.grid(alpha=.13)
axes[0].set_ylabel('Return gain over zero-shot (%)')
fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(.55, 1.13), ncol=3, frameon=False, fontsize=11)
fig.subplots_adjust(wspace=.32)
save(fig, 'halfcheetah_progression')

changing = [('TD-JEPA', 0, 0, 0, 0, '#64748B'), ('GRU-TD', 26.4, 3.4, 30.3, 4.3, '#D97706'), ('MetaBFM', 31.1, 2.1, 38.3, 2.9, '#598BE7'), ('AdaBFM', 33.3, 5.0, 50.8, 5.5, '#10BD35')]
fig, ax = plt.subplots(figsize=(5.5, 3.5))
for j, (label, zs, zsd, ct, ctsd, color) in enumerate(changing):
    for k, (mean, sd) in enumerate([(zs, zsd), (ct, ctsd)]):
        x = j+(k-.5)*.32
        ax.bar(x, mean, .3, color=color, alpha=.33 if k == 0 else 1)
        ax.errorbar(x, mean, sd, fmt='none', capsize=2, color='#334155', lw=1)
ax.set(ylim=(0, 65), ylabel='Success (%)', xticks=range(4), xticklabels=[x[0] for x in changing])
ax.grid(axis='y', alpha=.13); ax.set_axisbelow(True)
fig.legend([Patch(color='#64748B', alpha=.33), Patch(color='#64748B')], ['Frozen weights', 'Reward-free CT'], loc='upper center', bbox_to_anchor=(.55, 1.06), ncol=2, frameon=False, fontsize=11)
save(fig, 'continually_changing_results')
(OUT / 'continually_changing_values.json').write_text(json.dumps(changing, indent=2))
