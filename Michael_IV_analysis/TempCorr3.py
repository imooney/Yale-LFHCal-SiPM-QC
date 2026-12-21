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
from matplotlib.ticker import MaxNLocator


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

print("All imports completed.", flush=True)
# -----------------------------------------------------------------------------
# This code seeks to find the temperature coefficient for the different methods
# -----------------------------------------------------------------------------



def temp_sipm(filepath):

    with open (filepath, 'r') as f:
        lines = f.readlines()

        temp_lines = lines[18:20]
        print("Temp:", temp_lines)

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

    try: 

        ln_current = np.log(cur)

        # Baseline region

        left_window = (vol >= vol.min()) & (vol <= RD - 0.60)
  
        # Performs a linear fit for the baseline using the left_window
        m_baseline, b_baseline = np.polyfit(vol[left_window], ln_current[left_window], 1)
    
        # Creates a fit window for the linear line at the inflection point 
        inflection_window = (vol >= RD - 0.20) & (vol <= RD + 0.20)

        # Uses the inflection window to perform a linear fit to the inflection point
        m_inflection, b_inflection = np.polyfit(vol[inflection_window], ln_current[inflection_window], 1)

        # The breakdown is taken as the intersection of the two lines
        VBD = (b_baseline - b_inflection) / (m_inflection - m_baseline)
        return VBD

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

trays = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101', 
         '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802', 
         '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506']
# #folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802'
# folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101'


plot_folder = "/Users/mekail/Documents/Wright Lab/Main Code/Plots"
temp_plot_folder = os.path.join(plot_folder, "temp plots")
os.makedirs(temp_plot_folder, exist_ok=True)

tray_IDs = [os.path.basename(tray) for tray in trays]

methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]
abbreviations = {
    "Relative Derivative": "RD",
    "Inverse Derivative": "INV",
    "Second Derivative": "SEC",
    "Tangent": "TAN",
    "Parabolic": "PAR"
    }
history_key = {tray_ID: {} for tray_ID in tray_IDs}

slope_vbd = {tray_ID: 
            {method: {"sipm": [], "vbd_16": [], "vbd_25": [], "slopes": []} for method in methods} 
            for tray_ID in tray_IDs}

bad_sipms = {
    "250911-1506": {"126"},
}

