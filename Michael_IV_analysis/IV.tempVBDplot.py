
import matplotlib.pyplot as plt
import numpy as np
import os
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FormatStrFormatter


def set_plot_style():
    plt.rcParams.update({
        # White background and clean axes
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "black",
        "axes.linewidth": 1.0,


        # ROOT font 42 is a sans-serif style
        "font.family": "helvetica",
        "font.size": 13,

        # Axis labels, tick labels, and titles
        "axes.labelsize": 14,
        "axes.labelcolor": "black",
        "axes.xmargin": 0.05,  # optional spacing around plotted data
        "xaxis.labellocation": "right",
        "yaxis.labellocation": "top",
        "xtick.labelsize": 12,
        "ytick.labelsize": 12,
        "xtick.color": "black",
        "ytick.color": "black",
        "axes.titleweight": "normal",

        # Lines and legend
        "lines.linewidth": 2,
        "legend.frameon": False,

        # Similar to a subtle dashed grid
        "axes.grid": True,
        "grid.linestyle": "--",
        "grid.alpha": 0.6,
        "grid.color": "0.7",

        # Similar color palette
        "image.cmap": "viridis",

        "xtick.top": True,          # ROOT SetPadTickX(1)
        "ytick.right": True,        # ROOT SetPadTickY(1)
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.size": 5,      # tick length, in points
        "ytick.major.size": 5,
        "xtick.major.width": 1,
        "ytick.major.width": 1,
    })
set_plot_style()


# =========================================================================================
# This code generates plots of the breakdown voltage as a function of operating temperature
# =========================================================================================

test_temps = [16.0, 17.5, 19.0, 20.5, 22.0]
tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101'
#tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802'
#tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506'
tray_ID = os.path.basename(tray_folder)
print("Tray ID:", tray_ID)

temp_study_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study'
temp_study_summaries = os.path.join(temp_study_folder, 'summaries')
plots_folder = os.path.join(temp_study_folder, 'plots')
plots_tray_folder = os.path.join(plots_folder, tray_ID)
plots_VBDtemp_folder = os.path.join(plots_tray_folder, "VBD Vs. Temp")
os.makedirs(plots_VBDtemp_folder, exist_ok = True)

summaries_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/251113-2101'

methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]

RelDer_file = os.path.join(summaries_folder, "Relative Derivative")
InvDer_file = os.path.join(summaries_folder, "Inverse Derivative")
SecDer_file = os.path.join(summaries_folder, "Second Derivative")
Tangent_file = os.path.join(summaries_folder, "Tangent")
Parabolic_file = os.path.join(summaries_folder, "Parabolic")

method_files = {RelDer_file: "Relative Derivative", 
                InvDer_file: "Inverse Derivative", 
                SecDer_file: "Second Derivative",
                Tangent_file: "Tangent", 
                Parabolic_file: "Parabolic"}

history_key = {}
for method_file, method in method_files.items():
    with open(method_file, 'r') as f:
        lines = f.readlines()
        
        for i, line in enumerate(lines):
            if "SiPM Index:" in line:
                sipm_index = int(float(line.split(":")[1].strip()))

                if sipm_index not in history_key:
                    history_key[sipm_index] = {}

                if method not in history_key: 
                    history_key[sipm_index][method] = {"temps": [], "VBD": []}

                blocks = lines[i+1:i+6]

            
                for entry in blocks:
                    chunks = entry.split()
                    # print(entry)
                    # print(chunks)
                    
                    if len(chunks) == 2:
                        temp, VBD = chunks[0], chunks[1]

                        # Determine the entries with no data, none, na
                        if temp.lower() in ["No", "none", "NA"] or VBD.lower() in ["No", "none", "NA"]:
                            continue

                        # Convert valid entries to floats
                        temp = float(temp)
                        VBD = float(VBD)

                        history_key[sipm_index][method]["temps"].append(temp)
                        history_key[sipm_index][method]["VBD"].append(VBD)

abbreviations = {
    "Relative Derivative": "RD",
    "Inverse Derivative": "INV",
    "Second Derivative": "SEC",
    "Tangent": "TAN",
    "Parabolic": "PARA"
}

trays = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101',
        '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802',
        '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506']

tray_IDs = [os.path.basename(tray) for tray in trays]

print(tray_IDs)
SPS_map = {}

