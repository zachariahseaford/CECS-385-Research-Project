"""Plot the measured hard-case results and monthly classical backtest."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from validate_results import validate

def generate(folder, output):
    _, trials, returns = validate(folder)
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    wins=trials[["beat_greedy","beat_local","beat_random","exact_hit"]].sum()
    ax=wins.rename(index={"beat_greedy":"Beat greedy","beat_local":"Beat local","beat_random":"Beat random","exact_hit":"Exact hit"}).plot.bar(rot=0)
    ax.set(ylabel="Trials (out of 6)",ylim=(0,len(trials)),title="QAOA on certified greedy misses")
    ax.figure.tight_layout()
    ax.figure.savefig(output/"hard_case_results.png",dpi=180)
    plt.close(ax.figure)
    ax=(1+returns).cumprod().plot(ylabel="Value per initial dollar",title="Classical backtest (gross of costs)")
    ax.figure.tight_layout()
    ax.figure.savefig(output/"classical_backtest.png",dpi=180)
    plt.close(ax.figure)
    print("Figures saved to",output)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--output",type=Path,default=Path("results/reproduced_figures"))
    args=parser.parse_args()
    generate(args.folder,args.output)
