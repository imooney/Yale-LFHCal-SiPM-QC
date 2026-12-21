import numpy as np
import os
from scipy.optimize import curve_fit
import glob
from scipy.optimize import brentq
from scipy.signal import savgol_filter
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d



# This code will determine the breakdwon voltage of one tray 
# Currently computes the breakdown voltage using the relative derivative, inverse derivative, and second derivative approachs

# Determines the SiPM and tray ID
def getTraySiPMnum(filepath):    
    filename = os.path.basename(filepath)
    chunks = filename.split('_')
    
    row = int(chunks[2])
    column = int(chunks[3]) # If the filename ends in .txt, split off the extension
    totcolumns = 20
    
    # Determines the tray_ID and SiPM number
    tray_num = chunks[1]
    SiPM_num = (row * totcolumns) + column
    return tray_num, SiPM_num

# Outputs the current and voltage within that file as an array
def detIV(file):
    voltage_list = []
    current_list = []
    # Read the file
    
    textfile = file
    with open(textfile, "r") as f:
        lines = f.readlines()

    # Example
    #num        SMU Voltage (V)   Voltage (V)     Current (A)
    #-----------------------------------------------------
    #0              37.804497     37.803391     0.000000365
    #1              37.824498     37.823380     0.000000324
    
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
    voltage_array = np.array(voltage_list)[5:]
    current_array = np.array(current_list)[5:]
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
        # Creates a fit window for the linear line fit to the left of the breakdown voltage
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


"""
def Parabolic(vol, cur, RD):
    try:
        ln_current = np.log(cur)
        # Uses a boolean loop to create a window for the baseline fit
        left_mask = (vol >= RD - 1) & (vol <= RD - 0.65)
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
        para_mask = (v_shifted >= 0.05) & (v_shifted <= 0.8)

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




# Normal 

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
                    return None

        VBD = brentq(objective, vol.min(), vol.max(), xtol = 1e-6)
        return VBD
        
    except Exception as e:
        return None




"""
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
        para_mask = (v_shifted >= 0.40) & (v_shifted <= v_shifted.max())

        # Fits parabola only to original raw IV points
        a, b, c = np.polyfit(v_shifted[para_mask], cur[para_mask], 2)

        # Determining the intersection by equating the parabola and line, subtracting and using the quadratic formula
        B = b - m_baseline
        C = c - (m_baseline * RD + b_baseline)

        discriminant = B**2 - 4 * a * C

        # Discard any negative discretes/imaginary numbers
        if discriminant < 0:
            intersection = []

        else:
            roots = [
                (-B + np.sqrt(discriminant)) / (2 * a),
                (-B - np.sqrt(discriminant)) / (2 * a)
            ]

        intersections = [v + RD for v in roots]
        print(intersections)
        VBD = intersections[0]
        return VBD
    
    except Exception as e:
        None
"""

# Folder containing the tray


folder_with_tray = '/Users/mekail/Documents/Wright Lab/Main Code/production2/robot_production/260115-1001'
parsed_txt_folder = os.path.join(folder_with_tray, "parsed_txt")
text_files = glob.glob(os.path.join(parsed_txt_folder, "*_parsed.txt"))

# Create an empty map so loop can order SiPM's numerically (0 - 459)
SiPM_file_map = {}

for txt_file in text_files: 
    tray_num, SiPM_num = getTraySiPMnum(txt_file)

    # Store numbers in the map
    SiPM_file_map[SiPM_num] = txt_file

# For SiPM_num in range(len(SiPM_file_map)) loop
# Creates empty arrays to append values
VBD_RD_list = []
VBD_Inv_list = []
VBD_2nd_list = []
VBD_Tangent_list = []
VBD_Parabolic_list = []
SiPM_num_list = []

for SiPM_num in range(len(SiPM_file_map)):
    
    if SiPM_num in SiPM_file_map:
        # Retrieves the correct file path for the specific SiPM
        file_path = SiPM_file_map[SiPM_num]
        #print(file_path)

        # Extracts data from the file path 
        voltage, current = detIV(file_path)

        # Determines the breakdown voltage using the relative derivative method 
        VBD_RD = RelDer(voltage, current)
        print(f"SiPM Number: {SiPM_num}")

        # Determines the breakdown voltage using the inverse derivative method 
        VBD_Inv = InvDer(voltage, current, VBD_RD)

        # Determines the breakdown voltage using the 2nd derivative method
        VBD_2nd = SecDer(voltage, current)

        # Determines the breakdown voltage using the tangent method
        VBD_Tangent = Tangent(voltage, current, VBD_RD)

        # Determines the breakdown voltage using the parabolic method
        VBD_Parabolic = Parabolic(voltage, current, VBD_RD)

        # If ANY method failed, skip this SiPM
        if any(vbd is None for vbd in [VBD_RD, VBD_Inv, VBD_2nd, VBD_Tangent, VBD_Parabolic]):
            print(f"Skipping SiPM {SiPM_num}: One or more methods failed")
            continue
        
        # Appends our values to their respective arrays for every SiPM
        VBD_RD_list.append(float(VBD_RD))
        VBD_Inv_list.append(float(VBD_Inv))
        VBD_2nd_list.append(float(VBD_2nd))
        VBD_Tangent_list.append(float(VBD_Tangent))
        VBD_Parabolic_list.append(float(VBD_Parabolic))
        SiPM_num_list.append(SiPM_num)
        
        # print(f"Breakdown voltage using the relative derivative is: {VBD_RD:.6}")
        # print(f"Breakdown voltage using the inverse derivative is: {VBD_Inv:.6}")
        # print(f"Breakdown voltage using the second derivative is: {VBD_2nd:.6}")
        # print(f"Breakdown voltage using the tangent method is: {VBD_Tangent:.6}")
        # print(f"Breakdown voltage using the parabolic method is: {VBD_Parabolic:.6}")
        print()
    else:
        print(f"Warning: Channel {SiPM_num} is missing from the folder!")
        continue

# Turn the previous lists into arrays that we can use
SiPM_num_array = np.array(SiPM_num_list)
VBD_RD_array = np.array(VBD_RD_list)
VBD_Inv_array = np.array(VBD_Inv_list)
VBD_2nd_array = np.array(VBD_2nd_list)
VBD_Tangent_array = np.array(VBD_Tangent_list)
VBD_Parabolic_array = np.array(VBD_Parabolic_list)



#plt.hist(VBD_Tangent_array, bins = 20)
plt.hist(VBD_Parabolic_array, bins = 20)
plt.show()

# plt.scatter(SiPM_num_array, VBD_RD_array, color = 'blue', label = 'Relative derivative')
# plt.scatter(SiPM_num_array, VBD_Inv_array, color = 'orange', label = 'Inverse derivative')
# plt.scatter(SiPM_num_array, VBD_2nd_array, color = 'green', label = 'Second Derivative')
# plt.scatter(SiPM_num_array, VBD_Tangent_array, color = 'red', label = 'Tangent')
# plt.scatter(SiPM_num_array, VBD_Parabolic_array, color = 'purple', label = 'Parabolic')
# plt.xlabel('SiPM index')
# plt.ylabel('Breakdown Voltage (V)')
# plt.grid(True, linestyle='--', alpha=0.6)
# plt.legend(loc='upper left', bbox_to_anchor=(1.02, 1), fontsize=12)
# plt.tight_layout()
# plt.show()

