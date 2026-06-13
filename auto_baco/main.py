"""Auto BACO - Business Assurance and Control Optimization Agent

A minimalist agentic system for compliance audit preparation.
Analyzes regulations, identifies RAUs, and generates challenge questions.

Usage:
    python main.py

Environment variables (.env file):
    DEEPSEEK_API_KEY=your_api_key_here
    DEEPSEEK_BASE_URL=https://api.deepseek.com (optional)
    DEEPSEEK_MODEL=deepseek-chat (optional)
"""

import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.agent import Agent
from core.planner import Planner
from core.skill_router import SkillRouter
from core.memory import Memory
from core.config import config
from core.llm import LLM
from adapters.rest_adapter import RESTAdapter
import json


def print_banner():
    """Print welcome banner."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                      AUTO BACO MVP                            ║
║        Business Assurance and Control Optimization            ║
║                  Powered by DeepSeek                          ║
╚══════════════════════════════════════════════════════════════╝
""")


def print_results(results):
    """
    Pretty print agent results.

    Args:
        results: List of result dictionaries from agent
    """
    print("\n" + "=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60 + "\n")

    for i, result in enumerate(results, 1):
        step = result["step"]
        output = result["output"]

        print(f"\nStep {i}: {step['task']}")
        print("-" * 60)

        # Pretty print based on output type
        if isinstance(output, dict):
            print(json.dumps(output, indent=2))
        else:
            print(output)
        print()


def initialize_components():
    """Initialize all Auto BACO components."""
    print("Initializing components...")

    # Load configuration
    if not config.validate():
        print("\n⚠️  WARNING: Missing configuration. Using mock mode.")
        print("   To use DeepSeek LLM:")
        print("   1. Create a .env file")
        print("   2. Add: DEEPSEEK_API_KEY=your_key_here")
        print("   3. Optionally: DEEPSEEK_BASE_URL=https://api.deepseek.com")
        print()

    # Initialize LLM
    llm = LLM(config)
    if llm.is_available():
        print("✓ LLM (DeepSeek) initialized")
    else:
        print("⚠️  LLM not available - using mock responses")

    # Initialize REST adapter
    rest_adapter = RESTAdapter(config)
    if rest_adapter.is_available():
        print("✓ REST adapter initialized")
    else:
        print("⚠️  REST adapter not available - using mock responses")

    # Initialize memory
    memory = Memory(memory_dir=config.get("app.memory_dir"))
    context = memory.get_context()
    print(f"✓ Memory loaded ({len(context)} characters)")

    # Initialize router with dependencies
    router = SkillRouter(llm=llm, rest_adapter=rest_adapter)
    print(f"✓ Skill router ready ({len(router.list_skills())} skills)")

    # Initialize planner with dependencies
    planner = Planner(llm=llm, skill_router=router)
    print("✓ Planner initialized")

    # Initialize agent
    agent = Agent(planner, router)
    print("✓ Agent ready\n")

    return agent, router


def run_demo():
    """Run the demo workflow."""
    print_banner()

    # Initialize components
    agent, router = initialize_components()

    # Print available skills
    print("Available skills:")
    for skill in router.list_skills():
        print(f"  • {skill}")
    print()

    # Run the demo request
    demo_request = """
    Review the Wire Transfer RAU assessment
    and generate BACO challenge questions
    """

    results = agent.run(demo_request)

    # Print results
    print_results(results)

    # Save results to file
    output_dir = config.get("app.output_dir", "output")
    output_file = os.path.join(output_dir, "results.json")
    os.makedirs(output_dir, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\n✓ Results saved to {output_file}")


def interactive_mode():
    """Run in interactive mode."""
    print_banner()

    # Initialize components
    agent, router = initialize_components()

    print("Auto BACO Interactive Mode")
    print("Type 'quit' or 'exit' to end session")
    print("Type 'skills' to see available skills")
    print("Type 'help' for usage information\n")

    while True:
        try:
            user_input = input("\n> ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit"]:
                print("\nGoodbye!")
                break

            if user_input.lower() == "skills":
                print("\nAvailable skills:")
                for skill in router.list_skills():
                    print(f"  • {skill}")
                continue

            if user_input.lower() == "help":
                print("""
Auto BACO Commands:
  skills     - List available skills
  help       - Show this help message
  quit/exit  - Exit interactive mode
  
Example requests:
  - "Assess the Wire Transfer RAU"
  - "Generate challenge questions for Journal Entry controls"
  - "Review SOX 404 compliance for Payment Processing"
                """)
                continue

            # Run the agent
            results = agent.run(user_input)
            print_results(results)

        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Auto BACO - Business Assurance and Control Optimization Agent"
    )
    parser.add_argument(
        "--mode",
        choices=["demo", "interactive"],
        default="demo",
        help="Run mode: demo (runs predefined example) or interactive (command prompt)",
    )
    parser.add_argument(
        "--request", type=str, help="Single request to process (only in demo mode)"
    )

    args = parser.parse_args()

    if args.mode == "interactive":
        interactive_mode()
    else:
        if args.request:
            # Custom request
            print_banner()
            agent, router = initialize_components()
            results = agent.run(args.request)
            print_results(results)
        else:
            # Run demo
            run_demo()


if __name__ == "__main__":
    main()