for tray in trays:
    print(tray)
    temp_folders = [f for f in os.listdir(tray) if os.path.isdir(os.path.join(tray, f))]
    tray_ID = os.path.basename(tray)

    print(f"\n Processing Tray: {tray_ID}") 
    # Loops through the temperature folders
    for temp_folder in temp_folders:
        temp_folder_path = os.path.join(tray, temp_folder)
        text_folder = os.path.join(temp_folder_path, "parsed_txt")
        file_pattern = os.path.join(text_folder, "*.txt")
        text_files = glob.glob(file_pattern)

        #print(f"\nProcessing temperature folder: {temp_folder}")

        for temp_file in text_files:
            temp, sipmindex = temp_sipm(temp_file)
            voltage, current = detIV(temp_file)

            #print(f"\nProcessing {tray} sipm: {sipmindex}")
            VBD_RD = RelDer(voltage, current)
            VBD_Inv = InvDer(voltage, current, VBD_RD)
            VBD_Sec = SecDer(voltage, current)
            VBD_Tangent = Tangent(voltage, current, VBD_RD)
            VBD_Parabolic = Parabolic(voltage, current, VBD_RD)

            # If the sipm entry doesn't exist create in map
            if sipmindex not in history_key[tray_ID]:
                history_key[tray_ID][sipmindex] = {"temps": [], "nominal_temps": [], "Relative Derivative": [], "Inverse Derivative": [], "Second Derivative": [],
                                        "Tangent": [], "Parabolic": []}

            # Store the temperature and VBD for the sipm
            history_key[tray_ID][sipmindex]["temps"].append(temp)
            history_key[tray_ID][sipmindex]["nominal_temps"].append(float(temp_folder.replace("C", "")))
            history_key[tray_ID][sipmindex]["Relative Derivative"].append(VBD_RD)
            history_key[tray_ID][sipmindex]["Inverse Derivative"].append(VBD_Inv)
            history_key[tray_ID][sipmindex]["Second Derivative"].append(VBD_Sec)
            history_key[tray_ID][sipmindex]["Tangent"].append(VBD_Tangent)
            history_key[tray_ID][sipmindex]["Parabolic"].append(VBD_Parabolic)

    for sipmindex in history_key[tray_ID]:

        if sipmindex in bad_sipms.get(tray_ID, set()):
            print(f"Skipping SiPM {sipmindex} in tray {tray_ID} (bad test)")
            continue

        temps = np.array(history_key[tray_ID][sipmindex]["temps"], dtype=float)
        nominal_temps = np.array(history_key[tray_ID][sipmindex]["nominal_temps"], dtype=float)

        # Finds the nominal 16C measurement
        nominal_indices = np.where(np.isclose(nominal_temps, 16))[0]
        if len(nominal_indices) == 0:
            continue
        index_16C = nominal_indices[0]

        for method in methods:
            VBD = np.array(history_key[tray_ID][sipmindex][method], dtype=float)

            # Skip if this method failed at 16C
            if not np.isfinite(VBD[index_16C]):
                continue

            valid = np.isfinite(VBD) & np.isfinite(temps)
            temps_fit = temps[valid]
            VBD_fit = VBD[valid]

            # Need at least four different temperatures
            if len(np.unique(temps_fit)) < 4:
                continue

            slope, intercept = np.polyfit(temps_fit, VBD_fit, 1)

            vbd_corrected_at_25 = slope * 25 + intercept

            slope_vbd[tray_ID][method]["sipm"].append(sipmindex)
            slope_vbd[tray_ID][method]["vbd_16"].append(VBD[index_16C])
            slope_vbd[tray_ID][method]["vbd_25"].append(vbd_corrected_at_25)
            slope_vbd[tray_ID][method]["slopes"].append(slope * 1000)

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

trays = ['/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101',
        '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802',
        '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506']

tray_IDs = [os.path.basename(tray) for tray in trays]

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
    temp_coeffs1 = np.array(slope_vbd["251113-2101"][methods[i]]["slopes"])
    temp_coeffs2 = np.array(slope_vbd["250911-0802"][methods[i]]["slopes"])
    temp_coeffs3 = np.array(slope_vbd["250911-1506"][methods[i]]["slopes"])    
    all_temp_coeffs = np.concatenate((temp_coeffs1, temp_coeffs2, temp_coeffs3))
    mean = np.mean(all_temp_coeffs)
    std = np.std(all_temp_coeffs)
    ax.hist(all_temp_coeffs, bins = 20, edgecolor = 'black', alpha = 0.7)
    ax.set_xlabel("Temperature Coefficients (mV/°C)")
    ax.set_ylabel("Counts")
    ax.set_xlim(mean - 4, mean + 4)
    ax.set_ylim(0, 240)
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
    temp_coeffs1 = np.array(slope_vbd["251113-2101"][methods[i]]["slopes"])
    #temp_coeffs1 = np.array(slope_vbd["250911-0802"][methods[i]]["slopes"])    
    #temp_coeffs1 = np.array(slope_vbd["250911-1506"][methods[i]]["slopes"])
    #all_temp_coeffs = np.concatenate((temp_coeffs1, temp_coeffs2))
    mean = np.mean(temp_coeffs1)
    std = np.std(temp_coeffs1)
    ax.hist(temp_coeffs1, bins = 20, edgecolor = 'black', alpha = 0.7)
    ax.set_xlabel("Temperature Coefficients (mV/°C)")
    ax.set_ylabel("Counts")
    ax.set_xlim(34, 44)
    #ax.set_xlim(mean - 4, mean + 4)
    ax.set_ylim(0, 110)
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



