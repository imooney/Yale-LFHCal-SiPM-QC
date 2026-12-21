import os
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
from scipy.stats import skew, kurtosis

# -----------------------------------------------------------------------------------------------------
# This code analyzes the repeated measurements of tray 250821-1302
# It generates a histogram of each method by subtracting the mean across five runs with individual runs
# -----------------------------------------------------------------------------------------------------

systematics1 = [
    "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302",
    "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test2",
    "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test3",
    "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test4",
    "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test5"
]

systematics2 = [
    '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated1',
    '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated2',
    '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated3',
    '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated4',
    '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated5'
            ]

trays_repeated = [systematics2]
tray_IDs = ["250911-1506"]

# # The folder with the repeated measurements
# test_folders = [
#     "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302",
#     "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test2",
#     "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test3",
#     "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test4",
#     "/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays/250821-1302-test5"
# ]

# test_folders = [
#     '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated1',
#     '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated2',
#     '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated3',
#     '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated4',
#     '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2/250911-1506-repeated5'
#             ]

methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]
# Loop through each of the folders


temp_map = {}
temp_coef_map = {}
VBD_values = {}
IV_map = {}
SPS_map = {}


# Files for the temperature coefficient
method_files = {
    '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506/Relative Derivative': methods[0],
    '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506/Inverse Derivative': methods[1],
    '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506/Second Derivative': methods[2],
    '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506/Tangent': methods[3],
    '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506/Parabolic': methods[4]
}

# Maps the temperature coefficient in temp_map
for method_file, method in method_files.items():
    with open(method_file, 'r') as f:

        lines = f.readlines()

        for i, line in enumerate(lines):
            if "SiPM Index" in line: 
                sipm_index = int(line.split(":")[1].strip())

                if sipm_index == 126:
                    continue
                # Initialize the temp_map by sipm
                if sipm_index not in temp_coef_map:
                    temp_coef_map[sipm_index] = {}

                if method not in temp_coef_map[sipm_index]:
                    temp_coef_map[sipm_index][method] = None 

                blocks = lines[i+1: i+8]

                # Skips any sipms which does not have a temperature fit
                if any("No temperature fit available" in line for line in blocks):
                    continue
                
                equation = blocks[6]

                # Strips the equation line to grab the temp_coef and append it to the dictionary
                temp_coef = float(equation.split("=")[1].split("*")[0].strip())
                temp_coef_map[sipm_index][method] = temp_coef

# SPS temperature coefficient for each SiPM, from the temperature study
SPS_temp_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506'
SPS_coef_map = {}
SPS_temp_data = {}

for temp_folder in os.listdir(SPS_temp_folder):
    SPS_summary = os.path.join(SPS_temp_folder, temp_folder, 'summary', 'SPS summary')
    if not os.path.isfile(SPS_summary):
        continue

    with open(SPS_summary, 'r') as f:
        for line in f:
            parts = line.split()
            if len(parts) != 6:
                continue
            try:
                sipm_index = int(parts[0])
                SPS_raw = float(parts[1])
                avg_temp = float(parts[3])
            except ValueError:
                continue
            SPS_temp_data.setdefault(sipm_index, []).append((avg_temp, SPS_raw))

for sipm_index, points in SPS_temp_data.items():
    if sipm_index == 126:
        continue
    temps, vbds = np.array(points).T
    if len(np.unique(temps)) < 3:      # same rule as the IV coefficients
        continue
    SPS_coef_map[sipm_index] = np.polyfit(temps, vbds, 1)[0]   # V/°C

print(f"SPS coefficients found for {len(SPS_coef_map)} SiPMs")


