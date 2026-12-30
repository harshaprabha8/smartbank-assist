
from fastapi import FastAPI

from src.api.routes import (
    customers,
    accounts,
    cards,
    transactions,
    customer_interactions,
    disputes,
    application_metadata,
    ai_conversations 
)

app = FastAPI(
    title="SmartBank Assist API",
    description="Banking REST API",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Customer Interactions",
            "description": "Manage customer interaction records stored in MongoDB"
        },
        {
            "name": "Disputes",
            "description": "Manage customer dispute records stored in MongoDB"
        },
        {
            "name": "Application Metadata",
            "description": "Manage application metadata records stored in MongoDB"
        },
        {
            "name": "AI Conversation History",
            "description": "Manage AI conversation history records stored in MongoDB"
        }
    ]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SmartBank Assist API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(customers.router)
app.include_router(accounts.router)
app.include_router(cards.router)
app.include_router(transactions.router)
app.include_router(customer_interactions.router)
app.include_router(disputes.router)
app.include_router(application_metadata.router)
app.include_router(ai_conversations.router)