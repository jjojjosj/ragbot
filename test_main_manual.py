#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Manual test script for main.py
Tests the RAGBotApp initialization and basic functionality
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Fix console encoding for Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from main import RAGBotApp
from src.utils import print_colored, print_separator

def test_initialization():
    """Test RAGBotApp initialization"""
    print_separator()
    print_colored("Test 1: RAGBotApp Initialization", "cyan", bold=True)
    print_separator()

    try:
        app = RAGBotApp(auto_load=True, auto_build=True, use_memory=True)
        print_colored("✅ RAGBotApp initialized successfully", "green")
        return app
    except Exception as e:
        print_colored(f"❌ Initialization failed: {e}", "red")
        raise

def test_help_command(app):
    """Test help command"""
    print_separator()
    print_colored("Test 2: Help Command", "cyan", bold=True)
    print_separator()

    try:
        app._handle_command("/help")
        print_colored("✅ Help command executed successfully", "green")
    except Exception as e:
        print_colored(f"❌ Help command failed: {e}", "red")
        raise

def test_stats_command(app):
    """Test stats command"""
    print_separator()
    print_colored("Test 3: Stats Command", "cyan", bold=True)
    print_separator()

    try:
        app._handle_command("/stats")
        print_colored("✅ Stats command executed successfully", "green")
    except Exception as e:
        print_colored(f"❌ Stats command failed: {e}", "red")
        raise

def test_question_answering(app):
    """Test question answering (non-streaming)"""
    print_separator()
    print_colored("Test 4: Question Answering", "cyan", bold=True)
    print_separator()

    try:
        question = "RAG란 무엇인가요?"
        print_colored(f"Question: {question}", "blue")
        print()

        answer = app.ask(question, streaming=False)

        print()
        print_colored(f"Answer: {answer[:200]}...", "green")
        print_colored("✅ Question answering works!", "green")
    except Exception as e:
        print_colored(f"❌ Question answering failed: {e}", "red")
        raise

def test_memory(app):
    """Test conversation memory"""
    print_separator()
    print_colored("Test 5: Conversation Memory", "cyan", bold=True)
    print_separator()

    try:
        # Check history after previous question
        history = app.agent.get_history()
        print_colored(f"History length: {len(history)}", "blue")

        if len(history) >= 2:
            print_colored("✅ Conversation memory is working", "green")
        else:
            print_colored("⚠️  History is empty or incomplete", "yellow")
    except Exception as e:
        print_colored(f"❌ Memory test failed: {e}", "red")
        raise

def main():
    """Run all tests"""
    print_colored("="*80, "magenta")
    print_colored("RAGBotApp Manual Test Suite", "magenta", bold=True)
    print_colored("="*80, "magenta")
    print()

    try:
        # Test 1: Initialization
        app = test_initialization()

        # Test 2: Help command
        test_help_command(app)

        # Test 3: Stats command
        test_stats_command(app)

        # Test 4: Question answering
        test_question_answering(app)

        # Test 5: Memory
        test_memory(app)

        # Final summary
        print_separator()
        print_colored("="*80, "green")
        print_colored("✅ All tests passed successfully!", "green", bold=True)
        print_colored("="*80, "green")
        print()
        print_colored("The main.py application is working correctly! 🎉", "green")

    except Exception as e:
        print_separator()
        print_colored("="*80, "red")
        print_colored("❌ Test suite failed", "red", bold=True)
        print_colored("="*80, "red")
        print_colored(f"Error: {e}", "red")
        sys.exit(1)

if __name__ == "__main__":
    main()
