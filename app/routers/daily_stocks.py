from datetime import datetime
from fastapi import APIRouter
from google.genai import types
from app.config import settings
from app.services.agents import setup_runner, pipeline_agent

router = APIRouter()

APP_NAME = settings.APP_NAME
USER_ID  = "surendra"
SESSION_ID = f"session_{datetime.now().strftime('%Y%m%d')}"

@router.get(path="/daily_stocks")
async def get_stock_analysis():
    runner = await setup_runner(agent=pipeline_agent)
    user_query = "Run the high-quality REAL TIME stock gainer analysis."
    new_message = types.Content(role="user", parts=[types.Part(text=user_query)])
    
    final_data = None
    
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=new_message
    ):
        # We catch the final response which contains your Pydantic model (DailyMarketReport)
        if event.is_final_response():
            # ADK returns content as text; if using structured output,
            # you can access the model or parse the JSON string.
            if event.content and event.content.parts:
                final_data = event.content.parts[0].text
            
    return {"status": "success", "data": final_data}
