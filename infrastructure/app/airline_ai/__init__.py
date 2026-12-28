"""Airline AI platform: the small working version of the shared data and AI platform.

Every service in this package runs from one image with a different command, so a class can build
one image and run the whole platform. In production each service gets its own image, identity and
release pipeline (see infrastructure/architecture.md, ADR-05).

All data here is synthetic. No real airline, passenger or flight is described.
"""

__version__ = "0.1.0"