for i, tray in enumerate(trays_repeated):

    tray_ID = tray_IDs[i]
    # Goes through the summary files to build the IV_map containing the breakdown voltages for different methods
    for folder_path in tray:
        summary_file  = os.path.join(folder_path, "summary", "temperature uncorrected", "All Methods")
        SPS_file = os.path.join(folder_path, "summary", "SPS Summary")

        # SPS summary 
        with open(SPS_file, 'r') as f:
            for line in f:
                parts = line.split()
                if len(parts) != 6:
                    continue

                try:
                    sipm_index = int(float(parts[0]))
                    SPS_raw = float(parts[1])
                    #SPS_cor = float(parts[2])
                    avg_temp = float(parts[3])

                    # temp_diff = 25 - avg_temp
                    # SPS_cor = SPS_raw + temp_diff * 0.034
                    temp_diff = 25 - avg_temp
                    SPS_coef = 0 #SPS_coef_map.get(sipm_index)
                    if SPS_coef is None:
                        continue
                    SPS_cor = SPS_raw + temp_diff * SPS_coef
                except ValueError:
                    continue

                if tray_ID not in SPS_map:
                    SPS_map[tray_ID] = {}

                if sipm_index not in SPS_map[tray_ID]:
                    SPS_map[tray_ID][sipm_index] = []

                SPS_map[tray_ID][sipm_index].append(SPS_cor)

        # My method
        with open(summary_file, 'r') as f:
            lines = f.readlines()

        for line in lines:
            parts = line.split()
            if len(parts) == 7:
                try:
                    sipm_index = int(float(parts[0]))
                    VBD_RD  = float(parts[1])
                    VBD_Inv = float(parts[2])
                    VBD_Sec = float(parts[3])
                    VBD_Tan = float(parts[4])
                    VBD_Para = float(parts[5])
                    avg_temp = float(parts[6])

                    if tray_ID not in IV_map:
                        IV_map[tray_ID] = {}

                    if sipm_index not in IV_map[tray_ID]:
                        IV_map[tray_ID][sipm_index] = {method: [] for method in methods}

                    # Temperature Corrections
                    temp_diff = 25 - avg_temp

                    # # Filters out the sipms who do not have temperature coeffs due to the failed testings
                    # if sipm_index not in temp_coef_map:
                    #     continue

                    for method in methods:
                        #temp_coef = 0
                        #temp_coef = 0.034
                        try: 
                            #temp_coef = 0.034
                            temp_coef = temp_coef_map[sipm_index][method]
                        except KeyError:
                            continue

                        if sipm_index == 126:
                                            continue
                        #temp_coef = temp_coef_map.get(sipm_index, {}).get(method)
                        
                        #temp_coef = temp_coef_map[sipm_index][method]

                        if temp_coef is not None:
                            if method == methods[0]:
                                VBD_RD += temp_diff * temp_coef
                                IV_map[tray_ID][sipm_index][method].append(VBD_RD)
                            elif method == methods[1]:
                                VBD_Inv += temp_diff * temp_coef
                                IV_map[tray_ID][sipm_index][method].append(VBD_Inv)
                            elif method == methods[2]:
                                VBD_Sec += temp_diff * temp_coef
                                IV_map[tray_ID][sipm_index][method].append(VBD_Sec)
                            elif method == methods[3]:
                                VBD_Tan += temp_diff * temp_coef
                                IV_map[tray_ID][sipm_index][method].append(VBD_Tan)
                            elif method == methods[4]:
                                VBD_Para += temp_diff * temp_coef
                                IV_map[tray_ID][sipm_index][method].append(VBD_Para)
        
                except ValueError:
                    continue

fig, ax = plt.subplots(figsize = (16, 8))
colors = ['blue', 'orange', 'green', 'red', 'purple']

SPS_deviations_by_tray = {} 

for tray_ID in tray_IDs:
    tray_deviations = []

    for sipm_index, values in SPS_map[tray_ID].items():
        if len(values) >= 3:
            deviations = np.asarray(values) - np.mean(values)
            tray_deviations.extend(deviations)
    SPS_deviations_by_tray[tray_ID] = np.asarray(tray_deviations) * 1000
    print(f"{tray_ID} SPS std: "f"{np.std(SPS_deviations_by_tray[tray_ID], ddof=1):.4f} mV")

SPS_deviations = np.concatenate([SPS_deviations_by_tray[tray_ID] for tray_ID in tray_IDs])
print(f"Combined SPS std: {np.std(SPS_deviations):.4f} mV")
print(f"Combined SPS skewness: {skew(SPS_deviations):.4f}\n")


