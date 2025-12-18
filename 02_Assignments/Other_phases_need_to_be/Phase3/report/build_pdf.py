from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
from pathlib import Path

out = Path(__file__).resolve().parent
pdf_path = out / "rep.pdf"

title = "Phase 3: Wireless AODV Simulation & Distance-Vector Implementation"
author = "Advanced Computer Networks"

with PdfPages(pdf_path) as pdf:
    # Page 1: title and abstract
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.suptitle(title, fontsize=14)
    plt.axis("off")
    text = (
        "Author: " + author + "\n\n"
        "Abstract:\nThis report documents the wireless AODV NS-2 experiments (mobility vs. PDR) "
        "and the Distance-Vector C++ implementation (convergence and poisoning). It includes methodology, results, plots and analysis.\n\n"
        "Note: This PDF was generated automatically and contains placeholder plots."
    )
    plt.text(0.01, 0.95, text, va="top", wrap=True)
    pdf.savefig(fig)
    plt.close()

    # Page 2: PDR plot
    pdr_img = out / "pdr_vs_speed.png"
    if pdr_img.exists():
        fig2 = plt.figure(figsize=(8.27, 11.69))
        plt.imshow(plt.imread(str(pdr_img)))
        plt.axis("off")
        plt.title("Packet Delivery Ratio vs Node Speed (Placeholder)")
        pdf.savefig(fig2)
        plt.close()

    # Page 3: Delay plot
    delay_img = out / "delay_vs_speed.png"
    if delay_img.exists():
        fig3 = plt.figure(figsize=(8.27, 11.69))
        plt.imshow(plt.imread(str(delay_img)))
        plt.axis("off")
        plt.title("Delay vs Node Speed (Placeholder)")
        pdf.savefig(fig3)
        plt.close()

print("Created PDF at", pdf_path)