for tray, tray_ID in zip(trays, tray_IDs):
    # Initialize dictionary for each tray
    SPS_map[tray_ID] = {}

    temp_folders = sorted([f for f in os.listdir(tray) if os.path.isdir(os.path.join(tray, f))])
    # Grabs the SPS breakdown voltage for each temperature
    for temp_folder in temp_folders:

        # Paths
        temp_folder_path = os.path.join(tray, temp_folder)
        summary_folder = os.path.join(temp_folder_path, 'summary')
        SPS_file = os.path.join(summary_folder, 'SPS summary')
        nominal_temp = float(temp_folder.replace("C", ""))

        if not os.path.isfile(SPS_file):
            continue

        # Opens the SPS summary file
        with open(SPS_file, 'r') as f:
            lines = f.readlines()

        for line in lines:
            parts = line.split()
            if len(parts) == 6:
                try: 
                    SIPMindex = int(parts[0])
                    SPSraw = float(parts[1]) # Uses SPS raw rather than the temperature corrected
                    SPScor = float(parts[2])
                    avg_temp = float(parts[3])

                    # Initialize SiPM dictionary if necessary
                    if SIPMindex not in SPS_map[tray_ID]:
                        SPS_map[tray_ID][SIPMindex] = {"temps": [], "VBD": [], "nominal_temps": []}

                    # Appends data to the SPS_map
                    SPS_map[tray_ID][SIPMindex]["temps"].append(avg_temp)
                    SPS_map[tray_ID][SIPMindex]["VBD"].append(SPSraw)
                    SPS_map[tray_ID][SIPMindex]["nominal_temps"].append(nominal_temp)

                except ValueError:
                    continue

set_plot_style()

temp_coef = []
VBD_nominal = []
sipm_indices = []
tray_indices = []


sipm = 70
tray_ID = "251113-2101"  # Replace with the desired tray ID
fig = plt.figure(figsize=(14, 8))
gs = gridspec.GridSpec(2, 3, figure=fig)

ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])
ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0])
ax5 = fig.add_subplot(gs[1, 1])
ax6 = fig.add_subplot(gs[1, 2])
text_ax = fig.add_subplot(gs[1, 2])
text_ax.axis('off')  # Hides gridlines, ticks, and borders

axes = [ax1, ax2, ax3, ax4, ax5, ax6]

slope_results = {}

for i, method in enumerate(methods):
    
    ax = axes[i]
    temps = np.array(history_key[sipm][method]["temps"], dtype = float)
    VBD = np.array(history_key[sipm][method]["VBD"], dtype = float)

    coeffs, cov = np.polyfit(temps, VBD, 1, cov = True)

    slope = coeffs[0]
    intercept = coeffs[1]
    slope_err = np.sqrt(cov[0,0])

    # Store slope and uncertainty
    slope_results[method] = {
        "slope": slope,
        "intercept": intercept,
        "error": slope_err
    }

    equation_label = f"$V_{{BD}}$= {slope:.4f}x + {intercept:.3f}"

    fig.suptitle(f'SiPM {sipm}: Breakdown Voltage Vs. Temperature')
    ax.set_title(method, weight = 'bold')
    ax.scatter(temps, VBD, color = 'blue', label = 'SiPM data')
    ax.plot(temps, slope * temps + intercept, color = 'red', label = equation_label)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.tick_params(axis='both', which='major', labelsize=12)
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    ax.set_xlabel("Temperature [°C]")
    ax.set_ylabel("Breakdown Voltage [V]")
    #ax.legend(fontsize=12, loc = 'upper left')

SPS_temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype = float)
SPS_VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype = float)
coeffs, cov = np.polyfit(SPS_temps, SPS_VBD, 1, cov = True)
SPS_slope = coeffs[0]
SPS_intercept = coeffs[1]   

ax6.scatter(SPS_temps, SPS_VBD, color = 'blue', label = 'SiPM data')
ax6.plot(SPS_temps, SPS_slope * SPS_temps + SPS_intercept, color = 'red', label = f" $V_{{BD}}$= {SPS_slope:.4f}x + {SPS_intercept:.3f}")
ax6.set_title("SPS", weight = 'bold')
ax6.grid(True, linestyle='--', alpha=0.6)
ax6.set_xlabel("Temperature [°C]")
ax6.set_ylabel("Breakdown Voltage [V]")
#ax6.legend(fontsize=12, loc = 'upper left')
ax6.tick_params(axis='both', which='major', labelsize=12)
ax6.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))

