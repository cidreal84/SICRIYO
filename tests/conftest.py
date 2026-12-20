"""Shared pytest setup: force a headless matplotlib backend for all tests."""
import matplotlib

matplotlib.use("Agg")
