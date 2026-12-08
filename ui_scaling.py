import tkinter as tk


def get_scale(root):
    """
    Returns Tkinter's display scaling value in pixels per point.
    """

    return float(root.tk.call("tk", "scaling"))


def scale(value, root):
    """
    Adjusts dimensions relative to the standard 96 DPI baseline.
    """

    scaling = get_scale(root)
    scale_factor = scaling / (96 / 72)

    return int(value * scale_factor)