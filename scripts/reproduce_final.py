"""Validate and plot archived final results; optionally rerun the final experiments."""
import argparse
from pathlib import Path
import subprocess
import sys
from generate_final_figures import generate

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path,help="Extracted final-extension artifact directory")
    parser.add_argument("--rerun",action="store_true",help="Rerun the final extension on the archived monthly prices")
    args=parser.parse_args()
    folder=args.folder.resolve()
    generate(folder,Path("results/reproduced_figures"))
    if args.rerun:
        prices=folder/"monthly_prices.csv"
        if not prices.is_file():
            raise FileNotFoundError(prices)
        for script in ("portfolio_backtest.py","hard_portfolio_benchmark.py"):
            subprocess.run([sys.executable,str(Path(__file__).with_name(script)),"--monthly-csv",str(prices)],check=True)
        generate(Path("results/final_extension"),Path("results/rerun_figures"))

if __name__=="__main__":
    main()
