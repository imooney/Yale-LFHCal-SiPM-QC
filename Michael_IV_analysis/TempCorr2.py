import matplotlib.pyplot as plt
import numpy as np
import os
from scipy.optimize import curve_fit
import glob
from scipy.optimize import brentq
from scipy.signal import savgol_filter
from scipy.interpolate import interp1d
import matplotlib.gridspec as gridspec
from scipy.stats import linregress

# -----------------------------------------------------------------------------
# This code seeks to find the temperature coefficient for the different methods
# -----------------------------------------------------------------------------

def temp_sipm(filepath):

    with open (filepath, 'r') as f:
        lines = f.readlines()

        temp_lines = lines[18:20]
        temp_array = []
        for line in temp_lines:
            parts2 = line.split()
            temps = float(parts2[2])
            temp_array.append(temps)
        temp_array = np.array(temp_array)
        avg_temp = np.round(np.mean(temp_array), 2)

        sipmindex = lines[6].split(':')[1].strip()
    return avg_temp, sipmindex

# Outputs the current and voltage within that file as an array
def detIV(file):
    voltage_list = []
    current_list = []
    # Read the file
    
    textfile = file
    with open(textfile, "r") as f:
        lines = f.readlines()
    
    # Current and voltage are aligned in this way
    # So identify the lines with only 4 entries
    for line in lines: 
        parts = line.split()

        if len(parts) == 4:
            try: 
                index = float(parts[0]) #Number
                smu_v = float(parts[1]) #SMU voltage
                dmm_v = float(parts[2]) #DMM voltage
                c = float(parts[3]) #Current 
                voltage_list.append(dmm_v)
                current_list.append(c)
            except ValueError:
                continue
                
    # Current and voltage are appended to arrays 
    voltage_array = np.array(voltage_list[6:])
    current_array = np.array(current_list[6:])

    current_array = current_array * 1E6
    return voltage_array, current_array

# Determines the breakdown voltage using the relative derivative method
def RelDer(vol, cur):
    try: 
        # Calculate the first derivative of the natural log
        dln_dV = np.gradient(np.log(cur), vol)

        # A gaussian is fit to the peak of the derivative
        def gaussian(x, amplitude, mean, sigma):
            return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)
        
        # Use the maximum value of the arrays as a reference point for the Gaussian fit
        peak_index = np.argmax(dln_dV)
        peak_voltage = vol[peak_index]

        # Define a range around the peak for the Gaussian fit
        range = 0.10
        lower = peak_voltage - range
        upper = peak_voltage + range

        # Fit window
        # Cuts the data using a boolean mask to only include the data within the defined range
        mask = (vol >= lower) & (vol <= upper)
        vol_cut    = vol[mask]
        dln_dV_cut = dln_dV[mask]

        # Fits a Gaussian to the fit window
        p0 = [max(dln_dV_cut), peak_voltage, range]
        popt, _ = curve_fit(gaussian, vol_cut, dln_dV_cut, p0=p0)

        # The mean of the fitted Gaussian is taken as the breakdown voltage
        VBD = popt[1] 

        return VBD

    except Exception as e:
        #print(f"Error in calculating Relative Derivative forSiPM: {SiPM_file_map[SiPM]}")
        print(f"Error: {e}")
        return None
    
# Determines the breakdown voltage using the inverse derivative method
def InvDer(vol, cur, RD):
    try: 
        ln_current = np.log(cur)
        dln_dV = np.gradient(ln_current, vol)
        Invdln_dV = 1 / dln_dV

        # Boundaries for the fit
        lower_boundary = RD + 0.05
        upper_boundary = vol.max() - 0.1

        # Cut out only the data in the fit window
        mask         = (vol >= lower_boundary) & (vol <= upper_boundary)
        v_fit        = vol[mask]
        InvDerv_fit  = Invdln_dV[mask]

        # Fit a straight line to the rising region
        slope, intercept = np.polyfit(v_fit, InvDerv_fit, 1)

        # Breakdown voltage is where the line crosses y = 0
        VBD = -intercept / slope

        return VBD

    except Exception as e:
        #print(f"Error in calculating Inverse Derivative for SiPM: {SiPM_file_map[SiPM]}")
        print(f"Error: {e}")    
        return None
    
