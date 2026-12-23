# Twiggy Genie

## Project Overview

Twiggy Genie is a conversational AI food ordering
application that connects AI assistants with a
food commerce platform using MCP.

## Problem Statement

Traditional food ordering applications require users
to manually search restaurants, compare menus and
apply dietary and budget filters.

## Proposed Solution

Allow users to describe food requirements using
natural language.

The AI agent interprets requests and calls MCP
tools to perform validated commerce operations.

## Mandatory Requirements

- User authentication and profile management
- Restaurant search and menu retrieval
- Cart and order management
- Authenticated remote MCP server
- Multi-turn conversational AI agent
- Dietary, allergen and budget guardrails
- Explicit order confirmation
- Automated testing and AI evaluation

## Engineering Principles

- Working functionality before additional features
- Backend validation before any order placement
- Test both successful and failed operations
- Never fabricate catalogue or order information
- Document technical decisions and failures

## Development Progress

### Day 1 - 24 December 2026

Completed:
- FastAPI backend foundation.
- Official dataset loading and validation.
- Pydantic data models.
- PostgreSQL database schema.
- User authentication and profile management.
- Competition evaluation token endpoint.

### Testing

Run unit tests:

    python -m pytest tests -v

Enable PostgreSQL integration tests using PowerShell:

    $env:RUN_DB_TESTS = "1"
    python -m pytest tests -v
    Remove-Item Env:RUN_DB_TESTS

Latest combined result: 43 passed, 0 failed.

### Current status

The backend foundation and authentication are implemented.
Commerce functionality, MCP integration and the AI agent
are under development.