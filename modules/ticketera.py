from utils.downloader import download_and_run


def run_xprinter(parent):
    download_and_run(parent, "xprinter.zip", "Driver XPrinter")


def run_epson_ii(parent):
    download_and_run(parent, "epson_ii.zip", "Driver Epson II")


def run_epson_iii(parent):
    download_and_run(parent, "epson_iii.zip", "Driver Epson III")
