"""
Entry point for the Page Replacement Simulator (FIFO, LRU, Optimal).

Run:
    python main.py
"""

import tkinter as tk
from app import PageReplacementApp


def main():
    root = tk.Tk()
    PageReplacementApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()