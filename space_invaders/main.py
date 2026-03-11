"""Entry point for Space Invaders Epic Edition"""

from .game import run_game
import sys


def main():
    print("🚀 Launching SPACE INVADERS EPIC EDITION...")
    print("Built by Grok Engineer • Perfect for X.com demos!")
    print("=" * 50)
    
    final_score = run_game()
    
    print(f"\n🎮 Game Over! Final Score: {final_score}")
    print("Thank you for playing! Share your high score on X.com 🔥")
    print("Made with advanced AI coding capabilities")


if __name__ == "__main__":
    main()
