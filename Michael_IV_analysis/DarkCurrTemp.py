import matplotlib.pyplot as plt
import numpy as np
import os
import glob

tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101'
tray_ID = os.path.basename(tray_folder)
print("Tray ID:", tray_ID)
temp_study_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study'
temp_study_summaries = os.path.join(temp_study_folder, 'summaries')

plots_folder = os.path.join(temp_study_folder, 'plots')
plots_tray_folder = os.path.join(plots_folder, tray_ID)
dark_current_folder = os.path.join(plots_tray_folder, 'dark current')
os.makedirs(plots_tray_folder, exist_ok=True)
os.makedirs(dark_current_folder, exist_ok = True)

temp_folders = [f for f in os.listdir(tray_folder) if os.path.isdir(os.path.join(tray_folder, f))]

history_key = {}
for temp_folder in temp_folders:
    
    temp_path = os.path.join(tray_folder, temp_folder)
    temp_folder_path = os.path.join(tray_folder, temp_folder)
    text_folder = os.path.join(temp_folder_path, "parsed_txt")
    files = glob.glob(os.path.join(text_folder, "*.txt"))
    
    print(f"Processing files in {temp_folder}\n")
    

    for file in files:
        with open(file, 'r') as f:
            lines = f.readlines()
            sipm_index = int(lines[6].split(':')[1].strip())
            dark_current1 = float(lines[135].split(':')[1].strip().split()[0]) * 1E9 
            dark_current2 = float(lines[136].split(':')[1].strip().split()[0]) * 1E9 
            start_temp = float(lines[139].split(':')[1].strip().split()[0])
            end_temp = float(lines[140].split(':')[1].strip().split()[0])
            avg_temp = (start_temp + end_temp) / 2

            if sipm_index not in history_key:
                history_key[sipm_index] = {"temps": [], "dark_current1": [], "dark_current2": []}

            history_key[sipm_index]["temps"].append(avg_temp)
            history_key[sipm_index]["dark_current1"].append(dark_current1)
            history_key[sipm_index]["dark_current2"].append(dark_current2)
    print(f"Finished processing files in {temp_folder}")

for i in history_key:
    if len(history_key[i]["temps"]) >= 4:
        print(f"Plotting Temperature Vs. Dark current for sipm {i}")
        history_key[i]["temps"] = np.array(history_key[i]["temps"])
        history_key[i]["dark_current1"] = np.array(history_key[i]["dark_current1"])
        history_key[i]["dark_current2"] = np.array(history_key[i]["dark_current2"])

        coeffs1 = np.polyfit(history_key[i]['temps'], history_key[i]['dark_current1'], 1)
        coeffs2 = np.polyfit(history_key[i]['temps'], history_key[i]['dark_current2'], 1)

        slope1 = coeffs1[0]
        slope2 = coeffs2[0]

        coeffs1 = np.polyfit(history_key[i]['temps'], history_key[i]['dark_current1'], 1)
        slope1 = coeffs1[0] 
        intercept1 = coeffs1[1] 

        coeffs2 = np.polyfit(history_key[i]['temps'], history_key[i]['dark_current2'], 1)
        slope2 = coeffs2[0]
        intercept2 = coeffs2[1]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        temps = np.array(history_key[i]['temps'])
        dark_current1 = np.array(history_key[i]['dark_current1'])
        dark_current2 = np.array(history_key[i]['dark_current2'])
        ax1.scatter(temps, dark_current1, label='Dark Current 1', color='blue')
        ax1.plot(temps, slope1 * temps + intercept1, label=f'y = {slope1:.4f}x + {intercept1:.4f}', color='red')
        ax1.set_xlabel('Average Temperature (°C)')
        ax1.set_ylabel('Dark Current 1 (nA)')
        ax1.set_title('Dark Current 1 vs Temperature')
        ax1.legend()
        ax1.grid(True, linestyle='--', alpha=0.4)

        ax2.scatter(temps, dark_current2, label='Dark Current 2', color='blue')
        ax2.plot(temps, slope2 * temps + intercept2, label=f'y = {slope2:.4f}x + {intercept2:.4f}', color='red')
        ax2.set_xlabel('Average Temperature (°C)')
        ax2.set_ylabel('Dark Current 2 (nA)')
        ax2.set_title('Dark Current 2 vs Temperature')
        ax2.legend()
        ax2.grid(True, linestyle='--', alpha=0.4)
        fig.suptitle(f'SiPM {i}: Dark Current vs Temperature')
        plot_name = os.path.join(dark_current_folder, f"SiPM_{i}_dark_currents.png")
        plt.tight_layout()
        plt.savefig(plot_name, dpi=100, bbox_inches='tight')
        plt.close()

    else: 
        continue







# plt.plot(history_key[sipm]['temps'], slope1 * np.array(history_key[sipm]['temps']) + intercept1, label=f"y = {slope1:.4f}x + {intercept1:.4f}", color='red')
# plt.plot(history_key[sipm]['temps'], slope2 * np.array(history_key[sipm]['temps']) + intercept2, label=f"y = {slope2:.4f}x + {intercept2:.4f}", color='crimson')
# plt.scatter(history_key[sipm]['temps'], history_key[sipm]['dark_current1'], label='Dark Current 1', color='lightblue')
# plt.scatter([history_key[sipm]['temps']], [history_key[sipm]['dark_current2']], label='Dark Current 2', color='blue')
# plt.xlabel('Average Temperature (°C)')
# plt.ylabel('Dark Current 1 (μA)')
# plt.title('Dark Current vs Temperature')
# plt.legend()
# plt.grid(True, linestyle = '--', alpha = 0.4)
# plt.show()

#plt.scatter()
