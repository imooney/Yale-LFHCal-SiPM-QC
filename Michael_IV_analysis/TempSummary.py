import matplotlib.pyplot as plt
import numpy as np
import os
from scipy.optimize import curve_fit
from scipy.optimize import brentq
from scipy.signal import savgol_filter
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FormatStrFormatter
import glob

"""
def temp_sipm(filepath):

    with open (filepath, 'r') as f:
        lines = f.readlines()
       
        temp_lines = lines[18:20]
        #temp_lines = lines[14:17]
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
def InvDer(vol, cur, RD, file):
    try: 
        if np.any(cur <= 0):
            print("\nFAILED Inverse Derivative")

            print(f"File: {file}")

            print("Current contains zero or negative values.")

            return None
        
        ln_current = np.log(cur)
        dln_dV = np.gradient(ln_current, vol)
        Invdln_dV = 1 / dln_dV

        # Boundaries for the fit
        lower_boundary = RD + 0.05
        upper_boundary = vol.max()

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
        print(f"File: {file}")  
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
        range = 0.15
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
def Tangent(vol, cur, RD, file): 
    try: 
        if np.any (cur <= 0):
            print("\nFAILED Tangent Method")
            print(f"File: {file}")
            print("Current contains zero or negative values.")
            return None
        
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

def Parabolic(vol, cur, RD, file):
    try: 
        if np.any (cur <= 0):
            print("\nFAILED Parabolic Method")
            print(f"File: {file}")
            print("Current contains zero or negative values.")
            return None
        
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
"""

def temp_sipm(filepath):

    with open (filepath, 'r') as f:
        lines = f.readlines()
       
        temp_lines = lines[18:20] #:20] #[20] #18 is 4
        print(temp_lines)
        #temp_lines = lines[14:17]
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
        # print(f"Error in calculating Relative Derivative forSiPM: {SiPM_file_map[SiPM]}")
        # print(f"Error: {e}")
        return None
    
# Determines the breakdown voltage using the inverse derivative method
def InvDer(vol, cur, RD, file):
    try: 
        ln_current = np.log(cur)
        dln_dV = np.gradient(ln_current, vol)
        Invdln_dV = 1 / dln_dV

        # Boundaries for the fit
        lower_boundary = RD + 0.10
        upper_boundary = vol.max()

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
        # print(f"Error in calculating Inverse Derivative for SiPM: {SiPM_file_map[SiPM]}")
        # print(f"Error: {e}")    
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
        range = 0.15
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
        # print(f"Error in calculating Second Derivative for SiPM: {SiPM_file_map[SiPM]}")
        # print(f"Error: {e}")
        return None

# Determines the breakdown voltage using the tangent method
def Tangent(vol, cur, RD, file): 

    try: 
        ln_current = np.log(cur)
        # Creates a fit window for the linear line fit to the left of the breakdown voltage
        left_window = (vol >= vol.min()) & (vol <= RD - 0.60)

        # Performs a linear fit for the baseline using the left_window
        m_baseline, b_baseline = np.polyfit(vol[left_window], ln_current[left_window], 1)

        # Creates a fit window for the linear line at the inflection point 
        inflection_window = (vol >= RD - 0.15) & (vol <= RD + 0.15)

        # Uses the inflection window to perform a linear fit to the inflection point
        m_inflection, b_inflection = np.polyfit(vol[inflection_window], ln_current[inflection_window], 1)

        # The breakdown is taken as the intersection of the two lines
        VBD = (b_baseline - b_inflection) / (m_inflection - m_baseline)
        return VBD

    except Exception as e:
        # print(f"Error in calculating Tangent method for SiPM: {SiPM_file_map[SiPM]}")
        # print(f"Error: {e}")
        return None
    
