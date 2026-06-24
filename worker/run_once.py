"""Fetch trending data once and exit. Used for: python worker/run_once.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app import create_app
from worker.aggregator import run_aggregation

if __name__ == "__main__":
    run_aggregation(create_app())
    print("[run_once] Done.")
