import matplotlib.pyplot as plt
import numpy as np
import os
import glob

# -----------------------------------------------------------------------------------
# This code seeks to find the temperature coefficient for the SPS method
# This code will save plots of temperature versus VBD
# This code will plot the SPS temperature coefficient against breakdown voltage @ 16C
# -----------------------------------------------------------------------------------

plt.close('all')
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

temp_coef = []
VBD_nominal = []
sipm_indices = []
tray_indices = []

"""
# ---------------------------------------------------------------------------
# Creates and saves plots of breakdown voltage against temperature (one tray)
# ---------------------------------------------------------------------------

# Select which tray to analyze
tray_ID = tray_IDs[2]  # Change index to select a different tray

plots_tray_folder = f'/Users/mekail/Documents/Wright Lab/Main Code/Temp study/plots/{tray_ID}'

sps_plots = os.path.join(plots_tray_folder, "SPS plots")
os.makedirs(sps_plots, exist_ok=True)

for sipm in SPS_map[tray_ID]:

    print(f"Plotting Breakdown Voltage vs. Temperature for SiPM {sipm}")

    temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
    VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

    if len(temps) >= 3:

        # Fitting a line of best fit
        coeffs, cov = np.polyfit(temps, VBD, 1, cov=True)
        slope = coeffs[0]
        intercept = coeffs[1]
        slope_err = np.sqrt(cov[0,0])

        # Plots breakdown voltage against temperature and saves it to a folder
        equation_label = f"$V_{{BD}}$= ({slope:.4f} ± {slope_err:.5f})x + {intercept:.3f}"
        plt.title(f"SiPM {sipm}: Breakdown Voltage Vs. Temperature")
        plt.scatter(temps, VBD, color='blue', label='SiPM data')
        plt.plot(temps, slope * temps + intercept, color='red', label=equation_label)
        plt.xlabel("Temperature (C)")
        plt.ylabel("SPS Breakdown Voltage (V)")
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.legend()
        plt.tight_layout()

        plot_name = os.path.join(sps_plots, f"SiPM_{sipm}_VBD_Vs_Temp.png")
        plt.savefig(plot_name, dpi=100, bbox_inches='tight')
        plt.close()

    else:
        continue
"""

"""
# ---------------------------------------------------------------------------
# Plots the temperature coefficients against the breakdown voltage (one tray)
# ---------------------------------------------------------------------------

# Select which tray to analyze
tray_ID = tray_IDs[2]  # Change the index to select a different tray

# Stores the results for this tray
temp_coef = []
VBD_nominal = []
sipm_indices = []

# Gets all the temps and VBD values for each SiPM in the selected tray
for sipm in SPS_map[tray_ID]:

    temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
    VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

    # The nominal temperature was the fluid temperature that was used for the run
    nominal_temps = np.array(
        SPS_map[tray_ID][sipm]["nominal_temps"], dtype=float
    )

    if len(temps) < 3:
        continue

    # Finds the nominal 16C measurement
    # Breakdown voltage on the x-axis is only at 16C
    nominal_indices = np.where(np.isclose(nominal_temps, 16))[0]

    if len(nominal_indices) == 0:
        continue

    # Finds the breakdown voltage at 16C nominal measurement
    index_16C = nominal_indices[0]

    # Determines the slope and line of best fit
    coeffs = np.polyfit(temps, VBD, 1)
    slope = coeffs[0]

    temp_coef.append(slope)
    VBD_nominal.append(VBD[index_16C])
    sipm_indices.append(sipm)

VBD_nominal = np.array(VBD_nominal)
temp_coef = np.array(temp_coef)

# Determines a line of best fit for the temperature coefficient and breakdown voltage
coeffs2, cov2 = np.polyfit(VBD_nominal, temp_coef, 1, cov=True)
slope2, intercept2 = coeffs2[0], coeffs2[1]
slope2_err = np.sqrt(cov2[0,0])

# Generating fit line
x_fit = np.linspace(min(VBD_nominal), max(VBD_nominal), 50)
y_fit = slope2 * x_fit + intercept2

# Scatter plot of temperature coefficient versus breakdown voltage
fig, ax = plt.subplots(figsize=(10, 7))

equation2_label = f"Temp Coef = ({slope2:.4f} ± {slope2_err:.5f})x + {intercept2:.3f}"
ax.scatter(VBD_nominal, temp_coef, color='blue', s=15)
ax.plot(x_fit, y_fit, color='red', label=equation2_label)
ax.set_xlabel("SPS Breakdown Voltage at Nominal 16°C (V)")
ax.set_ylabel("Temperature Coefficient (V/°C)")
ax.set_title(f"SPS Temperature Coefficient vs. Breakdown Voltage\nTray: {tray_ID}")
ax.grid(True, linestyle='--', alpha=0.6)
ax.legend()
plt.tight_layout()
# plot_name = os.path.join(plots_VBDtemp_folder, "SPS_TempCoefficient_vs_VBD.png")
# plt.savefig(plot_name, dpi=150, bbox_inches='tight')
plt.show()
"""

