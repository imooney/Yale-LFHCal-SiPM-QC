import matplotlib.pyplot as plt
import numpy as np
import os


# tray_folders = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101', 
#          '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802',
#          '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506']

# tray_IDs = os.path.basename(tray_folders)
# tray_ID = tray_IDs[0]


temp_study_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study'
temp_study_summaries = os.path.join(temp_study_folder, 'summaries')
test_temps = [16, 17.5, 19, 20.5, 22]

summaries_folders = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/251113-2101', 
                     '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-0802',
                     '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506']

tray_IDs = [os.path.basename(folder) for folder in summaries_folders]


methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]

IV_map = {}
fit_map = {}

for tray_ID, summaries_folder in zip(tray_IDs, summaries_folders):

    IV_map[tray_ID] = {}
    fit_map[tray_ID] = {}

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

    # Builds the IV_map from the summary file
    for method_file, method in method_files.items():

        with open(method_file, 'r') as f:
            lines = f.readlines()

            # Goes line by line in the summary file to determine the breakdown voltage for each method
            for i, line in enumerate(lines):
                if "SiPM Index:" in line:

                    #fit_map[tray_ID][sipm_index] = {}
                    sipm_index = int(line.split(":")[1].strip())

                    # Initialize the IV_map by sipm
                    if sipm_index not in IV_map[tray_ID]:
                        IV_map[tray_ID][sipm_index] = {}

                    # Initializes the IV_map by method
                    if method not in IV_map[tray_ID][sipm_index]: 
                        IV_map[tray_ID][sipm_index][method] = {} #{"temps": [], "VBD": []}

                    # Determines the blocks containing the sipm index and its breakdown voltage for each method
                    blocks = lines[i+1:i+6]

                    # Maps the breakdown voltage values into the IV_map
                    for test_temp, entry in zip(test_temps, blocks):
                        chunks = entry.split()
                        
                        if len(chunks) == 2:
                            temp, VBD = chunks[0], chunks[1]

                            # Determine the entries with no data, none, na
                            if temp.lower() in ["no", "none", "na"] or VBD.lower() in ["no", "none", "na"]:
                                continue

                            # Convert valid entries to floats
                            temp = float(temp)
                            VBD = float(VBD)

                            IV_map[tray_ID][sipm_index][method][test_temp] = {"temp": temp, "VBD": VBD}
        


temp_diff_map = {}
slope_assertion = 0.034

for tray_ID, tray_data in IV_map.items():

    temp_diff_map[tray_ID] = {}

    for sipm_index, sipm_data in tray_data.items():
        temp_diff_map[tray_ID][sipm_index] = {}

        for method in methods:
            temp_diff_map[tray_ID][sipm_index][method] = {}

            if method not in sipm_data:
                continue

            
            temps = np.array([data["temp"] for data in sipm_data[method].values()])
            vbds = np.array([data["VBD"] for data in sipm_data[method].values()])

            if len(temps) < 2:
                continue

            # Recalculate measured fit
            coeffs = np.polyfit(temps, vbds, 1)
            measured_slope = coeffs[0]
            measured_intercept = coeffs[1]

            # Choose the lowest index to be the baseline of the assertion line
            lowest_index = np.argmin(temps)
            lowest_temp = temps[lowest_index]
            lowest_vbd = vbds[lowest_index]

            for test_temp in test_temps:
                if test_temp not in sipm_data[method]:
                    continue

                temp = sipm_data[method][test_temp]["temp"]
                vbd = sipm_data[method][test_temp]["VBD"]

                # Determining the assertion line assume that the actually slope may be 34 mV/C
                # Thus, how much would temp_meas have to changed to correct to this line
                intercept_assertion = lowest_vbd - slope_assertion * lowest_temp

                # Calculate the temperature predicted by the assertion line
                temp_assertion = (vbd - intercept_assertion) / slope_assertion

                temp_diff = abs(temp - temp_assertion)

                # equation_assertion = slope_assertion * temps + intercept_assertion
                # temps_assertion = (vbds - intercept_assertion)/slope_assertion
                # vbd_assertions = slope_assertion * temps + intercept_assertion
                # temp_assertion = (vbd - intercept_assertion) / slope_assertion

                # # Calculate temperature difference
                # temp_diff = abs(temp - temp_assertion)

                temp_diff_map[tray_ID][sipm_index][method][test_temp] = temp_diff
                
                #print(f"Tray {tray_ID}, SiPM {sipm_index}, {method}, {test_temp}C: {temp_diff:.3f} C")


heatmap_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/plots/temp coef plots/heat map'
heatmap_temps = [17.5, 19, 20.5, 22]