# Determines the breakdown voltage using the second derivative method
def SecDer(vol, cur): 
    try: 
        ln_current = np.log(cur)

        dln_dV = savgol_filter(np.gradient(ln_current, vol), window_length = 11, polyorder = 3)
        d2ln_dV = savgol_filter(np.gradient(dln_dV, vol), window_length = 11, polyorder = 3)

        # Fits a gaussian to the peak 
        def gaussian(x, amplitude, mean, sigma):
            return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

        # Uses the maximum value as a initial guess for the 'mean' of the Gaussian
        peak_index = np.argmax(d2ln_dV)
        peak_voltage = vol[peak_index]

        # Range of the window 
        range = 0.10
        lower = peak_voltage - range
        upper = peak_voltage + range

        # Boolean mask to restrict voltage values within the window
        mask = (vol >= lower) & (vol <= upper)
        vol_cut    = vol[mask]
        d2ln_dV_cut = d2ln_dV[mask]

        # Fit Gaussian to ONLY the data from the window
        p0 = [max(d2ln_dV_cut), peak_voltage, range]
        popt, _ = curve_fit(gaussian, vol_cut, d2ln_dV_cut, p0=p0)
        
        VBD = popt[1] # The center of the gaussian is the brekadown voltage
        return VBD
    
    except Exception as e:
        #print(f"Error in calculating Second Derivative for SiPM: {SiPM_file_map[SiPM]}")
        print(f"Error: {e}")
        return None

# Determines the breakdown voltage using the tangent method
def Tangent(vol, cur, RD): 
    print("voltage:", vol)
    print("current:", cur)

    try: 

        ln_current = np.log(cur)

        # Baseline region

        left_window = (vol >= vol.min()) & (vol <= RD - 0.60)

        if np.sum(left_window) < 2:
            print("Tangent ERROR:")
            print("  Vmin =", vol.min())
            print("  Vmax =", vol.max())
            print("  RD =", RD)
            print("  RD - 0.60 =", RD - 0.60)
            print("  Number of baseline points =", np.sum(left_window))
            return None
    # try: 
    #     ln_current = np.log(cur)

    #     # Creates a fit window for the linear line fit to the left of the breakdown voltage
    #     left_window = (vol >= vol.min()) & (vol <= RD - 0.60)
    #     print("window:",left_window)
    #     # Performs a linear fit for the baseline using the left_window
    #     m_baseline, b_baseline = np.polyfit(vol[left_window], ln_current[left_window], 1)
    #     print(f"m_baseline: {m_baseline}, b_baseline: {b_baseline}")
    #     # Creates a fit window for the linear line at the inflection point 
    #     inflection_window = (vol >= RD - 0.20) & (vol <= RD + 0.20)

    #     # Uses the inflection window to perform a linear fit to the inflection point
    #     m_inflection, b_inflection = np.polyfit(vol[inflection_window], ln_current[inflection_window], 1)

    #     # The breakdown is taken as the intersection of the two lines
    #     VBD = (b_baseline - b_inflection) / (m_inflection - m_baseline)
    #     return VBD

    except Exception as e:
        #print(f"Error in calculating Tangent method for SiPM: {SiPM_file_map[SiPM]}")
        print(f"Error: {e}")
        return None