"""
# ---------------------------------------------------------------------------
# Plots the temperature coefficients against the breakdown voltage (all trays)
# ---------------------------------------------------------------------------
results = {}

for tray_ID in SPS_map:

    results[tray_ID] = {"VBD_nominal": [],"temp_coef": [], "sipm_indices": []}

    # Gets all the temps and VBD values 
    for sipm in SPS_map[tray_ID]:
        temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
        VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

        # The nominal temperature was the fluid temperature that was used for the run
        nominal_temps = np.array(SPS_map[tray_ID][sipm]["nominal_temps"], dtype=float)

        if len(temps) < 3:
            continue

        # Finds the nominal 16C measurement
        # Breakdown voltage on the x-axis is only at 16C
        nominal_indices = np.where(np.isclose(nominal_temps, 16))[0]

        if len(nominal_indices) == 0:
            continue

        # Finds the breakdown voltage at 16C nominal measurement which is plotted on the x-axis
        index_16C = nominal_indices[0]

        # Determines the slope and line of best fit
        coeffs = np.polyfit(temps, VBD, 1)
        slope = coeffs[0]


        results[tray_ID]["temp_coef"].append(slope)
        results[tray_ID]["VBD_nominal"].append(VBD[index_16C])
        results[tray_ID]["sipm_indices"].append(sipm)
 

# Combined regression
VBD_all = np.concatenate([results[t]["VBD_nominal"] for t in tray_IDs])
temp_coeffs_all = np.concatenate([results[t]["temp_coef"] for t in tray_IDs])

# Determines a line of best fit for the temperature coefficient and breakdown voltage
coeffs2, cov2 = np.polyfit(VBD_all, temp_coeffs_all, 1, cov = True)
slope2, intercept2 = coeffs2[0], coeffs2[1]
slope2_err = np.sqrt(cov2[0,0])

# Generates the fit line
x_fit = np.linspace(min(VBD_all), max(VBD_all), 50)
y_fit = slope2 * x_fit + intercept2

# Scatter plot of temperature coefficient versus breakdown voltage
fig, ax = plt.subplots(figsize=(10, 7))
ax.scatter(results[tray_IDs[0]]["VBD_nominal"], results[tray_IDs[0]]["temp_coef"], color='blue', s = 20, edgecolor = 'black', label=tray_IDs[0])
ax.scatter(results[tray_IDs[1]]["VBD_nominal"], results[tray_IDs[1]]["temp_coef"], color='green', s = 20,  edgecolor = 'black', label=tray_IDs[1])
ax.scatter(results[tray_IDs[2]]["VBD_nominal"], results[tray_IDs[2]]["temp_coef"], color='purple', s = 20,  edgecolor = 'black', label=tray_IDs[2])
equation_label = f"Overall fit = ({slope2:.4f} ± {slope2_err:.5f})x + {intercept2:.4f}"
ax.plot(x_fit, y_fit, color='red', label=equation_label)
ax.set_xlabel("SPS Breakdown Voltage at Nominal 16°C (V)")
ax.set_ylabel("Temperature Coefficient (V/°C)")
ax.set_title("SPS Temperature Coefficient vs. Breakdown Voltage\nBoth Trays")
ax.grid(True, linestyle='--', alpha=0.6)
ax.legend()
plt.tight_layout()
plt.show()

"""