"""
outlier_cutoff = 1

for method in methods:

    print(f"\n========== {method} ==========")

    for test_temp in heatmap_temps:

        print(f"\n--- {test_temp}°C ---")

        outliers = []

        for tray_ID in tray_IDs:

            for sipm_index, sipm_data in temp_diff_map[tray_ID].items():

                if method not in sipm_data:
                    continue

                if test_temp not in sipm_data[method]:
                    continue

                temp_diff = sipm_data[method][test_temp]

                if temp_diff > outlier_cutoff:

                    row = sipm_index // 20
                    col = sipm_index % 20

                    outliers.append(
                        (temp_diff, tray_ID, sipm_index, row, col)
                    )

        for diff, tray, sipm, row, col in sorted(outliers, reverse=True):
            print(
                f"Tray {tray} | SiPM {sipm} "
                f"| Row {row}, Col {col} | Difference: {diff:.3f}°C"
            )
"""
"""
distance_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/plots/temp coef plots/heat map/distance plots'
os.makedirs(distance_folder, exist_ok = True)


for method in methods:

    fig, axes = plt.subplots(
        3, 4,
        figsize=(20, 12),
        sharex=True,
        sharey=True,
        constrained_layout=True
    )

    for i, tray_ID in enumerate(tray_IDs):

        for j, test_temp in enumerate(heatmap_temps):

            distances = []
            temp_diffs = []

            for sipm_index in temp_diff_map[tray_ID]:
                if tray_ID == "250911-1506" and sipm_index == 126:
                    continue
                
                if tray_ID == "250911-0802" and sipm_index == 289:
                    continue

                if test_temp not in temp_diff_map[tray_ID][sipm_index][method]:
                    continue

                # Determine SiPM row and column
                row = sipm_index // 20
                col = sipm_index % 20

                # Distance from north and south sensors 
                # 5 is south 4 is north
                distance_north = np.sqrt((row + 1)**2 + (col - 10)**2)
                distance_south = np.sqrt((row - 23)**2 + (col - 10)**2)

                # Average distance from both sensors
                #avg_distance = (distance_north + distance_south) / 2

                # Retrieve temperature difference
                temp_diff = temp_diff_map[tray_ID][sipm_index][method][test_temp]

                distances.append(distance_south)
                #distances.append(avg_distance)
                temp_diffs.append(temp_diff)

            # Plot
            axes[i, j].scatter(distances, temp_diffs, alpha=0.6, s=15)

            axes[i, j].set_title(f"{test_temp}°C")

            if j == 0:
                axes[i, j].set_ylabel(f"{tray_ID}\nTemperature Difference (°C)")

            if i == 2:
                axes[i, j].set_xlabel("Average Distance from Sensors (SiPM positions)")

    fig.suptitle(f"{method} - Temperature Difference vs. Sensor Distance", fontsize=16)

    plt.savefig(
        os.path.join(distance_folder, f"{method}_Distance_Scatter_5.pdf"),
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()
"""

# ----
# Heatmap of the temperature difference assuming a 34 mV/C temperature coefficient
# ----
for method in methods:

    fig, axes = plt.subplots(3, 4, figsize=(20, 12), constrained_layout = True)

    all_heatmap_data = []

    # First, construct the 12 heatmap arrays
    for i, tray_ID in enumerate(tray_IDs):

        tray_heatmaps = []

        for j, test_temp in enumerate(heatmap_temps):

            heatmap_data = np.full((23, 20), np.nan)

            for sipm_index in temp_diff_map[tray_ID]:
                if tray_ID == "250911-1506" and sipm_index == 126:
                    continue

                if tray_ID == "250911-0802" and sipm_index == 289:
                    continue

                if test_temp in temp_diff_map[tray_ID][sipm_index][method]:

                    row = sipm_index // 20
                    col = sipm_index % 20

                    temp_diff = temp_diff_map[tray_ID][sipm_index][method][test_temp]

                    heatmap_data[row, col] = temp_diff

            tray_heatmaps.append(heatmap_data)

        all_heatmap_data.append(tray_heatmaps)

    # Now plot the heatmaps
    for j, test_temp in enumerate(heatmap_temps):

        # Find the maximum across all three trays for this temperature
        vmax = np.nanmax([
            all_heatmap_data[i][j]
            for i in range(3)
        ])

        for i, tray_ID in enumerate(tray_IDs):

            im = axes[i, j].imshow(
                all_heatmap_data[i][j],
                cmap="viridis",
                vmin=0,
                vmax=vmax,
                origin="upper"
            )

            axes[i, j].set_title(f"{test_temp}°C")
            axes[i, j].set_xlabel("SiPM Column")
            axes[i, j].set_ylabel("SiPM Row")

            # Label the tray on the left
            if j == 0:
                axes[i, j].annotate(
                    tray_ID,
                    xy=(-0.35, 0.5),
                    xycoords="axes fraction",
                    rotation=90,
                    ha="center",
                    va="center"
                )

        # One colorbar per temperature column
        fig.colorbar(
            im,
            ax=axes[:, j],
            label=f"Temperature Difference (°C)",
            shrink=0.8
        )

    fig.suptitle(f"{method} - Temperature Difference", fontsize=16)

    #plt.tight_layout()

    plt.savefig(
        os.path.join(heatmap_folder, f"{method}_Heatmap_5.pdf"),
        dpi=300,
        bbox_inches="tight"
    )

    # plt.show()
    plt.close()