for i, method in enumerate(methods):
    IV_deviations_by_tray = {}
    count = 0
    for tray_ID in tray_IDs:
        tray_deviations = []

        for sipm_index, values in IV_map[tray_ID].items():
            method_values = values[method]

            if len(method_values) >= 3:
                deviations = np.asarray(method_values) - np.mean(method_values)
                tray_deviations.extend(deviations)

                IV_deviations_by_tray[tray_ID] = np.asarray(tray_deviations) * 1000
        

        
        #print(f"Number of successful runs: {len(IV_deviations_by_tray[tray_ID])}")
        print(f"{tray_ID} {method} std: "f"{np.std(IV_deviations_by_tray[tray_ID], ddof=1):.4f} mV")
    IV_deviations = np.concatenate([IV_deviations_by_tray[tray_ID] for tray_ID in tray_IDs])
    skewness = skew(IV_deviations)
    print(f"Combined {method} std: {np.std(IV_deviations, ddof=1):.4f} mV")
    print(f"Combined {method} skew: {skew(IV_deviations):.4f}\n")

"""
# for sipm_index, values in SPS_map.items():
#     if len(values) >= 3:
#         deviations = np.array(values) - np.mean(values)
#         SPS_deviations.extend(deviations)

SPS_deviations = np.array(SPS_deviations) * 1000
print(f"SPS std: {np.std(SPS_deviations)}")
ax.hist(SPS_deviations, bins=40, edgecolor="black", color="pink", label="SPS")


for i, method in enumerate(methods): # enumerate(method_config):

    all_deviations = []
    # Loop to call the dictionaries for the methods
    for sipm_index, values in IV_map.items():
        method_values = values[method]

        if len(method_values) >= 3:
            mean_vbd = np.mean(method_values)
            deviations = np.array(method_values) - mean_vbd
            all_deviations.extend(deviations)

    all_deviations = np.array(all_deviations) * 1000
    print(f"{method} std: {np.std(all_deviations)}")

    ax.hist(all_deviations, bins = 20, edgecolor='black', color = colors[i], label = methods[i], alpha = 0.6)

ax.set_xlabel("Differences (mV)")
ax.set_ylabel("Counts")
ax.legend()
ax.grid(axis='y', linestyle='--', alpha=0.4)
plt.show()
"""







"""
# Gridspec so that the bottom two plots are centered
fig = plt.figure(figsize=(15,9))
gs = gridspec.GridSpec(2, 6, figure=fig, hspace = 0.3, wspace = 0.7)

ax0 = fig.add_subplot(gs[0, 0:2])
ax1 = fig.add_subplot(gs[0, 2:4])
ax2 = fig.add_subplot(gs[0, 4:6])
ax3 = fig.add_subplot(gs[1, 1:3])
ax4 = fig.add_subplot(gs[1, 3:5])
axes_list = [ax0, ax1, ax2, ax3, ax4]


# method_config = [
#     {"name": "Relative Derivative", "dict": sipm_RD},
#     {"name": "Inverse Derivative", "dict": sipm_Inv},
#     {"name": "Second Derivative", "dict": sipm_Sec},
#     {"name": "Tangent", "dict": sipm_Tan},
#     {"name": "Parabolic", "dict": sipm_Para}
#     ]

colors = ['blue', 'orange', 'green', 'red', 'purple']
# Loop to calculate deviations for each sipm for each method
# Plots in a 2 x 3 grid with the bottom two plots being centered
for i, method in enumerate(methods): # enumerate(method_config):

    all_deviations = []
    # Loop to call the dictionaries for the methods
    for sipm_index, values in IV_map.items():
        method_values = values[method]

        if len(method_values) >= 3:
            mean_vbd = np.mean(method_values)
            deviations = np.array(method_values) - mean_vbd
            all_deviations.extend(deviations)

    all_deviations = np.array(all_deviations) * 1000

    stdDev = np.std(all_deviations)
    skewness = skew(all_deviations)
    kurt = kurtosis(all_deviations)

    ax = axes_list[i]
    
    # Plotting how the method compares systematically
    ax.hist(all_deviations, bins = 20, edgecolor='black', color = colors[i])
    ax.set_xlabel("Differences (mV)")
    ax.set_ylabel("counts")
    ax.set_title(f"{method}", fontweight = 'bold')
    #ax.set_xlim(-15, 15)
    ax.grid(axis='y', linestyle='--', alpha=0.4)
    ax.set_ylim(0, 800)

    # Create a textbox with standard deviation values
    box_text = f"$\sigma$: {stdDev:.3f} mV\nSkewness: {skewness:.3f}\nKurtosis: {kurt:.3f}"
    
   
    box_style = dict(
        boxstyle='round,pad=0.5',
        facecolor='white',
        edgecolor='gray',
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

    

# fig.suptitle("Method Stability Across Repeated Measurements", fontweight = 'bold')
# fig.text(0.5, 0.92, "Tray 250821-1302\n Hamamatsu SP14160-1315PS", horizontalalignment = 'center', style = 'italic')
#plt.tight_layout(rect=[0, 0, 1, 0.92])
plt.tight_layout()
plt.show()
"""


