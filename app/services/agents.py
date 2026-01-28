import os
from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools.google_search_tool import google_search
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from datetime import datetime
from app.models.DailyMarketReport import DailyMarketReport
from app.config import settings

# Configure Google GenAI API key
os.environ["GOOGLE_API_KEY"] = settings.GOOGLE_API_KEY

model_name = settings.GOOGLE_MODEL_NAME
current_date = datetime.now().strftime("%B %d, %Y %H:%M:%S")

# --- STEP 1: Define the Researcher Agent ---
# Its sole job is to fetch raw data and store it in 'market_raw_data'.
researcher = LlmAgent(
    name="Researcher",
    model=model_name,
    instruction=f"""
    You are a Live Market Data Specialist. Today is {current_date}.
    Your ONLY job is to find REAL-TIME market data for the top US stock gainers today, {current_date}. 
    Focus on Mid-cap, Large-cap and Mega-cap stocks.

    Find: Symbol, Company Name, High, Low, and Gain.
    Also, search for any news regarding 'buyouts' or 'mergers' or 'market movers' for these specific tickers.

    SEARCH RULES:
    - Always include the specific date '{current_date}' in your search queries.
    - Prioritize significant stock gainers first, then significant loosers.
    - Prioritize sources like 'Morningstar Movers', 'Investing.com Live', or 'Nasdaq Real-time'.
    - List of websites to looks for latest information
        https://www.marketwatch.com
        https://finance.yahoo.com
        https://seekingalpha.com
        https://finviz.com
        https://www.zacks.com
        https://www.fool.com
        https://www.benzinga.com
        https://www.cnbc.com/markets
        https://www.reuters.com/markets
        https://www.bloomberg.com/markets
        https://stocktwits.com
        https://www.reddit.com/r/wallstreetbets
        https://www.sec.gov/edgar.shtml
        https://www.nyse.com
        https://www.nasdaq.com
    - If you cannot find data for today, state 'Data not yet available for {current_date}' instead of giving old data.
    """,
    tools=[google_search],
    output_key="market_raw_data"  # Data is saved here in the session state
)

# --- STEP 2: Define the Analyst Agent ---
# It doesn't use tools; it only processes the data from the previous step.
analyst = LlmAgent(
    name="Analyst",
    model=model_name,
    instruction=f"""
    Analyze the stock data found in '{{{{market_raw_data}}}}'.
    
    CRITERIA:
    1. Filter: Ensure only Mid to Large-cap stocks.
    2. Buyout Trap: Flag as 'Yes' if news indicates an active acquisition.
    3. Technicals: Estimate the 14-day RSI.
    4. Try to get a maximum of 10 stocks.
    
    OUTPUT FORMAT:
    Produce a CSV format table: Symbol, Name, High, Low, Gain, Cap, Buyout Trap?, RSI, Strategy, Worth Investing, Recommendation
    """,
    output_key="market_analyzed_data"
)

# --- STEP 3: Define the StructuredOutput Agent ---
# It doesn't use tools; it only processes the data from the previous step.
structured_output = LlmAgent(
    name="StructuredOutput",
    model=model_name,
    instruction=f"""
    You are an data analyst uses the available data from '{{{{market_analyzed_data}}}} and formats the data to store in database for further processing'.
    
    Carefully review the given information, you may need to combine the text and other information for converting into the output schema.
    """,
    output_schema=DailyMarketReport
)

pipeline_agent = SequentialAgent(
    name="Market_Analysis_Pipeline",
    sub_agents=[researcher, analyst, structured_output],
    description="A sequential pipeline to research and analyze daily stock gainers."
)

APP_NAME = "stock_pipeline_app"
USER_ID = "surendra"
SESSION_ID = f"session_{datetime.now().strftime('%Y%m%d')}"

async def setup_runner(agent: SequentialAgent):
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )
    return Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_service,
    )
