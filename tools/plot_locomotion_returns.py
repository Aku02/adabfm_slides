from pathlib import Path
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
import numpy as np


ASSETS = Path(__file__).resolve().parents[1] / 'assets/experiments/locomotion_figure12'
METHODS = (
    ('vanilla', 'TD-JEPA', '#64748B'),
    ('gru', 'GRU-TD-JEPA', '#E07A16'),
    ('lcl', 'MetaBFM', '#4C82E0'),
    ('ape', 'AdaBFM', '#10BD35'),
    ('ape_no_lcl', r'AdaBFM$_{-\mathrm{LCL}}$', '#9A1C6B'),
)
STEPS = (0, 1000, 2000, 5000, 10000)


def plot_environment(values, environment, morphology):
    domains = [
        (f'morph_{morphology}_{severity}', f'Morphology: {severity}')
        for severity in ('easy', 'medium', 'hard')
    ] + [(f'friction_{scale}x', f'Friction: {scale}×') for scale in ('0.5', '2', '5')]
    figure, axes = plt.subplots(2, 3, figsize=(11.6, 4.3), sharex=True)
    figure.subplots_adjust(left=.096, right=.987, bottom=.15, top=.83, wspace=.32, hspace=.46)
    interactions = np.asarray(STEPS) / 1000

    for axis, (domain, title) in zip(axes.flat, domains):
        for method, label, color in METHODS:
            points = [values[environment, domain, method, step] for step in STEPS]
            returns = np.asarray([float(point['mean_return']) for point in points])
            sd = np.asarray([float(point['sample_sd']) for point in points])
            axis.fill_between(interactions, returns - sd, returns + sd, color=color,
                              alpha=.11, linewidth=0)
            ablation = method == 'ape_no_lcl'
            axis.plot(interactions, returns, label=label, color=color, linewidth=1.9,
                      marker='D' if ablation else 'o', markersize=3.6,
                      linestyle='--' if ablation else '-')
        axis.set_title(title, fontsize=12.5, pad=7)
        axis.set_xticks(interactions)
        axis.set_xlim(-.35, 10.35)
        axis.yaxis.set_major_locator(MaxNLocator(nbins=4))
        axis.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        axis.grid(axis='y', color='#E3E7EC', linewidth=.7)
        axis.set_axisbelow(True)
        axis.spines[['top', 'right']].set_visible(False)
        axis.spines[['bottom', 'left']].set_color('#94A3B8')
        axis.tick_params(color='#94A3B8', labelsize=10, length=3)

    figure.legend(*axes[0, 0].get_legend_handles_labels(), loc='upper center',
                  ncol=5, frameon=False, fontsize=11.5)
    figure.supylabel('Evaluation return', x=.03, fontsize=12)
    figure.supxlabel('Online interactions (thousands)', y=.035, fontsize=12)
    path = ASSETS / f'{environment}_returns.svg'
    figure.savefig(path, facecolor='white')
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines()) + '\n')
    plt.close(figure)


def main():
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.fonttype': 'none',
                         'text.color': '#111827', 'axes.titlecolor': '#111827'})
    with (ASSETS / 'figure12_returns.csv').open(newline='') as stream:
        values = {
            (row['environment'], row['domain'], row['method'], int(row['interactions'])): row
            for row in csv.DictReader(stream)
        }
    plot_environment(values, 'halfcheetah', 'thigh')
    plot_environment(values, 'ant', 'alllegs')


if __name__ == '__main__':
    main()