# =====
# AI SLOP 
# ====
"""
raw_map = {}   # raw_map[sipm][method] = {"T": [], "V": []}

for folder_path in test_folders:
    summary_file = os.path.join(folder_path, "summary", "temperature uncorrected", "All Methods")
    with open(summary_file, 'r') as f:
        lines = f.readlines()

    for line in lines:
        parts = line.split()
        if len(parts) != 7:
            continue
        try:
            if int(float(parts[0])) == 126:
                continue
            sipm_index = int(float(parts[0]))
            vbds = dict(zip(methods, [float(p) for p in parts[1:6]]))
            avg_temp = float(parts[6])
        except ValueError:
            continue

        if sipm_index not in temp_coef_map:
            continue
        if sipm_index not in raw_map:
            raw_map[sipm_index] = {m: {"T": [], "V": []} for m in methods}

        for m in methods:
            if np.isfinite(vbds[m]):
                raw_map[sipm_index][m]["T"].append(avg_temp)
                raw_map[sipm_index][m]["V"].append(vbds[m])

def build_common_set(method, c_min=None, c_max=None):

    # Returns a list of (sipm, T, V, c) for SiPMs that qualify for ALL four tests:
    #   - >= 2 finite runs
    #   - a per-SiPM coefficient exists (and lies in [c_min, c_max] if given, in V/°C)

    common = []
    for sipm, d in raw_map.items():
        T = np.array(d[method]["T"]); V = np.array(d[method]["V"])
        if len(V) < 2:
            continue
        c = temp_coef_map.get(sipm, {}).get(method)
        if c is None or not np.isfinite(c):
            continue
        if c_min is not None and c < c_min:
            continue
        if c_max is not None and c > c_max:
            continue
        common.append((sipm, T, V, c))
    return common


def deviations(common, c_mode, c_best=None):
    # Per-run deviations (V) from each SiPM's own mean, same unbiased scaling for all modes.
    out = []
    for sipm, T, V, c_sipm in common:
        n = len(V)
        scale = np.sqrt(n / (n - 1))
        if c_mode == 'none':   c = 0.0
        elif c_mode == 'flat': c = 0.036
        elif c_mode == 'persipm': c = c_sipm
        elif c_mode == 'best': c = c_best
        corrected = V + (25 - T) * c
        out.extend((corrected - corrected.mean()) * scale)
    return np.array(out)


def pooled_slope(common):
    # Best single coefficient (V/°C) from the repeats of the common set.
    dT, dV = [], []
    for sipm, T, V, c in common:
        n = len(V); scale = np.sqrt(n / (n - 1))
        dT.extend((T - T.mean()) * scale)
        dV.extend((V - V.mean()) * scale)
    return np.polyfit(dT, dV, 1)[0]


def bootstrap_sigma(common, c_mode, c_best=None, n_boot=500, seed=0):
    # Resample SiPMs (not runs) to get an uncertainty on sigma.
    rng = np.random.default_rng(seed)
    sig = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(common), len(common))
        sample = [common[i] for i in idx]
        sig.append(np.std(deviations(sample, c_mode, c_best)) * 1000)
    return np.std(sig)


# Set to None to keep every coefficient, or e.g. (0.033, 0.045) to drop fit failures
C_MIN, C_MAX = 0.033, 0.045

print(f"{'Method':<22}{'N SiPM':>7}{'N runs':>7}{'σ none':>14}{'σ 36':>14}"
      f"{'σ persipm':>14}{'σ best c':>14}{'best c':>8}")
for m in methods:
    common = build_common_set(m, C_MIN, C_MAX)
    if len(common) < 5:
        print(f"{m:<22} too few SiPMs ({len(common)})"); continue

    c_best = pooled_slope(common)
    n_runs = sum(len(V) for _, _, V, _ in common)

    row = f"{m:<22}{len(common):>7}{n_runs:>7}"
    for mode in ['none', 'flat', 'persipm', 'best']:
        d = deviations(common, mode, c_best)
        s = np.std(d) * 1000
        e = bootstrap_sigma(common, mode, c_best)
        row += f"{s:>8.3f}±{e:<5.3f}"
    row += f"{c_best*1000:>8.1f}"
    print(row)

def get_deviations(method, coef_mode):
   
    # coef_mode: 'none', 'flat', or 'persipm'
    # Returns per-run (VBD_corrected - SiPM mean), temp deviations, raw VBD deviations.
    
    dev, dT_all, dV_all = [], [], []
    for sipm, d in raw_map.items():
        T = np.array(d[method]["T"]); V = np.array(d[method]["V"])
        n = len(V)
        if n < 2:                      # single runs give a fake zero deviation
            continue

        if coef_mode == 'none':
            c = 0.0
        elif coef_mode == 'flat':
            c = 0.036
        else:
            c = temp_coef_map[sipm][method]
            if c is None:
                continue

        corrected = V + (25 - T) * c
        scale = np.sqrt(n / (n - 1))   # unbiased correction
        dev.extend((corrected - corrected.mean()) * scale)
        dT_all.extend((T - T.mean()) * scale)
        dV_all.extend((V - V.mean()) * scale)
    return np.array(dev), np.array(dT_all), np.array(dV_all)


print(f"{'Method':<22}{'T spread':>9}{'r':>8}{'slope':>9}{'R²':>7}"
      f"{'σ none':>9}{'σ 36':>9}{'σ persipm':>11}{'σ best c':>10}")
print(f"{'':<22}{'(°C)':>9}{'':>8}{'mV/°C':>9}{'':>7}{'(mV)':>9}{'(mV)':>9}{'(mV)':>11}{'(mV)':>10}")

for m in methods:
    _, dT, dV = get_deviations(m, 'none')
    if len(dT) < 3:
        continue

    r = np.corrcoef(dT, dV)[0, 1]
    slope = np.polyfit(dT, dV, 1)[0]          # best-fit coefficient from repeats alone
    s_none = np.std(get_deviations(m, 'none')[0]) * 1000
    s_flat = np.std(get_deviations(m, 'flat')[0]) * 1000
    s_per = np.std(get_deviations(m, 'persipm')[0]) * 1000
    s_best = np.std(dV - slope * dT) * 1000   # lowest σ achievable by any single c

    print(f"{m:<22}{np.std(dT):>9.3f}{r:>8.3f}{slope*1000:>9.1f}{r**2:>7.3f}"
          f"{s_none:>9.3f}{s_flat:>9.3f}{s_per:>11.3f}{s_best:>10.3f}")

for m in methods:
    coefs = np.array([temp_coef_map[s][m] for s in temp_coef_map
                      if temp_coef_map[s].get(m) is not None])
    print(f"{m:<22} n={len(coefs)}  mean={coefs.mean()*1000:.1f}  "
          f"std={coefs.std()*1000:.1f}  min={coefs.min()*1000:.1f}  "
          f"max={coefs.max()*1000:.1f} mV/°C")

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()
for i, m in enumerate(methods):
    _, dT, dV = get_deviations(m, 'none')
    ax = axes[i]
    ax.scatter(dT, dV * 1000, s=4, alpha=0.4)
    xs = np.linspace(dT.min(), dT.max(), 50)
    slope = np.polyfit(dT, dV, 1)[0]
    ax.plot(xs, slope * xs * 1000, 'r-', label=f'{slope*1000:.1f} mV/°C')
    ax.plot(xs, 0.036 * xs * 1000, 'k--', label='36 mV/°C')
    ax.set_xlabel('T − mean T (°C)'); ax.set_ylabel('VBD − mean (mV)')
    ax.set_title(m); ax.legend(); ax.grid(alpha=0.3)

# Spread of fitted coefficients across SiPMs
ax = axes[5]
for m in methods:
    coefs = [temp_coef_map[s][m] * 1000 for s in temp_coef_map
             if temp_coef_map[s].get(m) is not None]
    ax.hist(coefs, bins=30, alpha=0.5, label=m)
ax.set_xlabel('Fitted coefficient (mV/°C)'); ax.legend(fontsize=7)
plt.tight_layout(); plt.show()
"""