def Parabolic(vol, cur, RD):
    try: 
        ln_current = np.log(cur)

        # Uses a boolean loop to create a window for the baseline fit
        left_mask = (vol >= vol.min()) & (vol <= RD - 0.55)
        voltage_left = vol[left_mask]
        current_left = ln_current[left_mask]

        # Calculates the slope and intercept for the baseline fit line
        m_baseline, b_baseline = np.polyfit(voltage_left, current_left, 1)

        # Shifts voltage to make fitting more stable
        v_shifted = vol - RD

        # Window for the Parabolic fit
        para_mask = (v_shifted >= 0.05) & (v_shifted <= v_shifted.max())
        # Fits parabola only to original raw IV points
        a, b, c = np.polyfit(v_shifted[para_mask], cur[para_mask], 2)

        def objective(v):
            # vs is the shifted voltage
            vs = v - RD
            parabolic_val = a * vs ** 2 + b * vs + c # Evaluates the parabolic equation at vs
            baseline_val = np.exp(m_baseline*v + b_baseline) # Evaluates the baseline at vs
            
            # brentq will use parabolic_val - baseline_val to find the intersection of the two functions
            # Notably, when parabolic - baseline = 0 lies the intersection or VBD given by the parabolic method
            return parabolic_val - baseline_val

            # Find intersection using brentq
        try:
            f_start = objective(vol.min())
            f_end = objective(vol.max())

            if f_start * f_end > 0:
                return None

        except Exception as e:
                    #print(f"Error in brentq for SiPM: {SiPM_file_map[SiPM]}")
                    print(f"Error: {e}")
                    return None

        VBD = brentq(objective, vol.min(), vol.max(), xtol = 1e-6)
        return VBD
        
    except Exception as e:
       #print(f"Error in calculating Parabolic method for SiPM: {SiPM_file_map[SiPM]}")
        print(f"Error: {e}")
        return None
folder = "/Users/mekail/Documents/Wright Lab/Main Code/Temperature3"
temp_folders = [ 
    f for f in os.listdir(folder)
    if os.path.isdir(os.path.join(folder, f))
]

plot_folder = "/Users/mekail/Documents/Wright Lab/Main Code/Plots"
temp_plot_folder = os.path.join(plot_folder, "temp plots")
os.makedirs(temp_plot_folder, exist_ok=True)


methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative"] # "Tangent", "Parabolic"]
abbreviations = {
    "Relative Derivative": "RD",
    "Inverse Derivative": "INV",
    "Second Derivative": "SEC",
    "Tangent": "TAN",
    "Parabolic": "PAR"
    }


