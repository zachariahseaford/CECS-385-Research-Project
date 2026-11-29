import numpy as np
import pandas as pd
from portfolio_backtest import summarize_returns

def test_compounding_and_risk():
    returns=pd.DataFrame({"strategy":[0.10,-0.10,0.05]})
    wealth, summary=summarize_returns(returns)
    assert np.isclose(wealth.iloc[-1,0],1.10*0.90*1.05)
    assert np.isclose(summary.loc["strategy","total_return"],0.0395)
    sd=np.std([0.10,-0.10,0.05],ddof=1)
    assert np.isclose(summary.loc["strategy","annualized_volatility"],sd*np.sqrt(12))
    assert np.isclose(summary.loc["strategy","annualized_sharpe_rf_zero"],np.mean([0.10,-0.10,0.05])/sd*np.sqrt(12))

def test_zero_volatility():
    _, summary=summarize_returns(pd.DataFrame({"flat":[0.,0.,0.]}))
    assert summary.loc["flat","total_return"]==0
    assert np.isnan(summary.loc["flat","annualized_sharpe_rf_zero"])