# All of this is old code
"""
sipm_means = {}
sipm_deviations = {}

methods = ""
# My method
for sipm_id, VBD_RD in sipm_history.items():

    values = sipm_history[sipm_id]
  
    #print(sipm_history[sipm_id])

    if len(values) > 0:
        mean_vbd = np.mean(values)
        #print(f"The average breakdown voltage for {SiPMDnum} is {mean_vbd:.4f}")
        #sipm_means[sipm_id] = mean_vbd
        # print(f"{np.array(values[0])} - {mean_vbd}) = {np.array(values[0]) - mean_vbd}")
        # print(f"{np.array(values[1])} - {mean_vbd}) = {np.array(values[1]) - mean_vbd}")
        # print(f"{np.array(values[2])} - {mean_vbd}) = {np.array(values[2]) - mean_vbd}")
        #print(f"{np.array(values[3])} - {mean_vbd}) = {np.array(values[3]) - mean_vbd}")
        #print(f"{np.array(values[4])} - {mean_vbd}) = {np.array(values[4]) - mean_vbd}")
              
        #print(f" {sipm_history[sipm_id]} - {mean_vbd} ")
        sipm_deviations[sipm_id] = (np.array(values) - mean_vbd)
    print(sipm_deviations[sipm_id])
"""
"""

#print(sipm_deviations)
        #print(f"The difference between the mean of {sipm_id} and its value is {sipm_deviations}")

all_deviations = []
for deviations in sipm_deviations.values():
    all_deviations.extend(deviations)
stdDev = np.std(all_deviations)
print("standard deviation:", np.std(all_deviations))

#print(all_deviations)

plt.figure(figsize=(8, 5))
plt.text(0.05, 0.95, f"std = {stdDev}", transform=plt.gca().transAxes)
plt.hist(all_deviations, bins=40, color= 'blue', edgecolor='black', alpha=0.7)
plt.title("SiPM Breakdown Voltage Stability Across 5 Repeated Runs")
plt.xlabel("Individual Run VBD - SiPM Average VBD (V)")
plt.ylabel("Counts")
plt.grid(True, linestyle='--', alpha=0.5)
plt.xlim(-0.010, 0.010)
plt.show()

"""