"""
def Parabolic(vol, cur, RD):
    try:
        ln_current = np.log(cur)
        # Uses a boolean loop to create a window for the baseline fit
        left_mask = (vol >= vol.min()) & (vol <= RD - 0.6)
        voltage_left = vol[left_mask]
        current_left = ln_current[left_mask]

        # Calculates the slope and intercept for the baseline fit line
        m_baseline, b_baseline = np.polyfit(voltage_left, current_left, 1)

        # Adds more data points to brentq can give random values 
        vol_fine = np.linspace(vol.min(), vol.max(), 300)
        interp_funct = interp1d(vol, cur, kind = 'cubic')
        cur_fine = interp_funct(vol_fine)

        # Shifts voltage to make fitting more stable
        v_shifted = vol_fine - RD

        # Window for the Parabolic fit
        para_mask = (v_shifted >= 0.05) & (v_shifted <= v_shifted.max())

        # Determining the parabolic fit
        a, b, c = np.polyfit(v_shifted[para_mask], cur_fine[para_mask], 2)

        def objective(v):
            # vs is the shifted voltage
            vs = v - RD
            parabolic_val = a * vs ** 2 + b * vs+ c # Evaluates the parabolic equation at vs
            baseline_val = np.exp(m_baseline*v + b_baseline) # Evaluates the baseline at vs
            
            # brentq will use parabolic_val - baseline_val to find the intersection of the two functions
            # Notably, when parabolic - baseline = 0 lies the intersection or VBD given by the parabolic method
            return parabolic_val - baseline_val
            
        # Find intersection using brentq
        try:
            f_start = objective(vol_fine.min())
            f_end = objective(vol_fine.max())

            if f_start * f_end > 0:
                return None
        
        except Exception as e:
            # print(f"Error in brentq for SiPM: {SiPM_file_map[SiPM]}")
            print(f"Error: {e}")
            return None
        
        # brentq uses the objective function to find the intersection point
        # This is the breakdown voltage extrapolated by the parabolic method 
        VBD = brentq(objective, vol_fine.min(), vol_fine.max(), xtol = 1e-6)
        return VBD

    except Exception as e:
        #print(f"Error in calculating Parabolic method for SiPM: {SiPM_file_map[SiPM]}")
        print(f"Error: {e}")
        return None
"""


def Parabolic(vol, cur, RD, file):
    try: 
        ln_current = np.log(cur)

        # Uses a boolean loop to create a window for the baseline fit
        left_mask = (vol >= vol.min()) & (vol <= RD - 0.60)
        voltage_left = vol[left_mask]
        current_left = ln_current[left_mask]

        # Calculates the slope and intercept for the baseline fit line
        m_baseline, b_baseline = np.polyfit(voltage_left, current_left, 1)

        # Shifts voltage to make fitting more stable
        v_shifted = vol - RD

        # Window for the Parabolic fit
        para_mask = (v_shifted >= 0.20) & (v_shifted <= v_shifted.max())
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
                    print(f"Error in brentq for SiPM: {SiPM_file_map[SiPM]}")
                    print(f"Error: {e}")
                    return None

        VBD = brentq(objective, vol.min(), vol.max(), xtol = 1e-6)
        return VBD
        
    except Exception as e:
        # print(f"Error in calculating Parabolic method for SiPM: {SiPM_file_map[SiPM]}")
        # print(f"Error: {e}")
        return None


# ==============================================
# This code writes summary files for each method
# ==============================================

test_temps = [16.0, 17.5, 19.0, 20.5, 22.0]
#tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101'
#tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-0802'
tray_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506'
tray_ID = os.path.basename(tray_folder)
print("Tray ID:", tray_ID)

temp_study_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study'
temp_study_summaries = os.path.join(temp_study_folder, 'summaries')
plots_folder = os.path.join(temp_study_folder, 'plots')
plots_tray_folder = os.path.join(plots_folder, tray_ID)
plots_VBDtemp_folder = os.path.join(plots_tray_folder, "VBD Vs. Temp")
os.makedirs(plots_VBDtemp_folder, exist_ok = True)

temp_folders = [f for f in os.listdir(tray_folder) if os.path.isdir(os.path.join(tray_folder, f))]
temp_folders = sorted(temp_folders, key=lambda folder: float(folder.replace("C", "")))
print(temp_folders)

history_key = {}