# box_lines = ["Temperature Coefficient Summary", f"{tray_ID}-{sipm}","-" * 31]

# for method, vals in slope_results.items():
#     abbr = abbreviations.get(method, method)
#     line = f"{abbr} = {vals['slope']:.4f} ± {vals['error']:.4f} V/°C"
#     box_lines.append(line)

# text_ax = fig.add_subplot(gs[1, 2])
# text_ax.axis('off')
# box_text = "\n".join(box_lines)
# text_ax.text(0.05, 0.5, box_text, transform=text_ax.transAxes, fontsize=10, verticalalignment='center', family='monospace', bbox=dict(boxstyle='round,pad=0.8', facecolor='white', edgecolor='gray', alpha=0.9))
# plot_name = os.path.join(plots_VBDtemp_folder, f"SiPM_{sipm}_VBD_Vs_Temp.png")
plt.tight_layout()
#plt.savefig(plot_name, dpi=100, bbox_inches='tight')
#plt.close()
plt.show()
#print(f"Plotting for tray {tray_ID} is now finished")

"""
for sipm in history_key:
    # print(sipm, {method: len(history_key[sipm][method]["VBD"]) for method in methods})
    print(f"Plotting Breakdown Voltage vs. Temperature for sipm {sipm}")
    if any(len(history_key[sipm][method]["VBD"]) < 3 for method in methods):
        print(f"Skipping SiPM {sipm}: insufficient data")
        continue
    fig = plt.figure(figsize=(14, 8))
    gs = gridspec.GridSpec(2, 3, figure=fig)

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])
    ax4 = fig.add_subplot(gs[1, 0])
    ax5 = fig.add_subplot(gs[1, 1])

    text_ax = fig.add_subplot(gs[1, 2])
    text_ax.axis('off')  # Hides gridlines, ticks, and borders

    axes = [ax1, ax2, ax3, ax4, ax5]

    slope_results = {}

    for i, method in enumerate(methods):
        
        ax = axes[i]
        temps = np.array(history_key[sipm][method]["temps"], dtype = float)
        VBD = np.array(history_key[sipm][method]["VBD"], dtype = float)

        coeffs, cov = np.polyfit(temps, VBD, 1, cov = True)

        slope = coeffs[0]
        intercept = coeffs[1]
        slope_err = np.sqrt(cov[0,0])

        # Store slope and uncertainty
        slope_results[method] = {
            "slope": slope,
            "intercept": intercept,
            "error": slope_err
        }

        equation_label = f"$V_{{BD}}$= {slope:.4f}x + {intercept:.3f}"
    
        fig.suptitle(f'SiPM {sipm}: Breakdown Voltage Vs. Temperature')
        ax.set_title(method, weight = 'bold')
        ax.plot(temps, slope * temps + intercept, color = 'red', label = equation_label)
        ax.scatter(temps, VBD, color = 'blue', label = 'SiPM data')
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.tick_params(axis='both', which='major', labelsize=12)
        ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
        ax.set_xlabel("Temperature (°C)")
        ax.set_ylabel("Breakdown Voltage (V)")
        ax.legend(fontsize=12, loc = 'upper left')

    box_lines = ["Temperature Coefficient Summary", f"{tray_ID}-{sipm}","-" * 31]

    for method, vals in slope_results.items():
        abbr = abbreviations.get(method, method)
        line = f"{abbr} = {vals['slope']:.4f} ± {vals['error']:.4f} V/°C"
        box_lines.append(line)

    text_ax = fig.add_subplot(gs[1, 2])
    text_ax.axis('off')
    box_text = "\n".join(box_lines)
    text_ax.text(0.05, 0.5, box_text, transform=text_ax.transAxes, fontsize=10, verticalalignment='center', family='monospace', bbox=dict(boxstyle='round,pad=0.8', facecolor='white', edgecolor='gray', alpha=0.9))
    plot_name = os.path.join(plots_VBDtemp_folder, f"SiPM_{sipm}_VBD_Vs_Temp.png")
    plt.tight_layout()
    plt.savefig(plot_name, dpi=100, bbox_inches='tight')
    plt.close()
print(f"Plotting for tray {tray_ID} is now finished")
"""