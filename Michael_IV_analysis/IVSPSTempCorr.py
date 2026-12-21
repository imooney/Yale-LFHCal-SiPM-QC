import matplotlib.pyplot as plt
import numpy as np
import os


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


summaries_folders = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/251113-2101',
                     '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-0802',
                     '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/summaries/250911-1506']

methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]

IV_map = {}
for summary_folder in summaries_folders:

    tray_ID = os.path.basename(summary_folder)
    print(f"Processing summary for tray: {tray_ID}")

    IV_map[tray_ID] ={}


    RelDer_file = os.path.join(summary_folder, "Relative Derivative")
    InvDer_file = os.path.join(summary_folder, "Inverse Derivative")
    SecDer_file = os.path.join(summary_folder, "Second Derivative")
    Tangent_file = os.path.join(summary_folder, "Tangent")
    Parabolic_file = os.path.join(summary_folder, "Parabolic")

    method_files = {RelDer_file: "Relative Derivative", 
                    InvDer_file: "Inverse Derivative", 
                    SecDer_file: "Second Derivative",
                    Tangent_file: "Tangent", 
                    Parabolic_file: "Parabolic"}

    
    for method_file, method in method_files.items():
        with open(method_file, 'r') as f:
            lines = f.readlines()
            
            for i, line in enumerate(lines):
                if "SiPM Index:" in line:
                    sipm_index = int(line.split(":")[1].strip())

                    if sipm_index not in IV_map[tray_ID]:
                        IV_map[tray_ID][sipm_index] = {}

                    if method not in IV_map[tray_ID][sipm_index]: 
                        IV_map[tray_ID][sipm_index][method] = {"temps": [], "VBD": []}

                    blocks = lines[i+1:i+6]

                
                    for entry in blocks:
                        chunks = entry.split()
                        
                        
                        if len(chunks) == 2:
                            temp, VBD = chunks[0], chunks[1]

                            # Determine the entries with no data, none, na
                            if temp.lower() in ["no", "none", "na"] or VBD.lower() in ["no", "none", "na"]:
                                continue

                            # Convert valid entries to floats
                            temp = float(temp)
                            VBD = float(VBD)

                            IV_map[tray_ID][sipm_index][method]["temps"].append(temp)
                            IV_map[tray_ID][sipm_index][method]["VBD"].append(VBD)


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
                
"""
IV_indices = []

methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]
tray_ID = tray_IDs[2] # Changes this to the tray you want to analyze
method = methods[4] # Changes this to the method you want to analyze

for sipm in IV_map[tray_ID]:
    temps = IV_map[tray_ID][sipm][method]["temps"]
    VBDs = IV_map[tray_ID][sipm][method]["VBD"]

    if len(temps) > 1 and len(VBDs) > 1:
        # Fit a linear model to the data
        coeffs = np.polyfit(temps, VBDs, 1)
        slope, intercept = coeffs

        if sipm == 126:
            continue

        # Store the slope and intercept in the dictionary
        IV_map[tray_ID][sipm][method]["slope"] = slope
        IV_map[tray_ID][sipm][method]["intercept"] = intercept
        IV_indices.append(sipm)
    else:
        IV_map[tray_ID][sipm][method]["slope"] = None
        IV_map[tray_ID][sipm][method]["intercept"] = None

SPS_indices = []
for sipm in SPS_map[tray_ID]:
    temps = SPS_map[tray_ID][sipm]["temps"]
    VBDs = SPS_map[tray_ID][sipm]["VBD"]

    if len(temps) > 1 and len(VBDs) > 1:
        # Fit a linear model to the data
        coeffs = np.polyfit(temps, VBDs, 1)
        slope, intercept = coeffs

        # Store the slope and intercept in the dictionary
        SPS_map[tray_ID][sipm]["slope"] = slope
        SPS_map[tray_ID][sipm]["intercept"] = intercept
        SPS_indices.append(sipm)
    else:
        SPS_map[tray_ID][sipm]["slope"] = None
        SPS_map[tray_ID][sipm]["intercept"] = None

IV_indices = np.array(IV_indices, dtype=int)
SPS_indices = np.array(SPS_indices, dtype=int)

fig, ax = plt.subplots(figsize=(16, 9))

SPS_slopes = [SPS_map[tray_ID][sipm]["slope"] for sipm in SPS_indices if SPS_map[tray_ID][sipm]["slope"] is not None]
IV_slopes = [IV_map[tray_ID][sipm][method]["slope"] for sipm in IV_indices if IV_map[tray_ID][sipm][method]["slope"] is not None]
ax.scatter(IV_indices, IV_slopes, color='blue', label=f'{method}', s = 20, edgecolor = 'black', linewidth = 0.5, alpha=0.7)
ax.scatter(SPS_indices, SPS_slopes, color='red', label='SPS Method', s = 20, edgecolors='black', linewidth=0.5, alpha=0.7)
ax.set_xlabel('SIPM Index')
ax.set_ylabel('Temperature Coefficient (mV/°C)')
ax.set_title(f'Temperature Coefficients of {method} and SPS Method\nTray: {tray_ID}')
ax.legend()
ax.grid(True, linestyle='--', alpha=0.6)
plt.show()
"""
