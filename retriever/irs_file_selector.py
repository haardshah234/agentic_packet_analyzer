import tkinter as tk
from tkinter import filedialog

def fetch_irs():
    """
    Open a file-selection dialog and retrieve the path of an IRS document.

    Displays a Tkinter file dialog that allows the user to select
    an IRS (Interface Requirements Specification) document in
    Microsoft Word format.

    The dialog accepts .doc and .docx files. If the user closes
    the dialog without selecting a file, the selection dialog
    is displayed again until a valid file path is returned.

    Returns:
        str: Absolute filesystem path of the selected IRS document.

    Note:
        Requires a graphical desktop environment capable of
        displaying Tkinter windows.
    """
    root = tk.Tk()
    root.withdraw()
    filepath = None
    while not filepath:
        filepath = filedialog.askopenfilename(title="Select an IRS", filetypes=[("Word Documents","*.doc *.docx")])
    return filepath