slope_vbd = {method: {"sipm": [], "vbd_25": [], "slopes": []} for method in methods}
for temp_folder in temp_folders: 
    temp_folder_path = os.path.join(folder, temp_folder)
    text_folder = os.path.join(temp_folder_path , "parsed_txt")
    file_pattern = os.path.join(text_folder, "*.txt")
    text_files = glob.glob(file_pattern)

    # Temperature: RD, Inv, Sec, Tan, Para
    history_key = {}

    for temp_file in text_files:
        temp, sipmindex = temp_sipm(temp_file)
        voltage, current = detIV(temp_file)
        VBD_RD = RelDer(voltage, current)
        VBD_Inv = InvDer(voltage, current, VBD_RD)
        VBD_Sec = SecDer(voltage, current)
        # VBD_Tangent = Tangent(voltage, current, VBD_RD)
        # VBD_Parabolic = Parabolic(voltage, current, VBD_RD)
        #print(f"RD: {VBD_RD}, \nINV: {VBD_Inv}, \nSEC: {VBD_Sec}, \nTAN: {VBD_Tangent}, \nPAR: {VBD_Parabolic}")

        if temp not in history_key:
            history_key[temp] = {"Relative Derivative": [], "Inverse Derivative": [], "Second Derivative": []} # "Tangent": [], "Parabolic": []

        history_key[temp]["Relative Derivative"].append(VBD_RD)
        history_key[temp]["Inverse Derivative"].append(VBD_Inv)
        history_key[temp]["Second Derivative"].append(VBD_Sec)
        # history_key[temp]["Tangent"].append(VBD_Tangent)
        # history_key[temp]["Parabolic"].append(VBD_Parabolic)



    
    #Plotting the relationship between temperature and brekadown voltage
        # There are 5 plots in a figure, 2 rows 3 columns.
        fig = plt.figure(figsize=(14, 8))
        gs = gridspec.GridSpec(2, 3, figure=fig)

        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        ax3 = fig.add_subplot(gs[0, 2])
        # ax4 = fig.add_subplot(gs[1, 0])
        # ax5 = fig.add_subplot(gs[1, 1])

        text_ax = fig.add_subplot(gs[1, 2])
        text_ax.axis('off')

        # For loop
        axes = [ax1, ax2, ax3] # ax4, ax5]

        slope_results = {}

        # Loop for the methods
        for i, method in enumerate(methods):
            ax = axes[i]

            # Temperature correction for methods
            temps = [t for t in history_key for _ in history_key[t][method]]
            VBD = [v_bd for t in history_key for v_bd in history_key[t][method]]

            print("temps:", temps)
            print("VBD:", VBD)
            print("unique temps:", np.unique(temps))
            print("number of points:", len(temps))

            # Determining the linear line
            slope, intercept = np.polyfit(temps, VBD, 1)
            x_fit = np.linspace(min(temps), max(temps), 100)
            y_fit = slope * x_fit + intercept

            # Determine the uncertainities of the slope and prints it out
            coeffs, cov = np.polyfit(temps, VBD, 1, cov=True)
            slope = coeffs[0]
            slope_err = np.sqrt(cov[0,0])
            print(f"{method}")
            print(f"  Slope = {slope:.4f} ± {slope_err:.4f} V/°C\n")

            equation_label = f"$V_{{BD}}$= {slope:.4f}x + {intercept:.3f}"

            slope_results[method] = {
            "slope": slope,
            "intercept": intercept,
            "error": slope_err
            }

            vbd_corrected_at_25 = slope * 25 + intercept
            slope_vbd[method]["sipm"].append(sipmindex)
            slope_vbd[method]["vbd_25"].append(vbd_corrected_at_25)
            slope_vbd[method]["slopes"].append(slope * 1000)

        # Loop through methods and plot all accumulated SiPM points onto their respective subplots
        for i, method in enumerate(methods):
            ax = axes[i]
        
            x_data = slope_vbd[method]["vbd_25"]
            y_data = slope_vbd[method]["slopes"]

            # Scatter plot containing all SiPMs for this method
            ax.scatter(x_data, y_data, color='blue', s=60, alpha=0.7, edgecolors='k', zorder=3)

            ax.set_title(method, weight='bold')
            ax.grid(True, linestyle='--', alpha=0.6)
            ax.tick_params(axis='both', which='major', labelsize=10)
        
            ax.set_xlabel("Breakdown Voltage (V) @ 25°C", fontsize=10)
            ax.set_ylabel("Temp. Coefficient (mV/°C)", fontsize=10)
plt.tight_layout()
plt.show()

    


# slope_vbd = {method: {"sipm": [], "vbd_25": [], "slopes": []} for method in methods}
# for sipm in sipm_folders:

#     # Temperature: RD, Inv, Sec, Tan, Para
#     history_key = {}
    
#     sipm_folder = os.path.join(folder, sipm)
#     text_folder = os.path.join(sipm_folder, "parsed_txt")
#     file_pattern = os.path.join(text_folder, "*.txt")
#     text_files = glob.glob(file_pattern)

#     for temp_file in text_files:
    
#         temp, sipmindex = temp_sipm(temp_file)
#         voltage, current = detIV(temp_file)
#         VBD_RD = RelDer(voltage, current)
#         VBD_Inv = InvDer(voltage, current, VBD_RD)
#         VBD_Sec = SecDer(voltage, current)
#         VBD_Tangent = Tangent(voltage, current, VBD_RD)
#         VBD_Parabolic = Parabolic(voltage, current, VBD_RD)

