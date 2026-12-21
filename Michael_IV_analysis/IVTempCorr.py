
import matplotlib.pyplot as plt
import numpy as np
import os
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FormatStrFormatter
from matplotlib.ticker import FuncFormatter

# =========================================================================================
# This code generates plots of the breakdown voltage as a function of operating temperature
# =========================================================================================

test_temps = [16.0, 17.5, 19.0, 20.5, 22.0]
tray_folders = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101', 
         '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802',
         '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506']

tray_IDs = [os.path.basename(folder) for folder in tray_folders]
print("Tray ID:", tray_IDs)

temp_study_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study'
temp_study_summaries = os.path.join(temp_study_folder, 'summaries')

summaries_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506'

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

IV_map = {}
# Builds the IV_map from the summary file
for tray_ID in tray_IDs:
    summaries_folder = os.path.join(temp_study_summaries, tray_ID)

    IV_map[tray_ID] = {}

    for method in methods:
        method_file = os.path.join(summaries_folder, method)

        with open(method_file, 'r') as f:
            lines = f.readlines()

            # Goes line by line in the summary file to determine the breakdown voltage for each method
            for i, line in enumerate(lines):
                if "SiPM Index:" in line:
                    sipm_index = int(float(line.split(":")[1].strip()))

                    # Initialize the IV_map by sipm
                    if sipm_index not in IV_map[tray_ID]:
                        IV_map[tray_ID][sipm_index] = {}

                    # Initializes the IV_map by method
                    if method not in IV_map[tray_ID][sipm_index]: 
                        IV_map[tray_ID][sipm_index][method] = {"temps": [], "VBD": []}

                    # Determines the blocks containing the sipm index and its breakdown voltage for each method
                    blocks = lines[i+1:i+6]

                    # Maps the breakdown voltage values into the IV_map
                    for entry in blocks:
                        chunks = entry.split()
                        
                        if len(chunks) == 2:
                            temp, VBD = chunks[0], chunks[1]

                            # Determine the entries with no data, none, na
                            if temp.lower() in ["No", "none", "NA"] or VBD.lower() in ["No", "none", "NA"]:
                                continue

                            # Convert valid entries to floats
                            temp = float(temp)
                            VBD = float(VBD)

                            IV_map[tray_ID][sipm_index][method]["temps"].append(temp)
                            IV_map[tray_ID][sipm_index][method]["VBD"].append(VBD)

# Map for the temperature coefficients
slope_vbd = {}

# Determines the temperature coefficients for each sipm
for tray_ID in tray_IDs:

    slope_vbd[tray_ID] = {}

    for method in methods:
        slope_vbd[tray_ID][method] = {
            "sipm": [],
            "vbd_25": [],
            "slopes": [],
            "slope_errors": []
        }

        counts = {}
    for sipmindex in IV_map[tray_ID]:

        temps = IV_map[tray_ID][sipmindex][method]["temps"]
        n = len(np.unique(temps))
        counts[n] = counts.get(n, 0) + 1

    

        # if sipmindex in bad_sipms.get(tray_ID, set()):
        #     print(f"Skipping SiPM {sipmindex} in tray {tray_ID} (bad test)")
        #     continue
    
        for method in methods:
            temps = np.array(IV_map[tray_ID][sipmindex][method]["temps"], dtype = float)
            VBD = np.array(IV_map[tray_ID][sipmindex][method]["VBD"], dtype = float)

            # Remove invalid VBD values and temperatures 
            valid = np.isfinite(VBD) & np.isfinite(temps)
            temps_valid = temps[valid]
            VBD_valid = VBD[valid]


            # Need at least 4 unique temperatures
            if len(np.unique(temps_valid)) < 4:
                continue

            # Linear fit
            coeffs, cov = np.polyfit(temps_valid, VBD_valid, 1, cov = True)

            slope = coeffs[0]
            intercept = coeffs[1]

            slope_err = np.sqrt(cov[0, 0])

            vbd_corrected_at_25 = slope * 25 + intercept

            slope_vbd[tray_ID][method]["sipm"].append(sipm_index)
            slope_vbd[tray_ID][method]["vbd_25"].append(vbd_corrected_at_25)
            slope_vbd[tray_ID][method]["slopes"].append(slope * 1000)
            slope_vbd[tray_ID][method]["slope_errors"].append(slope_err * 1000)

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