"""
# Debrecen 
for SiPMDnum, VBDDeb in sipm_history2.items():

    values = sipm_history2[SiPMDnum]

    if len(values) > 0:
        mean_vbd = np.mean(values)
        #print(f"The average breakdown voltage for {SiPMDnum} is {mean_vbd:.4f}")
        #sipm_means[sipm_id] = mean_vbd
        print(f"{np.array(values[0])} - {mean_vbd}) = {np.array(values[0]) - mean_vbd}")
        print(f"{np.array(values[1])} - {mean_vbd}) = {np.array(values[1]) - mean_vbd}")
        print(f"{np.array(values[2])} - {mean_vbd}) = {np.array(values[2]) - mean_vbd}")
        #print(f"{np.array(values[3])} - {mean_vbd}) = {np.array(values[3]) - mean_vbd}")
        #print(f"{np.array(values[4])} - {mean_vbd}) = {np.array(values[4]) - mean_vbd}")
              
        #print(f" {sipm_history[sipm_id]} - {mean_vbd} ")
        sipm_deviations[SiPMDnum] = (np.array(values) - mean_vbd)
#     print(sipm_deviations[SiPMDnum])
"""

"""
    # Debrecen method
    with open(debrecen_file, 'r') as f:
        lines = f.readlines()

    for line in lines[1:]:
        parts = line.split()
        if len(parts) < 5:
            continue
        try:
            SiPMpos  = parts[1].split('_')
            row      = float(SiPMpos[-2])
            col      = float(SiPMpos[-1])
            SiPMDnum = int((20 * row) + col)

            VBDDeb   = float(parts[4])
            avg_temp = float(parts[2])

            # Temperature correction -- single line works for both + and - diff
            temp_diff = 25 - avg_temp
            VBDDeb    = VBDDeb + temp_diff * 0.0347

            if SiPMDnum not in sipm_history2:
                sipm_history2[SiPMDnum] = []
            sipm_history2[SiPMDnum].append(VBDDeb)

        except (ValueError, IndexError):
            continue
"""