"""
n = 4

x1_data = np.array(slope_vbd["251113-2101"][methods[n]]["vbd_25"])
y1_data = np.array(slope_vbd["251113-2101"][methods[n]]["slopes"])

x2_data = np.array(slope_vbd["250911-0802"][methods[n]]["vbd_25"])
y2_data = np.array(slope_vbd["250911-0802"][methods[n]]["slopes"])

x3_data = np.array(slope_vbd["250911-1506"][methods[n]]["vbd_25"])
y3_data = np.array(slope_vbd["250911-1506"][methods[n]]["slopes"])


fullx_data = np.concatenate((x1_data, x2_data, x3_data))
fully_data = np.concatenate((y1_data, y2_data, y3_data))

coeffs2, cov2 = np.polyfit(fullx_data, fully_data, 1, cov = True)
slope = coeffs2[0]
intercept = coeffs2[1]
slope_err = np.sqrt(cov2[0, 0])

x_fit = np.linspace(min(fullx_data), max(fullx_data), 100)
y_fit = slope * x_fit + intercept
print(f"Slope: {slope:.5f} ± {slope_err:.5f}")
print(f"Intercept: {intercept:.5f}")


plt.scatter(x1_data, y1_data, color= 'blue', s=60, alpha=0.7, edgecolors='k', zorder=3, label = "251113-2101")
plt.scatter(x2_data, y2_data, color = 'green', s = 60, alpha = 0.7, edgecolor = 'k', zorder = 3, label = "250911-0802")
plt.scatter(x3_data, y3_data, color = 'red', s = 60, alpha = 0.7, edgecolor = 'k', zorder = 3, label = '250911-1506')
plt.plot(x_fit, y_fit, color = 'red', label=f"y = {slope:.4f}x + {intercept:.4f}")
plt.xlabel("Breakdown Voltage (V) @ 25°C", fontsize=10)
plt.ylabel("Temp. Coefficient (mV/°C)", fontsize=10)
plt.title("Parabolic", weight = "bold")
plt.grid(True, linestyle='--', alpha=0.6)
plt.tick_params(axis='both', which='major', labelsize=10)

#ax.set_xlabel("Breakdown Voltage (V) @ 25°C", fontsize=10)
#plt.set_ylabel("Temp. Coefficient (mV/°C)", fontsize=10)
#ax.set_xlim(np.min(x_data) - 0.05, np.max(x_data) + 0.05)
#ax.set_ylim(36,40)

plt.legend(loc='upper left', bbox_to_anchor=(1.01, 1.0), fontsize=8)
plt.tight_layout()
plt.show()
"""

set_plot_style()

fig = plt.figure(figsize=(16, 9))
gs = gridspec.GridSpec(2, 3, figure=fig)

ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])
ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0])
ax5 = fig.add_subplot(gs[1, 1])
ax6 = fig.add_subplot(gs[1, 2])

all_axes = [ax1, ax2, ax3, ax4, ax5, ax6]


for ax in all_axes:
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=8))

# fig.tight_layout()
# plt.show()