for tray_ID in tray_IDs:

    for sipm in SPS_map[tray_ID]:
        SPS_temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype = float)
        SPS_VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype = float)


        # Remove invalid VBD values and temperatures 
        valid = np.isfinite(SPS_VBD) & np.isfinite(SPS_temps)
        SPS_temps_valid = SPS_temps[valid]
        SPS_VBD_valid = SPS_VBD[valid]

        # Need at least 4 unique temperatures
        if len(np.unique(SPS_temps_valid)) < 4:
            continue

        # Linear fit
        coeffs, cov = np.polyfit(SPS_temps_valid, SPS_VBD_valid, 1, cov = True)

        SPS_slope = coeffs[0]
        SPS_intercept = coeffs[1]

        SPS_slope_err = np.sqrt(cov[0, 0])

        # slope_vbd[tray_ID]["SPS"]["sipm"].append(sipm)
        # slope_vbd[tray_ID]["SPS"]["vbd_25"].append(SPS_slope * 25 + SPS_intercept)
        # slope_vbd[tray_ID]["SPS"]["slopes"].append(SPS_slope * 1000)
        # slope_vbd[tray_ID]["SPS"]["slope_errors"].append(SPS_slope_err * 1000)

"""

    for sipmindex in history_key[tray_ID]:

        if sipmindex in bad_sipms.get(tray_ID, set()):
            print(f"Skipping SiPM {sipmindex} in tray {tray_ID} (bad test)")
            continue

        temps = np.array(history_key[tray_ID][sipmindex]["temps"])

        for method in methods:

            VBD = np.array(history_key[tray_ID][sipmindex][method], dtype = float)

            # Remove invalid VBD values
            valid = np.isfinite(VBD) & np.isfinite(temps)

            temps_fit = temps[valid]
            VBD_fit = VBD[valid]

            # Need at least two different temperatures
            if len(np.unique(temps_fit)) <= 2:
                #print("  Not enough temperature points for a fit.")
                continue

            if len(np.unique(temps_fit)) >= 4:

                # Linear fit
                coeffs, cov = np.polyfit(temps_fit, VBD_fit, 1, cov=True)

                slope = coeffs[0]
                intercept = coeffs[1]

                slope_err = np.sqrt(cov[0, 0])
            else:
                continue

            vbd_corrected_at_25 = slope * 25 + intercept

            slope_vbd[tray_ID][method]["sipm"].append(sipmindex)
            slope_vbd[tray_ID][method]["vbd_25"].append(vbd_corrected_at_25)
            slope_vbd[tray_ID][method]["slopes"].append(slope * 1000)
"""
"""
# ---------------------------------------------------------------------------
# Creates and saves plots of breakdown voltage against temperature (one tray)
# ---------------------------------------------------------------------------

plots_folder = os.path.join(temp_study_folder, 'plots')
plots_tray_folder = os.path.join(plots_folder, tray_ID)
plots_VBDtemp_folder = os.path.join(plots_tray_folder, "VBD Vs. Temp")
os.makedirs(plots_VBDtemp_folder, exist_ok = True)

abbreviations = {
    "Relative Derivative": "RD",
    "Inverse Derivative": "INV",
    "Second Derivative": "SEC",
    "Tangent": "TAN",
    "Parabolic": "PARA"
}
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


"""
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

    # temp_coeffs1 = np.array(slope_vbd["251113-2101"][methods[i]]["slopes"])
    # temp_coeffs2 = np.array(slope_vbd["250911-0802"][methods[i]]["slopes"])
    # temp_coeffs3 = np.array(slope_vbd["250911-1506"][methods[i]]["slopes"]) 
    all_temp_coeffs = np.array(slope_vbd["250911-1506"][methods[i]]["slopes"])
    #all_temp_coeffs = np.concatenate([slope_vbd[tray_ID][method]["slopes"] for tray_ID in tray_IDs])   
    print(f"{method} length: {len(all_temp_coeffs)}")
    #all_temp_coeffs = np.concatenate((temp_coeffs1, temp_coeffs2, temp_coeffs3))
    mean = np.mean(all_temp_coeffs)
    std = np.std(all_temp_coeffs)
    ax.hist(all_temp_coeffs, bins = 40, edgecolor = 'black', alpha = 0.7)
    ax.set_xlabel("Temperature Coefficients (mV/°C)")
    ax.set_ylabel("Counts")
    ax.set_xlim(mean - 4, mean + 4)
    ax.set_ylim(0, 400)
    ax.set_title(methods[i], weight = "bold")
    ax.grid(True, linestyle='--', alpha=0.6)

    # Create a textbox with std and mean of all the differences between sipms
    box_text = f"Mean: {mean:.3f} mV/°C\n$\sigma$: {std:.3f}"
    
    box_style = dict(
        boxstyle='round,pad=0.5',
        facecolor='white',
        edgecolor='black',
        alpha=0.85
    )
    
    ax.text(
        0.05, 0.95,               
        box_text, 
        transform=ax.transAxes,   
        fontsize=10, 
        verticalalignment='top', 
        horizontalalignment='left',
        bbox=box_style)