"""
# ===========================================================
# Graphs histograms of the temperature coefficient (one tray)
# ===========================================================
temp_coefs = []
tray_ID = tray_IDs[2]
for sipm in SPS_map[tray_ID]:
    temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
    VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

    if len(temps) < 3: 
        continue

    coeffs = np.polyfit(temps, VBD, 1)
    slope = coeffs[0] * 1000 # Converts to mV

    temp_coefs.append(slope)

mean = np.mean(temp_coefs)
std = np.std(temp_coefs)

fig, ax = plt.subplots(figsize=(10, 7))
ax.hist(temp_coefs, bins = 20, edgecolor = 'black', alpha = 0.7)
ax.set_xlabel("Temperature Coefficients (mV/°C)")
ax.set_ylabel("Counts")
ax.grid(True, linestyle = '--', alpha = 0.6)

box_text = f"Mean: {mean:.3f} mV/°C\n$\\sigma$: {std:.3f}"
    
box_style = dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='black', alpha=0.85)

ax.text(0.05, 0.95, box_text, transform=ax.transAxes,  
        fontsize=10, 
        verticalalignment='top', 
        horizontalalignment='left',
        bbox=box_style)
ax.set_title(f"Histogram of SPS Temperature Coefficient \n Tray:{tray_ID}")
plt.tight_layout()
plt.show()
"""


# ===========================================================
# Graphs histograms of the temperature coefficient (all trays)
# ===========================================================
temp_coefs = []
#tray_ID = tray_IDs[2]

for tray in tray_IDs:
    tray_ID = tray

    for sipm in SPS_map[tray_ID]:
        temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
        VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

        if len(temps) < 3: 
            continue

        coeffs = np.polyfit(temps, VBD, 1)
        slope = coeffs[0] * 1000 # Converts to mV

        temp_coefs.append(slope)

mean = np.mean(temp_coefs)
std = np.std(temp_coefs)

fig, ax = plt.subplots(figsize=(10, 7))
ax.hist(temp_coefs, bins = 20, edgecolor = 'black', alpha = 0.7)
ax.set_xlabel("Temperature Coefficients (mV/°C)")
ax.set_ylabel("Counts")
ax.grid(True, linestyle = '--', alpha = 0.6)

box_text = f"Mean: {mean:.3f} mV/°C\n$\\sigma$: {std:.3f}"
    
box_style = dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='black', alpha=0.85)

ax.text(0.05, 0.95, box_text, transform=ax.transAxes,  
        fontsize=10, 
        verticalalignment='top', 
        horizontalalignment='left',
        bbox=box_style)
ax.set_title(f"Histogram of SPS Temperature Coefficient\n {tray_IDs}")
plt.tight_layout()
plt.show()


"""
# ===============================================================
# Graphs the temperature coefficients as a function of sipm index
# ===============================================================

temp_coefs = []
sipm_indices = []
tray_ID = tray_IDs[2]  # Change the index to select a different tray

for sipm in SPS_map[tray_ID]:
    temps = np.array(SPS_map[tray_ID][sipm]["temps"], dtype=float)
    VBD = np.array(SPS_map[tray_ID][sipm]["VBD"], dtype=float)

    if len(temps) < 3: 
        continue

    coeffs = np.polyfit(temps, VBD, 1)
    slope = coeffs[0] * 1000 # Converts to mV

    temp_coefs.append(slope)
    sipm_indices.append(sipm)

fig, ax = plt.subplots(figsize=(10, 7))

temp_coefs = np.array(temp_coefs)
sipm_indices = np.array(sipm_indices)

ax.scatter(sipm_indices, temp_coefs, color='blue', s = 20, edgecolor = 'black')
ax.set_xlabel("SiPM Index")
ax.set_ylabel("Temperature Coefficients (mV/°C)")
ax.grid(True, linestyle = '--', alpha = 0.6)
ax.set_title(f"SPS Temperature Coefficient vs. SiPM Index\nTray: {tray_ID}")

plt.tight_layout()
plt.show()
"""

"""
# ===================================================================================
# Graphs the temperature coefficients in a 2D heat map as a function of sipm position
# ===================================================================================   

tray_ID = tray_IDs[2]  # Change the index to select a different tray
temp_coeffs = []
sipm_rows = []
sipm_columns = []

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

# Heat map
fig, ax = plt.subplots(figsize=(10, 7))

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
ax.set_title(f"Temperature Coefficient Distribution Across SiPM Tray\n{tray_ID}")

ax.set_xticks(range(20))
ax.set_yticks(sorted(set(sipm_rows)))

ax.invert_yaxis()  # Optional: puts row 0 at the top
ax.set_aspect('equal')

plt.tight_layout()
plt.show()

"""