for temp_folder in temp_folders:
    temp_folder_path = os.path.join(tray_folder, temp_folder)
    text_folder = os.path.join(temp_folder_path, "parsed_txt")
    files = glob.glob(os.path.join(text_folder, "*.txt"))

    folder_temp = float(temp_folder.replace("C", ""))
    run_index = test_temps.index(folder_temp)
    print(f"Processing files in {temp_folder}")

    for file in files:
        temp, sipmindex = temp_sipm(file)
        voltage, current = detIV(file)

        VBD_RD = RelDer(voltage, current)
        VBD_Inv = InvDer(voltage, current, VBD_RD, file)
        VBD_Sec = SecDer(voltage, current)
        VBD_Tangent = Tangent(voltage, current, VBD_RD, file)
        VBD_Parabolic = Parabolic(voltage, current, VBD_RD, file)

            # If the sipm entry doesn't exist create in map
        if sipmindex not in history_key:
            history_key[sipmindex] = {"temps": [None] * len(test_temps), 
                                        "Relative Derivative": [None] * len(test_temps), 
                                        "Inverse Derivative": [None] * len(test_temps), 
                                        "Second Derivative": [None] * len(test_temps),
                                        "Tangent": [None] * len(test_temps), 
                                        "Parabolic": [None] * len(test_temps)}

        # Store the temperature and VBD for the sipm
        history_key[sipmindex]["temps"][run_index] = temp
        history_key[sipmindex]["Relative Derivative"][run_index] = VBD_RD
        history_key[sipmindex]["Inverse Derivative"][run_index] = VBD_Inv
        history_key[sipmindex]["Second Derivative"][run_index] = VBD_Sec
        history_key[sipmindex]["Tangent"][run_index] = VBD_Tangent
        history_key[sipmindex]["Parabolic"][run_index] = VBD_Parabolic

methods = ["Relative Derivative", "Inverse Derivative", "Second Derivative", "Tangent", "Parabolic"]

temperature_stats = {}
# Loops over all the sipms
for sipmindex, data in history_key.items():
    temperature_stats[sipmindex] = {}

    # 
    temps = np.array([np.nan if t is None else t for t in data["temps"]], dtype=float)

    # Loops over the 5 methods
    for method in methods:

        VBD = np.array([np.nan if v is None else v for v in data[method]], dtype=float)

        # Removes invalid VBD values and runs that have no data
        valid = np.isfinite(VBD) & np.isfinite(temps)
        temps_fit = temps[valid]
        VBD_fit = VBD[valid]

        # Proceeds with the fitting only if there are 4 or more valid values
        if len(np.unique(VBD_fit)) >= 4:

            coeffs, cov = np.polyfit(temps_fit, VBD_fit, 1, cov = True)

            slope = coeffs[0]
            intercept = coeffs[1]

            slope_error = np.sqrt(cov[0, 0])

        else:
            continue 

        # Determine the breakdown voltage at 25°C
        VBD_25C = slope * 25 + intercept

        temperature_stats[sipmindex][method] = {
            "slope": slope, 
            "intercept": intercept,
            "slope_error": slope_error,
            "VBD_25C": VBD_25C
        }

# Writing the summary files for each method
summaries_folder = os.path.join(temp_study_summaries, tray_ID)
os.makedirs(summaries_folder, exist_ok = True)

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

for method_file, method_name in method_files.items():
    with open(method_file, 'w') as f:
        print(f"Writing {method_name} results for {tray_ID}")

        # Title
        f.write(f"=== Temperature Results for {method_name} Method ===")

        # Header
        f.write("\n[Header]\n")
        f.write(f"Tray ID: {tray_ID}\n")

        # Results
        f.write(f"\n[Breakdown Voltage (V) vs Temperature (°C)]\n")

        for sipmindex, data in sorted(history_key.items(), key = lambda x: int(x[0])):
            f.write(f"\nSiPM Index: {sipmindex}\n")

            # Write one row for each expected temperature run
            for j, expected_temp in enumerate(test_temps):

                temp = data["temps"][j]
                vbd = data[method_name][j]

                # Write "No data" if the measurement is missing or invalid
                if temp is None or vbd is None or not np.isfinite(vbd):
                    f.write(f"{expected_temp:<8.2f}{'No data':<12}\n")

                else:
                    f.write(f"{temp:<8.2f}{vbd:<12.4f}\n")

            # Write the temperature fit results
            temp_fit = temperature_stats.get(sipmindex, {}).get(method_name)

            if temp_fit is not None:
                f.write(f"{25.00:<8.2f}{temp_fit['VBD_25C']:<12.4f}\n")
                f.write(
                    f"VBD = {temp_fit['slope']:.4f} * T + "
                    f"{temp_fit['intercept']:.4f} ± "
                    f"{temp_fit['slope_error']:.4f}\n"
                )

            else:
                f.write("No temperature fit available\n")

    print(f"Processed {method_name} for {tray_ID}")