plt.tight_layout()
plt.show()
"""

# ===================================================================================
# Graphs the temperature coefficients in a 2D heat map as a function of sipm position
# ===================================================================================   

tray_ID = tray_IDs[2]  # Change the index to select a different tray
temp_coeffs = []
sipm_rows = []
sipm_columns = []

fig = plt.figure(figsize=(14, 8))
gs = gridspec.GridSpec(2, 3, figure=fig)

ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])
ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0])
ax5 = fig.add_subplot(gs[1, 1])
ax6 = fig.add_subplot(gs[1, 2])

axes = [ax1, ax2, ax3, ax4, ax5, ax6]
for i, method in enumerate(methods):
    ax = axes[i]

    temp_coeffs = []
    sipm_rows = []
    sipm_columns = []


    for sipm in IV_map[tray_ID]:

        if tray_ID == "250911-1506" and sipm == 126:
            continue
        
        if tray_ID == "250911-0802" and sipm == 289:
            continue

        temps = np.array(IV_map[tray_ID][sipm][method]["temps"], dtype=float)
        VBD = np.array(IV_map[tray_ID][sipm][method]["VBD"], dtype=float)

        if len(np.unique(temps)) < 4: 
            continue

        coeffs = np.polyfit(temps, VBD, 1)
        slope = coeffs[0] * 1000 # Converts to mV

        # Reverse the calculation of row and column from the SiPM index
        row = sipm // 20
        col = sipm % 20

        temp_coeffs.append(slope)
        sipm_rows.append(row)
        sipm_columns.append(col)

    scatter = ax.scatter(
        sipm_columns, sipm_rows,
        c=temp_coeffs,
        cmap='viridis',
        s=100,
        marker='s'
    )

    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label("Temperature Coefficient (mV/°C)")

    ax.set_xlabel("SiPM Column")
    ax.set_ylabel("SiPM Row")
    ax.set_title(f"{method}", weight = 'bold')
    #ax.set_title(f"Temperature Coefficient Distribution Across SiPM Tray\n{tray_ID}")

    ax.set_xticks(range(20))
    ax.set_yticks(sorted(set(sipm_rows)))

    ax.invert_yaxis()  # Optional: puts row 0 at the top
    ax.set_aspect('equal')

for sipm in SPS_map[tray_ID]:

    temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
    VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

    if len(temps) < 3: 
        continue

    coeffs = np.polyfit(temps, VBD, 1)
    slope = coeffs[0] * 1000 # Converts to mV

    # Reverse the calculation of row and column from the SiPM index
    row = sipm // 20
    col = sipm % 20

    temp_coeffs.append(slope)
    sipm_rows.append(row)
    sipm_columns.append(col)

temp_coeffs = np.array(temp_coeffs)
sipm_rows = np.array(sipm_rows)
sipm_columns = np.array(sipm_columns)



scatter = ax6.scatter(
    sipm_columns, sipm_rows,
    c=temp_coeffs,
    cmap='viridis',
    s=100,
    marker='s'
)

cbar = plt.colorbar(scatter, ax=ax6)
cbar.set_label("Temperature Coefficient (mV/°C)")

ax6.set_xlabel("SiPM Column")
ax6.set_ylabel("SiPM Row")
ax6.set_title(f"SPS", weight = 'bold')
#ax6.set_title(f"Temperature Coefficient Distribution Across SiPM Tray\n{tray_ID}")

ax6.set_xticks(range(20))
ax6.set_yticks(sorted(set(sipm_rows)))

ax6.invert_yaxis()  # Optional: puts row 0 at the top
ax6.set_aspect('equal')


for ax in axes:
    ax.xaxis.set_major_formatter(
        FuncFormatter(lambda x, pos: str(int(x)) if x % 5 == 0 else "")
    )
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda y, pos: str(int(y)) if y % 5 == 0 else "")

    )
plt.tight_layout()
plt.show()