# axes = [ax1, ax2, ax3, ax4, ax5]
for i, method in enumerate(methods):

    ax = all_axes[i]

    # x_data = []
    # y_data = []

    # for sipmindex, slope in zip(slope_vbd[method]["sipm"], slope_vbd[method]["slopes"]):
    #     if 16.0 in history_key[sipmindex]["nominal_temps"]:
    #         idx = history_key[sipmindex]["nominal_temps"].index(16.0)
    #         vbd = history_key[sipmindex][method][idx]
    #         if vbd is not None and np.isfinite(vbd):
    #             x_data.append(vbd)
    #             y_data.append(slope)

    # x_data = np.array(x_data)

    # y_data = np.array(y_data)
    x1_data = np.array(slope_vbd["251113-2101"][method]["vbd_16"])
    y1_data = np.array(slope_vbd["251113-2101"][method]["slopes"])

    x2_data = np.array(slope_vbd["250911-0802"][method]["vbd_16"])
    y2_data = np.array(slope_vbd["250911-0802"][method]["slopes"])

    x3_data = np.array(slope_vbd["250911-1506"][method]["vbd_16"])
    y3_data = np.array(slope_vbd["250911-1506"][method]["slopes"])

    linear_coeffs, cov = np.polyfit(np.concatenate((x1_data, x2_data, x3_data)), np.concatenate((y1_data, y2_data, y3_data)), 1, cov=True)
    slope = linear_coeffs[0]
    intercept = linear_coeffs[1]
    slope_err = np.sqrt(cov[0, 0])

    linear_fit_y = slope * voltage + intercept
    ax.scatter(x2_data, y2_data, color = 'red', s=20, alpha = 0.7, edgecolor = 'black', zorder = 3, label = tray_IDs[1] if i == 0 else None)
    ax.scatter(x3_data, y3_data, color = 'blue', s=20, alpha = 0.7, edgecolor = 'black', zorder = 3, label = tray_IDs[2] if i == 0 else None)
    ax.scatter(x1_data, y1_data, color= 'green', s=20, alpha=0.7, edgecolors='black', zorder=3, label = tray_IDs[0] if i == 0 else None)
    ax.plot(voltage, linear_fit_y, color = 'black', linestyle = '--', linewidth = 2, 
            label = f"Overall fit: {slope:.4f}x + {intercept:.4f}")
    ax.set_title(method)
    ax.grid(True, linestyle='--', alpha=0.6)
    #ax.tick_params(axis='both', which='major', labelsize=10)
    # ax.set_xlabel("Breakdown Voltage (V) @ 25°C")
    # ax.set_ylabel("Temp. Coefficient (mV/°C)")
    print(f"{method}: Slope = {slope:.4f} ± {slope_err:.5f}, Intercept = {intercept:.4f}")
    ax.legend(loc = 'lower right')
    # ax.set_xlabel("IV Breakdown Voltage (V) @ 25°C", fontsize=14)
    # ax.set_ylabel("Temp. Coefficient [mV/°C]", fontsize=14)
    #ax.set_xlim(np.min(x_data) - 0.05, np.max(x_data) + 0.05)
   #ax.set_ylim(36,40)
    leg = ax.legend(loc='lower right')
    for col in leg._legend_handle_box.get_children():
        col.align = "right"




# SPS Scatterplot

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
        slope = coeffs[0] * 1000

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
ax6.scatter(results[tray_IDs[0]]["VBD_nominal"], results[tray_IDs[0]]["temp_coef"], color='green', s = 20, edgecolor = 'black') #, label=tray_IDs[0])
ax6.scatter(results[tray_IDs[1]]["VBD_nominal"], results[tray_IDs[1]]["temp_coef"], color='red', s = 20,  edgecolor = 'black') #, label=tray_IDs[1])
ax6.scatter(results[tray_IDs[2]]["VBD_nominal"], results[tray_IDs[2]]["temp_coef"], color='blue', s = 20,  edgecolor = 'black') #, label=tray_IDs[2])
equation_label = f"Overall fit = {slope2:.4f}x + {intercept2:.4f}"
ax6.plot(x_fit, y_fit, color = 'black', linestyle = '--', linewidth = 2, label = equation_label) # label=equation_label)

# ax6.set_xlabel("SPS Breakdown Voltage [V] at 25°C", fontsize = 12)
# ax6.set_ylabel("Temperature Coefficient [mV/°C]", fontsize = 12)
ax6.set_title("SPS", weight = 'bold')
ax6.tick_params(axis = 'both', which = 'major', labelsize = 12)
ax6.grid(True, linestyle='--', alpha=0.6)
ax6.legend(loc = 'lower right')
fig.tight_layout()

for ax in all_axes[:5]:
    ax.set_ylim(33, 43)

print(f"SPS: Slope = {slope2:.4f} ± {slope2_err:.4f}, Intercept = {intercept2:.4f}")
plt.show()





# plt.tight_layout()
# plt.show()




    



    
