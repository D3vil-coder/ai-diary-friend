# main.py
# Main entry point for the AI Diary Friend FastAPI application.

import sys
import os
from pathlib import Path

# Add the application's root directory to the Python path to ensure all modules can be imported correctly.
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn
import logging
from contextlib import asynccontextmanager

# Import application-specific modules.
from config import settings
from database import init_db, check_db_connection
from services.redis_service import redis_service
from services.vector_service import vector_service
from routes.chat import chat_router
from routes.insights import insights_router
from routes.diary import diary_router
from routes.logs import logs_router
from utils.db_logging_handler import DBLoggingHandler

# --- Logging Configuration ---
# Set up a comprehensive logging system to monitor application behavior.
logging.basicConfig(
    level=logging.DEBUG,  # Set the default logging level to DEBUG for detailed output.
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
# Set logging levels for specific libraries to manage verbosity.
logging.getLogger('chromadb').setLevel(logging.DEBUG)
logging.getLogger().setLevel(logging.DEBUG)
logger = logging.getLogger(__name__)

# --- Application Lifespan Management ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages application startup and shutdown events.
    This context manager ensures that services are initialized before the application starts
    and are gracefully shut down when the application stops.
    """
    # --- Startup ---
    logger.info("Starting AI Diary Friend application...")
    
    # Initialize the database and create tables if they don't exist.
    init_db()

    # Add a custom logging handler to store logs in the database.
    db_handler = DBLoggingHandler()
    db_handler.setLevel(logging.INFO)
    logging.getLogger().addHandler(db_handler)

    try:
        # Verify the database connection.
        if not check_db_connection():
            raise Exception("Database connection failed")
        logger.info("Database connection verified")
        
        # Connect to the Redis server for caching and session management.
        logger.info("Connecting to Redis...")
        await redis_service.connect()
        
        # The vector service is initialized in its constructor, so we just log its readiness.
        logger.info("Vector service ready")
        
        logger.info("All services initialized successfully")
        
        # Yield control to the application.
        yield
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    
    finally:
        # --- Shutdown ---
        logger.info("Shutting down AI Diary Friend...")
        try:
            # Disconnect from the Redis server.
            await redis_service.disconnect()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

# --- FastAPI Application Initialization ---
# Create the main FastAPI application instance with metadata.
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI Diary Friend - Your personal emotional companion",
    version="1.0.0",
    lifespan=lifespan,  # Use the lifespan context manager for startup/shutdown events.
    docs_url="/api/docs",  # URL for the interactive API documentation (Swagger UI).
    redoc_url="/api/redoc",  # URL for the alternative API documentation (ReDoc).
)

# --- CORS Middleware Configuration ---
# Configure Cross-Origin Resource Sharing (CORS) to allow the frontend to communicate with the backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,  # List of allowed origins.
    allow_credentials=True,  # Allow cookies to be included in cross-origin requests.
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # Allowed HTTP methods.
    allow_headers=["*"],  # Allowed HTTP headers.
)

# --- API Endpoints ---

@app.get("/health")
async def health_check():
    """
    Provides a health check endpoint to monitor the status of the application and its services.
    Returns a 200 OK response if all services are healthy, otherwise returns a 500 error.
    """
    try:
        # Check the health of each critical service.
        db_healthy = check_db_connection()
        redis_healthy = await redis_service.health_check()
        vector_stats = await vector_service.get_collection_stats("health_check")
        vector_healthy = isinstance(vector_stats, dict)
        
        # Determine the overall application status.
        is_healthy = all([db_healthy, redis_healthy, vector_healthy])
        
        return {
            "status": "healthy" if is_healthy else "unhealthy",
            "services": {
                "database": "healthy" if db_healthy else "unhealthy",
                "redis": "healthy" if redis_healthy else "unhealthy", 
                "vector_db": "healthy" if vector_healthy else "unhealthy"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")

# --- API Routers ---
# Include the API routers for different functionalities of the application.
app.include_router(chat_router, prefix=f"{settings.API_V1_STR}/chat", tags=["chat"])
app.include_router(insights_router, prefix=f"{settings.API_V1_STR}/insights", tags=["insights"]) 
app.include_router(diary_router, prefix=f"{settings.API_V1_STR}/diary", tags=["diary"])
app.include_router(logs_router, prefix=f"{settings.API_V1_STR}/logs", tags=["logs"])

@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Serves a welcoming HTML page for the root endpoint.
    This page provides basic information about the application and links to the API documentation.
    """
    return """
    <html>
        <head>
            <title>AI Diary Friend</title>
            <style>
                body { 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    max-width: 800px; 
                    margin: 40px auto; 
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    min-height: 100vh;
                }
                .container {
                    background: rgba(255, 255, 255, 0.1);
                    padding: 40px;
                    border-radius: 20px;
                    backdrop-filter: blur(10px);
                    text-align: center;
                }
                h1 { color: #ffffff; margin-bottom: 10px; }
                p { color: #e0e0e0; font-size: 18px; margin: 20px 0; }
                .links { margin-top: 30px; }
                .links a {
                    color: #ffffff;
                    text-decoration: none;
                    background: rgba(255, 255, 255, 0.2);
                    padding: 12px 24px;
                    border-radius: 25px;
                    margin: 0 10px;
                    display: inline-block;
                    transition: all 0.3s ease;
                }
                .links a:hover {
                    background: rgba(255, 255, 255, 0.3);
                    transform: translateY(-2px);
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🌟 AI Diary Friend</h1>
                <p>Your personal emotional companion is ready to listen</p>
                <p>A safe space to share your thoughts, track your emotions, and grow with AI-powered insights</p>
                
                <div class="links">
                    <a href="/api/docs">📚 API Documentation</a>
                    <a href="/health">💗 Health Check</a>
                </div>
                
                <div style="margin-top: 40px; font-size: 14px; opacity: 0.8;">
                    <p>✨ Features:</p>
                    <p>• Emotional conversation & support<br>
                       • Smart memory & context linking<br>  
                       • Weekly & monthly insights<br>
                       • Gen-Z friendly communication</p>
                </div>
            </div>
        </body>
    </html>
    """

# --- Global Exception Handler ---
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Catches any unhandled exceptions that occur during request processing.
    This ensures that the application returns a generic 500 error instead of crashing.
    """
    logger.error(f"Global exception: {exc}", exc_info=True)
    return {"error": "An internal server error occurred", "status": 500}

# --- Main Execution Block ---
if __name__ == "__main__":
    # Run the FastAPI application using Uvicorn, an ASGI server.
    uvicorn.run(
        "main:app",
        host="0.0.0.0",  # Listen on all available network interfaces.
        port=8000,  # The port to run the application on.
        reload=True,  # Enable auto-reloading for development.
        log_level="debug",
        access_log=True
    )