"""
for method in methods:

    fig, axes = plt.subplots(3, 4, figsize=(18, 12))

    for i, tray_ID in enumerate(tray_IDs):

        for j, test_temp in enumerate(heatmap_temps):

            heatmap_data = np.full((23, 20), np.nan)

            for sipm_index in temp_diff_map[tray_ID]:

                if test_temp in temp_diff_map[tray_ID][sipm_index][method]:

                    row = sipm_index // 20
                    col = sipm_index % 20

                    temp_diff = temp_diff_map[tray_ID][sipm_index][method][test_temp]

                    heatmap_data[row, col] = temp_diff

            im = axes[i, j].imshow(
                heatmap_data,
                cmap="viridis",
                vmin=0,
                vmax=0.5,
                origin="upper"
            )

            axes[i, j].set_title(f"{test_temp}°C")
            axes[i, j].set_xlabel("SiPM Column")
            axes[i, j].set_ylabel("SiPM Row")

        # Label each row with its tray
        axes[i, 0].annotate(
            tray_ID,
            xy=(-0.35, 0.5),
            xycoords="axes fraction",
            rotation=90,
            ha="center",
            va="center"
        )

    fig.suptitle(f"{method} - Temperature Difference (°C)", fontsize=16)

    fig.colorbar(im, ax=axes, label="Temperature Difference (°C)", shrink=0.8)


    plt.tight_layout()

    plt.savefig(
        os.path.join(heatmap_folder, f"{method}_Heatmap.pdf"),
        dpi=300,
        bbox_inches="tight"
    )

    #plt.show()
    plt.close()
"""


        # coeffs, cov = np.polyfit(temps, vbds, 1, cov = True)

        # slope_meas = coeffs[0]
        # intercept_meas = coeffs[1]


        # # print(f"y1 = {slope_meas:.3f}x + {intercept_meas:.3f}")
        # # print(f"y2 = {slope_assertion:.3f}x + {intercept_assertion:.3f}")

        # temp_diff_map = {}

        # for i, temp in enumerate(temps):
        #     if i == 0:
        #         continue
        #     temp_diff = np.abs(temps[i] - temps_assertion[i])

        #     print(temp_diff)

    # plt.scatter(temps, vbds)
    # plt.scatter(temps_assertion, vbds)
    # plt.plot(temps, slope_meas * temps + intercept_meas, color = 'blue')
    # plt.plot(temps, slope_assertion * temps + intercept_assertion, color = 'red' )
    # plt.show()
"""
slope_results = {}
for method in methods:
        
    for sipm in IV_map[sipm_index]:

        if sipm not in slope_results:
            slope_results[sipm] = {}

        temps = np.array(IV_map[tray_ID][sipm]["temps"])

        for method in methods:
            VBD = np.array(IV_map[tray_ID][sipm][method])

            # Remove invalid VBD values and temperatures 
            valid = np.isfinite(VBD) & np.isfinite(temps)
            temps_valid = temps[valid]
            VBD_valid = VBD[valid]

            if len(np.unique(temps_valid)) <= 2:
                continue

            if len(np.unique(temps_valid)) >= 3:

                # Linear fit
                coeffs, cov = np.polyfit(temps_valid, VBD_valid, 1, cov = True)

                slope = coeffs[0]
                intercept = coeffs[1]

                slope_err = np.sqrt(cov[0, 0])
            else:
                continue

            # Index the minimum voltage/temperature value


            # Assert that 34 mV/C is the correc temperature coefficient.
            assertion = 0.034
            assertion_y = assertion * temps + intercept


            for temp in IV_map[sipm][method]["temps"]:
                assertion_y - VBD
"""




    
        