#         if temp not in history_key:
#             history_key[temp] = {"Relative Derivative": [], "Inverse Derivative": [], "Second Derivative": [], "Tangent": [], "Parabolic": []}
#             history_key[temp]["Relative Derivative"].append(VBD_RD)
#             history_key[temp]["Inverse Derivative"].append(VBD_Inv)
#             history_key[temp]["Second Derivative"].append(VBD_Sec)
#             history_key[temp]["Tangent"].append(VBD_Tangent)
#             history_key[temp]["Parabolic"].append(VBD_Parabolic)


#     # Plotting the relationship between temperature and brekadown voltage
#     # There are 5 plots in a figure, 2 rows 3 columns.
#     fig = plt.figure(figsize=(14, 8))
#     gs = gridspec.GridSpec(2, 3, figure=fig)

#     ax1 = fig.add_subplot(gs[0, 0])
#     ax2 = fig.add_subplot(gs[0, 1])
#     ax3 = fig.add_subplot(gs[0, 2])
#     ax4 = fig.add_subplot(gs[1, 0])
#     ax5 = fig.add_subplot(gs[1, 1])

#     text_ax = fig.add_subplot(gs[1, 2])
#     text_ax.axis('off')

#     # For loop
#     axes = [ax1, ax2, ax3, ax4, ax5]

#     slope_results = {}

#     # Loop for the methods
#     for i, method in enumerate(methods):
#         ax = axes[i]

#         # Temperature correction for methods
#         temps = [t for t in history_key for _ in history_key[t][method]]
#         VBD = [v_bd for t in history_key for v_bd in history_key[t][method]]

#         # Determining the linear line
#         slope, intercept = np.polyfit(temps, VBD, 1)
#         x_fit = np.linspace(min(temps), max(temps), 100)
#         y_fit = slope * x_fit + intercept

#         # Determine the uncertainities of the slope and prints it out
#         coeffs, cov = np.polyfit(temps, VBD, 1, cov=True)
#         slope = coeffs[0]
#         slope_err = np.sqrt(cov[0,0])
#         print(f"{method}")
#         print(f"  Slope = {slope:.4f} ± {slope_err:.4f} V/°C\n")

#         equation_label = f"$V_{{BD}}$= {slope:.4f}x + {intercept:.3f}"

#         slope_results[method] = {
#         "slope": slope,
#         "intercept": intercept,
#         "error": slope_err
#         }

#         vbd_corrected_at_25 = slope * 25 + intercept
#         slope_vbd[method]["sipm"].append(sipmindex)
#         slope_vbd[method]["vbd_25"].append(vbd_corrected_at_25)
#         slope_vbd[method]["slopes"].append(slope * 1000)

#     # Loop through methods and plot all accumulated SiPM points onto their respective subplots
#     for i, method in enumerate(methods):
#         ax = axes[i]
        
#         x_data = slope_vbd[method]["vbd_25"]
#         y_data = slope_vbd[method]["slopes"]

#         # Scatter plot containing all SiPMs for this method
#         ax.scatter(x_data, y_data, color='blue', s=60, alpha=0.7, edgecolors='k', zorder=3)

#         ax.set_title(method, weight='bold')
#         ax.grid(True, linestyle='--', alpha=0.6)
#         ax.tick_params(axis='both', which='major', labelsize=10)
        
#         ax.set_xlabel("Breakdown Voltage (V) @ 25°C", fontsize=10)
#         ax.set_ylabel("Temp. Coefficient (mV/°C)", fontsize=10)
# plt.tight_layout()
# plt.show()


