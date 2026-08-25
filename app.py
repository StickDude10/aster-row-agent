import argparse, logging, os, sys
from dotenv import load_dotenv
from agent import Agent

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

load_dotenv()

def main():
    p=argparse.ArgumentParser(); p.add_argument("--debug", action="store_true"); args=p.parse_args()
    if args.debug: logging.basicConfig(level=logging.INFO, format="%(message)s")
    agent=Agent(debug=args.debug)
    print("Aster & Row Support Agent. Type 'exit' to quit.")
    while True:
        try: user=input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt): break
        if user.lower() in {"exit","quit"}: break
        print("\nAgent:", agent.respond(user))

if __name__ == "__main__": main()
