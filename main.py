"""
Employee Attrition Prediction System - Main Application Entry Point
"""
import sys
import os
import logging
import tkinter as tk
from tkinter import messagebox

# Ensure project root is on path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

import customtkinter as ctk

from utils.logger import setup_logger
from utils.database import DatabaseManager
from utils.helpers import ensure_directories, load_settings, save_settings
from src.app_shell import AppShell


def main():
    ensure_directories()
    logger = setup_logger()
    logger.info("Starting Employee Attrition Prediction System")

    try:
        # Initialize database
        db = DatabaseManager()
        db.initialize()

        # Set appearance mode
        settings = load_settings()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        app = AppShell(db=db, settings=settings)
        app.protocol("WM_DELETE_WINDOW", lambda: on_close(app, db, logger))
        app.mainloop()
    except Exception as e:
        logger.exception("Fatal error during startup")
        try:
            messagebox.showerror("Startup Error", f"Failed to start application:\n{e}")
        except Exception:
            print(f"Fatal error: {e}")
        sys.exit(1)


def on_close(app, db, logger):
    try:
        db.close()
        logger.info("Application closed cleanly")
    except Exception:
        logger.exception("Error during shutdown")
    app.destroy()


if __name__ == "__main__":
    main()