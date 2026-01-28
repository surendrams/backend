from pydantic import BaseModel, Field, field_validator
from enum import Enum
from typing import Optional, List


class CapCategory(str, Enum):
    MID = "Mid"
    LARGE = "Large"
    MEGA = "Mega"

class Recommendation(str, Enum):
    STRONG_BUY = 'Strong Buy'
    BUY = 'Buy'
    BUY_ON_DIP = 'Buy on Dip'
    HOLD =  'Hold' 
    WAIT_FOR_PULLBACK = 'Wait for Pullback'
    WATCH = 'Watch'
    AVOID = 'Avoid'
    SELL = 'Sell'

class StockAnalysis(BaseModel):
    symbol: str = Field(..., description="The stock ticker symbol (e.g., NVDA)")
    name: str = Field(..., description="Full company name")
    high: float = Field(..., description="Today's high price in USD")
    low: float = Field(..., description="Today's low price in USD")
    gain_pct: Optional[float] = Field(None, description="Percentage gain (e.g., 16.36)")
    cap: CapCategory = Field(..., description="Market capitalization category")
    buyout_trap: bool = Field(..., description="Whether the price jump is due to an acquisition")
    rsi_14d: int = Field(..., description="14-day Relative Strength Index (0-100)", ge=0, le=100)
    strategy: str = Field(..., description="Investment strategy (e.g., Growth, Value, Rebound)")
    worth_investing: str = Field(..., description="Qualitative verdict (e.g., Yes, No, Risky)")
    recommendation: Recommendation = Field(..., description="Specific action (e.g., Strong Buy, Avoid)")
    analyst_insights_strategy: str = Field(..., description="Analyst Insight information (e.g., 'overbought','need to wait for correction')")

    # Validator to clean '$', '%', and '*' from incoming strings
    @field_validator('high', 'low', 'gain_pct', 'analyst_insights_strategy', mode='before')
    @classmethod
    def clean_financial_strings(cls, v):
        if isinstance(v, str):
            # Remove characters that prevent float conversion
            clean_v = v.replace('$', '').replace('%', '').replace('+', '').replace('*', '').strip()
            if clean_v.upper() == "N/A":
                return None
            return float(clean_v)
        return v

class DailyMarketReport(BaseModel):
    analysis_date: str
    top_gainers: List[StockAnalysis]