"""
for sipm in sipm_folders:

    # Temperature: RD, Inv, Sec, Tan, Para
    history_key = {}
    
    sipm_folder = os.path.join(folder, sipm)
    text_folder = os.path.join(sipm_folder, "parsed_txt")
    file_pattern = os.path.join(text_folder, "*.txt")
    text_files = glob.glob(file_pattern)

    for temp_file in text_files:
    
        temp, sipmindex = temp_sipm(temp_file)
        voltage, current = detIV(temp_file)
        VBD_RD = RelDer(voltage, current)
        VBD_Inv = InvDer(voltage, current, VBD_RD)
        VBD_Sec = SecDer(voltage, current)
        VBD_Tangent = Tangent(voltage, current, VBD_RD)
        VBD_Parabolic = Parabolic(voltage, current, VBD_RD)

        if temp not in history_key:
            history_key[temp] = {"Relative Derivative": [], "Inverse Derivative": [], "Second Derivative": [], "Tangent": [], "Parabolic": []}
            history_key[temp]["Relative Derivative"].append(VBD_RD)
            history_key[temp]["Inverse Derivative"].append(VBD_Inv)
            history_key[temp]["Second Derivative"].append(VBD_Sec)
            history_key[temp]["Tangent"].append(VBD_Tangent)
            history_key[temp]["Parabolic"].append(VBD_Parabolic)


    # Plotting the relationship between temperature and brekadown voltage
    # There are 5 plots in a figure, 2 rows 3 columns.
    fig = plt.figure(figsize=(14, 8))
    gs = gridspec.GridSpec(2, 3, figure=fig)

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])
    ax4 = fig.add_subplot(gs[1, 0])
    ax5 = fig.add_subplot(gs[1, 1])

    text_ax = fig.add_subplot(gs[1, 2])
    text_ax.axis('off')

    # For loop
    axes = [ax1, ax2, ax3, ax4, ax5]

    slope_results = {}

    print(sipmindex)
    # Loop for the methods
    for i, method in enumerate(methods):
        ax = axes[i]

        # Temperature correction for methods
        temps = [t for t in history_key for _ in history_key[t][method]]
        VBD = [v_bd for t in history_key for v_bd in history_key[t][method]]

        # Determining the linear line
        slope, intercept = np.polyfit(temps, VBD, 1)
        x_fit = np.linspace(min(temps), max(temps), 100)
        y_fit = slope * x_fit + intercept

        # Determine the uncertainities of the slope and prints it out
        coeffs, cov = np.polyfit(temps, VBD, 1, cov=True)
        slope = coeffs[0]
        slope_err = np.sqrt(cov[0,0])
        print(f"{method}")
        print(f"  Slope = {slope:.4f} ± {slope_err:.4f} V/°C\n")

        equation_label = f"$V_{{BD}}$= {slope:.4f}x + {intercept:.3f}"

        slope_results[method] = {
        "slope": slope,
        "intercept": intercept,
        "error": slope_err
        }

        max_temp = max(temps)
        max_index = temps.index(max_temp)
        vbd_max = VBD[max_index]
        vbd_corrected_at_25 = vbd_max - slope * (max_temp - 25)

        ax.set_title(method, weight = 'bold')
        ax.plot(x_fit, y_fit, color = 'red', label = equation_label)
        ax.scatter(temps, VBD, color = 'blue', label = 'SiPM Data')
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.tick_params(axis='both', which='major', labelsize=12)

        ax.set_xlabel("Temperature (°C)")
        ax.set_ylabel("Breakdown Voltage (V)")
        ax.legend(fontsize=13.5, loc = 'upper left')

        box_lines = [f"Temperature Coefficient Summary", f"251016-1206-{sipmindex}", f"Vbd @ 25 °C {np.round(vbd_corrected_at_25, 3)} V", "-" * 31]

    for method, vals in slope_results.items():
        abbr = abbreviations.get(method, method) 
        line = f"{abbr} = {vals['slope']:.4f} ± {vals['error']:.4f}"
        box_lines.append(line)

    text_ax = fig.add_subplot(gs[1, 2])
    text_ax.axis('off')

    box_text = "\n".join(box_lines)

    text_ax.text(
        0.1, 0.5, 
        box_text,
        transform=text_ax.transAxes,
        fontsize=10,
        verticalalignment='center',
        family='monospace',  # Keeps your abbreviations nicely aligned vertically
        bbox=dict(boxstyle='round,pad=0.8', facecolor='white', edgecolor='gray', alpha=0.9)
    )

    plot_name = f"sipm_{sipmindex}_temperature_analysis.png"
    output_path = os.path.join(temp_plot_folder, plot_name)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
"""




