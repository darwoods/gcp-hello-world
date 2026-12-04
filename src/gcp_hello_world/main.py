# A simple Cloud Run hybrid demo

import logging

import gradio as gr
from fastapi import FastAPI

from .logging_config import setup_logging
from .logic import generate_greeting
from .ui import build_gradio_app

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Cloud Run Hybrid Test")
logger.info("Cloud Run Hybrid Test initialized")


@app.get("/health")
async def health():
    return {
        "status": "running",
        "try_api": "/api/greet?name=Developer",
        "try_swagger_docs": "/docs",
        "try_gradio_ui": "/",
    }


@app.get("/api/greet")
async def api_greet(name: str = "World"):
    return generate_greeting(name)


# Mount the Gradio interface at the root URL /
gradio_app = build_gradio_app()
app = gr.mount_gradio_app(app, gradio_app, path="/")
