"""
MHT Viewer - Entry point
"""
import tkinter as tk

from app.viewer_app import MHTViewerApp


if __name__ == "__main__":
    root = tk.Tk()
    app = MHTViewerApp(root)
    app.run()
