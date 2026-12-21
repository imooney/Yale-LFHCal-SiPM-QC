
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.gridspec as gridspec
import os
import glob
from scipy.optimize import brentq
from scipy.signal import savgol_filter
from scipy.optimize import curve_fit
from scipy.interpolate import interp1d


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


# -------------------------------------------------------------------------
# This code generates plots of the five methods in one window for each SiPM
# -------------------------------------------------------------------------

# Outputs the current and voltage within that file as an array
def detIV(file):
    voltage_list = []
    current_list = []

    # Reads the file
    textfile = file
    with open(textfile, "r") as f:
        lines = f.readlines()
    
    # Current and voltage are aligned in this way
    # So identify the lines with only 4 entries
    for line in lines: 
        parts = line.split()

        if len(parts) == 4:
            try: 
                index = float(parts[0]) # Number
                smu_v = float(parts[1]) # SMU voltage
                dmm_v = float(parts[2]) # DMM voltage
                c = float(parts[3]) # Current 
                voltage_list.append(dmm_v)
                current_list.append(c)
            except ValueError:
                continue
                
    # Current and voltage are appended to arrays 
    voltage_array = np.array(voltage_list[6:]) # 6: removes the weird behavior that happens at the start of the run
    current_array = np.array(current_list[6:]) * 1E6 # Converts to millivolts

    return voltage_array, current_array

def temperature(filepath):

    with open (filepath, 'r') as f:
        lines = f.readlines()

        
        temp_lines = lines[18:20]
        
        temp_array = []
        for line in temp_lines:
            parts2 = line.split()
            temps = float(parts2[2])
            temp_array.append(temps)
        
        temp_array = np.array(temp_array)
        avg_temp = np.mean(temp_array)
    return avg_temp

def getSiPM(filepath):
    filename = os.path.basename(filepath)
    chunks = filename.split('_')

    row = int(chunks[2])
    column = int(chunks[3]) # If the filename ends in .txt, split off the extension
    totcolumns = 20

    # SiPM index 0-459
    SiPM_num = (row * totcolumns) + column
    return SiPM_num, row, column

third_derivative_file = file = "/Users/mekail/Library/Mobile Documents/com~apple~CloudDocs/Documents/Wright Lab/Main Code/production2/IV_DMM_3rdder_251113-2101_0_3_tcorr_data.txt"


# Plots all the methods on one window 
#file = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/251113-2101/22C/parsed_txt/IV_251113-2101-22C_10_18_parsed.txt'
file = '/Users/mekail/Documents/Wright Lab/Main Code/Temperature4/16C/parsed_txt/IV_251113-2101-16C_0_3_parsed.txt'
#file = '/Users/mekail/Documents/Wright Lab/Main Code/production2/robot_production/250821-1305/parsed_txt/IV_250821-1305_0_0_parsed.txt'

#plt.savefig('your_graph_file.png', bbox_inches='tight', pad_inches=0.05, dpi=300)

fig = plt.figure(figsize=(14, 8))
gs = gridspec.GridSpec(2, 3, figure=fig)

ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])
ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0])
ax5 = fig.add_subplot(gs[1, 1])
ax6 = fig.add_subplot(gs[1, 2])

# ax1 = fig.add_subplot(gs[0, 0])
# ax2 = fig.add_subplot(gs[0, 1])
# ax3 = fig.add_subplot(gs[1, 0])
# ax4 = fig.add_subplot(gs[1, 1])
# ax5 = fig.add_subplot(gs[2, 0])
# ax6 = fig.add_subplot(gs[2, 1])

axes = [ax1, ax2, ax3, ax4, ax5, ax6]


# Plot the relative derivative
voltage, current = detIV(file)

# Plot the raw IV Curve
ax = axes[0]
ax.plot(voltage, current, color = 'blue', label = 'Raw data')
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$")
ax.set_ylabel(r"Current ($I$) [$\mu$A]")
ax.set_title("Raw IV Curve")

# Calculate the first derivative of the natural log
# Use Savgol filter to smooth the data
dln_dV = np.gradient(np.log(current), voltage)

# A gaussian is fit to the peak of the derivative
def gaussian(x, amplitude, mean, sigma):
    return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

# Use the maximum value of the arrays as a reference point for the Gaussian fit
peak_index = np.argmax(dln_dV)
peak_voltage = voltage[peak_index]

# Define a range around the peak for the Gaussian fit
range = 0.10
lower = peak_voltage - range
upper = peak_voltage + range

# Cuts the data using a boolean mask to only include the data within the defined range
mask = (voltage >= lower) & (voltage <= upper)
vol_cut    = voltage[mask]
dln_dV_cut = dln_dV[mask]

# Fits a Gaussian to the fit window
p0 = [max(dln_dV_cut), peak_voltage, range]
popt, _ = curve_fit(gaussian, vol_cut, dln_dV_cut, p0=p0)

# The mean of the fitted Gaussian is taken as the breakdown voltage
VBD = popt[1]

# Generate more points to plot a continuous Gaussian fit
gaussian_fitx = np.linspace(vol_cut.min(), vol_cut.max(), 100)
gaussian_fity = gaussian(gaussian_fitx, *popt)

ax = axes[1]

# Raw data
ax.plot(voltage, dln_dV, color = 'blue', label = 'Raw Data')
ax.plot(gaussian_fitx, gaussian_fity, color = 'green', label = "Gaussian fit", linestyle = 'dashed')
ax.scatter(vol_cut, dln_dV_cut, color = 'crimson', s = 20, label = 'Fit window')
ax.axvline(VBD, color =  'black', linestyle = '--', alpha = 0.8, label = 'Breakdown voltage')
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$")
ax.set_ylabel(r'$d\ln(I)/dV$ [au]') # fontsize = 16)
#ax.set_xlim(voltage.min() - 2, voltage.max() + 0.5)
#ax.tick_params(axis = 'both', which = 'major', labelsize = 14)
ax.set_title("Relative Derivative")
# ax.text(
#     0.05, 0.9,
#     "Relative Derivative",
#     fontsize = 12,
#     transform = ax.transAxes, font = "Helvetica"
# )
# ax.text(0.85, 0.75, "(a.)", fontsize = 16, transform = ax.transAxes, font = "Helvetica")
#ax.grid(True, linestyle = '--', alpha = 0.6)
#ax.legend(loc = 'upper left', fontsize = 9)
#plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/RelativedDerivative.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)


# Plot the Inverse Derivative Method
voltage, current = detIV(file)

# Compute the reciporical of the first derivative
dln_dV = np.gradient(np.log(current), voltage)
Invdln_dV= 1 / np.gradient(np.log(current), voltage)
#Invdln_dV = savgol_filter(Invdln_dV, window_length = 11, polyorder = 3)

# Use relative derivative as reference point
peak_index = np.argmax(dln_dV)
peak_voltage = voltage[peak_index]

# Boundaries for the fit
lower_boundary = peak_voltage + 0.10
upper_boundary = voltage.max()

# Cut out only the data in the fit window
mask         = (voltage >= lower_boundary) & (voltage <= upper_boundary)
v_fit        = voltage[mask]
fit_line  = Invdln_dV[mask]

# Fit a straight line to the rising region
slope, intercept = np.polyfit(v_fit, fit_line, 1)

# Breakdown voltage is where the line crosses y = 0
VBD = - intercept / slope

# Generate points to plot the fitted line
fit_line_x = np.linspace(VBD -0.2, upper_boundary, 100)
fit_line_y = slope * fit_line_x + intercept 

ax = axes[2]
ax.plot(voltage, Invdln_dV, color = 'blue', label = 'Raw data')
ax.plot(fit_line_x, fit_line_y, color = 'green', label = 'Linear fit', linestyle = 'dashed')
ax.scatter(v_fit, fit_line, color = 'crimson', s = 20, label = 'Fit window')
ax.scatter(VBD, slope * VBD + intercept, color = 'purple', zorder = 3)
ax.axvline(VBD, color = 'black', linestyle = '--', alpha = 0.8, label = 'Breakdown Voltage')
ax.axhline(0, color = 'gray', linestyle = '-', alpha = 0.5)
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$")
ax.set_ylabel(r'$[d\ln(I)/dV]^{-1}$ [au]') 

ax.set_title('Inverse Derivative') 
# ax.text(
#     0.1, 0.9,
#     "Inverse Derivative",
#     fontsize = 12,
#     transform = ax.transAxes, font = "Helvetica"
# )
# ax.text(0.85, 0.75, "(b.)", fontsize = 16, transform = ax.transAxes, font = "Helvetica")
#ax.grid(True, linestyle = '--', alpha = 0.6)
#ax.tick_params(axis = 'both', which = 'major', labelsize = 14)
#ax.legend(loc = 'upper right', fontsize = 9)
#ax.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/InverseDerivative.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)

# Second Derivative
voltage, current = detIV(file)
ln_current = np.log(current)

# Use Savgol filter to smoothen the noise
dln_dV = savgol_filter(np.gradient(ln_current, voltage), window_length = 11, polyorder = 3)
d2ln_dV = savgol_filter(np.gradient(dln_dV, voltage), window_length = 11, polyorder = 3)

# Fits a gaussian to the peak
def gaussian(x, amplitude, mean, sigma):
    return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

# Uses the maximum value as a initial guess for the 'mean' of the Gaussian
peak_index = np.argmax(d2ln_dV)
peak_voltage = voltage[peak_index]

range = 0.10
lower = peak_voltage - range 
upper = peak_voltage + range

# Boolean mask to restrict voltage values within the window
mask = (voltage >= lower) & (voltage <= upper)
vol_cut    = voltage[mask]
d2ln_dV_cut = d2ln_dV[mask]

# Fit Gaussian to ONLY the data from the window
p0 = [max(d2ln_dV_cut), peak_voltage, range]
popt, _ = curve_fit(gaussian, vol_cut, d2ln_dV_cut, p0=p0)

# Breakdown voltage is just the center of the gaussian
VBD = popt[1]

gaussian_fitx = np.linspace(vol_cut.min(), vol_cut.max(), 100)
gaussian_fity = gaussian(gaussian_fitx, *popt)

ax = axes[3]

ax.plot(voltage, d2ln_dV, color = 'blue', label = 'Raw data')
ax.plot(gaussian_fitx, gaussian_fity, color = 'green', label = 'Gaussian fit', linestyle = 'dashed')
ax.scatter(vol_cut, d2ln_dV_cut, color = 'crimson', s = 20, label = 'Fit window')
ax.axvline(VBD, color = 'black', linestyle = '--', alpha = 0.8, label = "Breakdown Voltage")
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$")
ax.set_ylabel(r'$d^2\ln(I)/dV^2$ [au]')
ax.set_title('Second Derivative')
ax.axhline(0, color = 'gray', linestyle = '-', alpha = 0.5)
# ax.text(
#     0.03, 0.9,
#     "Second Derivative",
#     fontsize = 12,
#     transform = ax.transAxes, font = "Helvetica"
# )
#ax.text(0.85, 0.75, "(c.)", fontsize = 16, transform = ax.transAxes, font = "Helvetica")
#ax.tick_params(axis = 'both', which = 'major', labelsize = 14)
#ax.grid(True, linestyle = '--', alpha = 0.6)
#ax.legend(loc = 'lower left', fontsize = 9)
#ax.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/SecondDerivative.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)

# Tangent Method
voltage, current = detIV(file)
current = current * 1E-6
ln_current = np.log(current)

# Takes the derivative of the natural log of the current to find the inflection point for the tangent line fit
dln_dV = np.gradient(ln_current, voltage)


# Uses the relative derivative as a reference point
peak_index = np.argmax(dln_dV)
peak_voltage = voltage[peak_index]

# Creates a fit window for the linear line fit to the left of the breakdown voltage
left_window = (voltage >= voltage.min()) & (voltage <= peak_voltage - 0.60)

# Performs a linear fit for the baseline using the left_window
m_baseline, b_baseline = np.polyfit(voltage[left_window], ln_current[left_window], 1)

# Creates a fit windowf or the linear line at the inflection point
inflection_window = (voltage >= peak_voltage - 0.15) & (voltage <= peak_voltage + 0.15)

# Uses the inflection window to perform a linear fit to the inflection point
m_inflection, b_inflection = np.polyfit(voltage[inflection_window], ln_current[inflection_window], 1)

# Breakdown voltage is the x-value where the tangent line intersects the baseline
# Set the two lines equal to each other and solve for x
VBD = (b_baseline - b_inflection) / (m_inflection - m_baseline)

ax = axes[4]
ax.plot(voltage, ln_current, color = 'blue', label = 'Raw data')
ax.plot(voltage, m_inflection * voltage + b_inflection, color = 'green', label = 'Linear fits', linestyle = 'dashed')
ax.plot(voltage, m_baseline * voltage + b_baseline, color = 'green', linestyle = 'dashed')
ax.scatter(voltage[inflection_window], m_inflection * voltage[inflection_window] + b_inflection, color = 'crimson', s = 20)
ax.scatter(voltage[left_window], ln_current[left_window], color = 'crimson', s = 20, label = 'Fit windows')
ax.scatter(VBD, m_baseline * VBD + b_baseline, color = 'purple', zorder = 3)
ax.axvline(VBD, color = 'black', alpha = 0.8, linestyle = '--', label = 'Breakdown Voltage')
ax.set_ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$")
ax.set_ylabel(r'$\ln(I)$ [au]')
#ax.tick_params(axis = 'both', which = 'major', labelsize = 14)
ax.set_title('Tangent') # weight = 'bold')
# ax.text(
#     0.05, 0.9,
#     "Tangent",
#     fontsize = 12,
#     transform = ax.transAxes, font = "Helvetica"
# )
# ax.text(0.85, 0.75, "(d.)", fontsize = 16, transform = ax.transAxes, font = "Helvetica")
#ax.legend(loc = 'upper left', fontsize = 9)
#ax.grid(True, linestyle = '--', alpha = 0.6)
#ax.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/TangentMethod.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)


# Parabolic Method
voltage, current = detIV(file)
current = current * 1E-6

ln_current = np.log(current)
dln_dV = np.gradient(ln_current, voltage)

# Uses the relative derivative as a reference point
peak_index = np.argmax(dln_dV)
peak_voltage = voltage[peak_index]

# Uses a boolean loop to create a window for the baseline fit
left_mask = (voltage >= voltage.min()) & (voltage <= peak_voltage - 0.6)
voltage_left = voltage[left_mask]
current_left = ln_current[left_mask]

# Calculates the slope and intercept for the baseline fit line
m_baseline, b_baseline = np.polyfit(voltage_left, current_left, 1)

# Shifts voltage to make fitting more stable
v_shifted = voltage - peak_voltage

# Window for the Parabolic fit
para_mask = (v_shifted >= 0.20) & (v_shifted <= v_shifted.max())

# Fits parabola only to original raw IV points
a, b, c = np.polyfit(v_shifted[para_mask], current[para_mask], 2)

def objective(v):
    # vs is the shifted voltage
    vs = v - peak_voltage
    parabolic_val = a * vs ** 2 + b * vs + c # Evaluates the parabolic equation at vs
    baseline_val = np.exp(m_baseline*v + b_baseline) # Evaluates the baseline at vs
    
    # brentq will use parabolic_val - baseline_val to find the intersection of the two functions
    # Notably, when parabolic - baseline = 0 lies the intersection or VBD given by the parabolic method
    return parabolic_val - baseline_val

# Find intersection using brentq
try:
    f_start = objective(voltage.min())
    f_end = objective(voltage.max())

    # if f_start * f_end > 0:
    #     return None

    VBD = brentq(objective, voltage.min(), voltage.max(), xtol=1e-6)

except ValueError:
    print("Could not find an intersection for the parabolic method.")
    VBD = None

# Creates a smooth voltage array for plotting the fitted parabola
voltage_fine = np.linspace(voltage.min(), voltage.max(), 1000)
v_shifted_fine = voltage_fine - peak_voltage

# Evaluates the fitted parabola over the smooth voltage range
para_current_fine = a * v_shifted_fine**2 + b * v_shifted_fine + c

# Only plot the parabola where the fitted current is positive
valid_para_mask = para_current_fine > 0

# Converts the fitted parabolic current to ln(I) so it can be plotted
# on the same axes as the raw ln(I) data and the linear baseline
ln_para_fine = np.log(para_current_fine[valid_para_mask])

ax = axes[5]

ax.plot(voltage, ln_current, color='blue', label='Raw data')
ax.plot(voltage, m_baseline * voltage + b_baseline, color='green', label='Fit', linestyle='dashed')
ax.plot(voltage_fine[valid_para_mask], ln_para_fine, color='green', linestyle='dashed')
ax.scatter(voltage_left, current_left, color='crimson', s=20, label='Fit window')
ax.scatter(voltage[para_mask], ln_current[para_mask], color='crimson', s=20)
ax.scatter(VBD, m_baseline * VBD + b_baseline, color = 'purple', zorder =3)
# Plots the breakdown voltage at the intersection
if VBD is not None:
    ax.axvline(VBD, color='black', linestyle='--',
                alpha=0.8, label='Breakdown Voltage')

ax.set_ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$") # fontsize = 14)
ax.set_ylabel(r'$\ln(I)$ [au]') # fontsize = 14)
#ax.tick_params(axis = 'both', which = 'major', labelsize = 14)
ax.set_title('Parabolic')
ax.legend(loc='upper left', fontsize=12, prop={"family": "Helvetica", "size": 12})
# ax.text(
#     0.05, 0.9,
#     "Parabolic",
#     fontsize = 12,
#     transform = ax.transAxes, font = "Helvetica"
# )

#ax.text(0.85, 0.75, "(e.)", fontsize = 16, transform = ax.transAxes, font = "Helvetica")
fig.tight_layout()

plt.show()

#ax.legend(loc = 'upper left', fontsize = 10)
#plt.grid(True, linestyle='--', alpha=0.6)
#plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/ParabolicMethod.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)

# plt.show()


# Third Derivative Method
"""
ax = axes[5]

A1, mu1, sig1 = 0.00514567 * 1000, 38.8876, 0.0971812
A2, mu2, sig2 = -0.0046223 * 1000, 39.159, 0.0931753



third_derivative_file = file = "/Users/mekail/Library/Mobile Documents/com~apple~CloudDocs/Documents/Wright Lab/Main Code/production2/IV_DMM_3rdder_251113-2101_0_3_tcorr_data.txt"
with open(third_derivative_file, 'r') as f:
    lines = f.readlines()

    volt_third = []
    dVI3_DV3_ = []
    fit_model_ = []

    for lines in lines:
       
        parts = lines.split()

        if len(parts) == 4:
            try:
                
                voltage = float(parts[1])
                dVI3_DV3 = float(parts[2]) * 1000
                fit_model = float(parts[3]) * 1000


                volt_third.append(voltage)
                dVI3_DV3_.append(dVI3_DV3)
                fit_model_.append(fit_model)

                print(voltage, dVI3_DV3)
            except ValueError:
                continue

def gaussian(x, A, mu, sigma):
    return A * np.exp(-0.5 * ((x - mu) / sigma) ** 2)

fit_half_width = 3 * 0.020  # 0.060 V
volt_third = np.asarray(volt_third, dtype=float)

fit_half_width = 3 * 0.020  # 0.060 V

mask1 = np.abs(volt_third - mu1) <= fit_half_width
mask2 = np.abs(volt_third - mu2) <= fit_half_width

x1 = np.linspace(volt_third[mask1].min(), volt_third[mask1].max(), 7)
x2 = np.linspace(volt_third[mask2].min(), volt_third[mask2].max(), 7)

y1 = gaussian(x1, A1, mu1, sig1)
y2 = gaussian(x2, A2, mu2, sig2)

ax.plot(volt_third, dVI3_DV3_, color="blue", label="Raw data")
ax.plot(x1, y1,  linestyle = '--', color="green", label="Fit", zorder = 5)
ax.plot(x2, y2,  linestyle = '--', color="green", zorder = 5)
ax.scatter(x1, y1, color="crimson", s=40, label="Fit window", facecolor = 'none', zorder = 5)
ax.scatter(x2, y2, color="crimson", s=40, facecolor = 'none',zorder = 5)
ax.axhline(0, color = 'gray', linestyle = '-', alpha = 0.5)
ax.axvline(39.0197, color = 'black', linestyle = '--', alpha = 0.8, label = 'Breakdown voltage')
ax.plot(volt_third, fit_model_, color = 'orange', label = 'Peak fixed model', linestyle = 'dashdot')
ax.set_xlabel(r"$V_{\mathrm{op}}\,[\mathrm{V}]$")
ax.set_ylabel(r"${d^3I}/{dV^3}$ [mA/V$^3$]")

ax.legend(loc = 'lower left', fontsize = 12, prop={"family": "Helvetica", "size": 12})
# Legend for the plotted lines
# line_legend = ax.legend(
#     loc="lower left",
#     prop={"family": "Helvetica", "size": 10}
# )
# ax.add_artist(line_legend)

# Title-only legend box
ax.text(
    0.05, 0.9,
    "Third Derivative",
    fontsize = 12,
    transform = ax.transAxes, font = "Helvetica"
)
ax.text(0.85, 0.75, "(f.)", fontsize = 16, transform = ax.transAxes, font = "Helvetica")

# ax.legend(loc = 'lower left', fontsize = 10, prop={"family": "Helvetica", "size": 10})
# # ax.legend(
# #     [], [],
# #     title="Third Derivative",
# #     loc="upper left",
# #     title_fontsize=12
# # )

fig.tight_layout()

plt.show()
"""
"""
# Input method you want to plot
# RD, Inv, Sec, Tan, Para, Raw
method = "Para"

# Plots Raw IV curve
if method == "Raw":
    voltage, current = detIV(file)

    fig = plt.figure(figsize = (7.5, 5.5))

    ln_current = np.log(current)
    plt.plot(voltage, current, color = 'blue')
    plt.xlabel("Voltage [V]", fontsize = 16)
    plt.ylabel("Current [µA]", fontsize = 16)
    #plt.title("Raw IV Curve", weight = 'bold')
    plt.tick_params(axis = 'both', which = 'major', labelsize = 14)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.show()

# Plots the relative derivative method
if method == "RD":

    fig = plt.figure(figsize = (7.5, 5.5))

    # Plot the relative derivative
    voltage, current = detIV(file)

    # Calculate the first derivative of the natural log
    # Use Savgol filter to smooth the data
    dln_dV = np.gradient(np.log(current), voltage)

    # A gaussian is fit to the peak of the derivative
    def gaussian(x, amplitude, mean, sigma):
        return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

    # Use the maximum value of the arrays as a reference point for the Gaussian fit
    peak_index = np.argmax(dln_dV)
    peak_voltage = voltage[peak_index]

    # Define a range around the peak for the Gaussian fit
    range = 0.10
    lower = peak_voltage - range
    upper = peak_voltage + range

    # Cuts the data using a boolean mask to only include the data within the defined range
    mask = (voltage >= lower) & (voltage <= upper)
    vol_cut    = voltage[mask]
    dln_dV_cut = dln_dV[mask]

    # Fits a Gaussian to the fit window
    p0 = [max(dln_dV_cut), peak_voltage, range]
    popt, _ = curve_fit(gaussian, vol_cut, dln_dV_cut, p0=p0)

    # The mean of the fitted Gaussian is taken as the breakdown voltage
    VBD = popt[1]

    # Generate more points to plot a continuous Gaussian fit
    gaussian_fitx = np.linspace(vol_cut.min(), vol_cut.max(), 100)
    gaussian_fity = gaussian(gaussian_fitx, *popt)

    # Raw data
    plt.plot(voltage, dln_dV, color = 'blue', label = 'Raw Data')
    plt.plot(gaussian_fitx, gaussian_fity, color = 'green', label = "Gaussian fit")
    plt.scatter(vol_cut, dln_dV_cut, color = 'crimson', s = 15, label = 'Fit window')
    plt.axvline(VBD, color =  'black', linestyle = '--', alpha = 0.8, label = 'Breakdown voltage')
    plt.xlabel("Voltage [V]", fontsize = 16)
    plt.ylabel(r'$d\ln(I)/dV$ [au]', fontsize = 16)
    plt.tick_params(axis = 'both', which = 'major', labelsize = 14)
    #plt.title("Relative Derivative Method", weight = 'bold')
    plt.grid(True, linestyle = '--', alpha = 0.6)
    plt.legend()
    plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/RelativedDerivative.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
    plt.show()

# Plots the inverse derivative method
if method == "Inv":

    fig = plt.figure(figsize = (7.5, 5.5))
    # Plot the relative derivative
    voltage, current = detIV(file)

    # Compute the reciporical of the first derivative
    dln_dV = np.gradient(np.log(current), voltage)
    Invdln_dV= 1 / np.gradient(np.log(current), voltage)
    #Invdln_dV = savgol_filter(Invdln_dV, window_length = 11, polyorder = 3)

    # Use relative derivative as reference point
    peak_index = np.argmax(dln_dV)
    peak_voltage = voltage[peak_index]

    # Boundaries for the fit
    lower_boundary = peak_voltage + 0.10
    upper_boundary = voltage.max()

    # Cut out only the data in the fit window
    mask         = (voltage >= lower_boundary) & (voltage <= upper_boundary)
    v_fit        = voltage[mask]
    fit_line  = Invdln_dV[mask]

    # Fit a straight line to the rising region
    slope, intercept = np.polyfit(v_fit, fit_line, 1)

    # Breakdown voltage is where the line crosses y = 0
    VBD = - intercept / slope

    # Generate points to plot the fitted line
    fit_line_x = np.linspace(VBD -0.2, upper_boundary, 100)
    fit_line_y = slope * fit_line_x + intercept 

    plt.plot(voltage, Invdln_dV, color = 'blue', label = 'Raw data')
    plt.plot(fit_line_x, fit_line_y, color = 'green', label = 'Linear fit')
    plt.scatter(v_fit, fit_line, color = 'crimson', s = 15, label = 'Fit window')
    plt.scatter(VBD, slope * VBD + intercept, color = 'purple', zorder = 3)
    plt.axvline(VBD, color = 'black', linestyle = '--', alpha = 0.8, label = 'Breakdown Voltage')
    plt.axhline(0, color = 'gray', linestyle = '-', alpha = 0.5)
    plt.xlabel('Voltage [V]', fontsize = 14)
    plt.ylabel(r'$[d\ln(I)/dV]^{-1}$ [au]', fontsize = 14)

    #plt.title('Inverse Derivative Method', weight = 'bold')
    plt.grid(True, linestyle = '--', alpha = 0.6)
    plt.tick_params(axis = 'both', which = 'major', labelsize = 14)
    plt.legend()
    plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/InverseDerivative.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
    plt.show()

# Plots the second derivative method
if method == "Sec":

    
    voltage, current = detIV(file)
    ln_current = np.log(current)

    # Use Savgol filter to smoothen the noise
    dln_dV = savgol_filter(np.gradient(ln_current, voltage), window_length = 11, polyorder = 3)
    d2ln_dV = savgol_filter(np.gradient(dln_dV, voltage), window_length = 11, polyorder = 3)

    # Fits a gaussian to the peak
    def gaussian(x, amplitude, mean, sigma):
        return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

    # Uses the maximum value as a initial guess for the 'mean' of the Gaussian
    peak_index = np.argmax(d2ln_dV)
    peak_voltage = voltage[peak_index]

    range = 0.10
    lower = peak_voltage - range 
    upper = peak_voltage + range

    # Boolean mask to restrict voltage values within the window
    mask = (voltage >= lower) & (voltage <= upper)
    vol_cut    = voltage[mask]
    d2ln_dV_cut = d2ln_dV[mask]

    # Fit Gaussian to ONLY the data from the window
    p0 = [max(d2ln_dV_cut), peak_voltage, range]
    popt, _ = curve_fit(gaussian, vol_cut, d2ln_dV_cut, p0=p0)

    # Breakdown voltage is just the center of the gaussian
    VBD = popt[1]

    gaussian_fitx = np.linspace(vol_cut.min(), vol_cut.max(), 100)
    gaussian_fity = gaussian(gaussian_fitx, *popt)

    fig = plt.figure(figsize = (7.5, 5.5))

    plt.plot(voltage, d2ln_dV, color = 'blue', label = 'Raw data')
    plt.plot(gaussian_fitx, gaussian_fity, color = 'green', label = 'Gaussian fit')
    plt.scatter(vol_cut, d2ln_dV_cut, color = 'crimson', s = 15, label = 'Fit window')
    plt.axvline(VBD, color = 'black', linestyle = '--', alpha = 0.8, label = "Breakdown Voltage")
    plt.xlabel('Voltage [V]', fontsize = 14)
    plt.ylabel(r'$d^2\ln(I)/dV^2$ [au]', fontsize = 14)
    #plt.title('Second Derivative Method', weight = 'bold')
    plt.tick_params(axis = 'both', which = 'major', labelsize = 14)
    plt.grid(True, linestyle = '--', alpha = 0.6)
    plt.legend()
    plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/SecondDerivative.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
    plt.show()

# Plots the tangent method
if method == "Tan":
    voltage, current = detIV(file)
    current = current * 1E-6
    ln_current = np.log(current)


    # Takes the derivative of the natural log of the current to find the inflection point for the tangent line fit
    dln_dV = np.gradient(ln_current, voltage)


    # Uses the relative derivative as a reference point
    peak_index = np.argmax(dln_dV)
    peak_voltage = voltage[peak_index]

    # Creates a fit window for the linear line fit to the left of the breakdown voltage
    left_window = (voltage >= voltage.min()) & (voltage <= peak_voltage - 0.60)

    # Performs a linear fit for the baseline using the left_window
    m_baseline, b_baseline = np.polyfit(voltage[left_window], ln_current[left_window], 1)

    # Creates a fit windowf or the linear line at the inflection point
    inflection_window = (voltage >= peak_voltage - 0.15) & (voltage <= peak_voltage + 0.15)

    # Uses the inflection window to perform a linear fit to the inflection point
    m_inflection, b_inflection = np.polyfit(voltage[inflection_window], ln_current[inflection_window], 1)

    # Breakdown voltage is the x-value where the tangent line intersects the baseline
    # Set the two lines equal to each other and solve for x
    VBD = (b_baseline - b_inflection) / (m_inflection - m_baseline)

    fig = plt.figure(figsize = (7.5, 5.5))
    plt.plot(voltage, ln_current, color = 'blue', label = 'Raw data')
    plt.plot(voltage, m_inflection * voltage + b_inflection, color = 'green', label = 'Linear fits')
    plt.plot(voltage, m_baseline * voltage + b_baseline, color = 'green')
    plt.scatter(voltage[inflection_window], m_inflection * voltage[inflection_window] + b_inflection, color = 'red', s = 15)
    plt.scatter(voltage[left_window], ln_current[left_window], color = 'crimson', s= 15, label = 'Fit windows')
    plt.scatter(VBD, m_baseline * VBD + b_baseline, color = 'purple', zorder = 3)
    plt.axvline(VBD, color = 'black', alpha = 0.8, linestyle = '--', label = 'Breakdown Voltage')
    plt.ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
    plt.xlabel('Voltage [V]', fontsize = 14)
    plt.ylabel(r'$\ln(I)$ [au]', fontsize = 14)
    plt.tick_params(axis = 'both', which = 'major', labelsize = 14)
    #plt.title('Tangent Method', weight = 'bold')
    plt.legend(loc = 'upper left')
    plt.grid(True, linestyle = '--', alpha = 0.6)
    plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/TangentMethod.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
    plt.show()

if method == "Para":
    voltage, current = detIV(file)
    current = current * 1E-6

    ln_current = np.log(current)
    dln_dV = np.gradient(ln_current, voltage)

    # Uses the relative derivative as a reference point
    peak_index = np.argmax(dln_dV)
    peak_voltage = voltage[peak_index]
    
    # Uses a boolean loop to create a window for the baseline fit
    left_mask = (voltage >= voltage.min()) & (voltage <= peak_voltage - 0.6)
    voltage_left = voltage[left_mask]
    current_left = ln_current[left_mask]

    # Calculates the slope and intercept for the baseline fit line
    m_baseline, b_baseline = np.polyfit(voltage_left, current_left, 1)

    # Shifts voltage to make fitting more stable
    v_shifted = voltage - peak_voltage

    # Window for the Parabolic fit
    para_mask = (v_shifted >= 0.20) & (v_shifted <= v_shifted.max())

    # Fits parabola only to original raw IV points
    a, b, c = np.polyfit(v_shifted[para_mask], current[para_mask], 2)

    def objective(v):
        # vs is the shifted voltage
        vs = v - peak_voltage
        parabolic_val = a * vs ** 2 + b * vs + c # Evaluates the parabolic equation at vs
        baseline_val = np.exp(m_baseline*v + b_baseline) # Evaluates the baseline at vs
        
        # brentq will use parabolic_val - baseline_val to find the intersection of the two functions
        # Notably, when parabolic - baseline = 0 lies the intersection or VBD given by the parabolic method
        return parabolic_val - baseline_val

    # Find intersection using brentq
    try:
        f_start = objective(voltage.min())
        f_end = objective(voltage.max())

        # if f_start * f_end > 0:
        #     return None

        VBD = brentq(objective, voltage.min(), voltage.max(), xtol=1e-6)

    except ValueError:
        print("Could not find an intersection for the parabolic method.")
        VBD = None

    # Creates a smooth voltage array for plotting the fitted parabola
    voltage_fine = np.linspace(voltage.min(), voltage.max(), 1000)
    v_shifted_fine = voltage_fine - peak_voltage

    # Evaluates the fitted parabola over the smooth voltage range
    para_current_fine = a * v_shifted_fine**2 + b * v_shifted_fine + c

    # Only plot the parabola where the fitted current is positive
    valid_para_mask = para_current_fine > 0

    # Converts the fitted parabolic current to ln(I) so it can be plotted
    # on the same axes as the raw ln(I) data and the linear baseline
    ln_para_fine = np.log(para_current_fine[valid_para_mask])

    fig = plt.figure(figsize = (7.5, 5.5))
    plt.plot(voltage, ln_current, color='blue', label='Raw data')
    plt.plot(voltage, m_baseline * voltage + b_baseline, color='green', label='Parabolic & linear fit')
    plt.plot(voltage_fine[valid_para_mask], ln_para_fine, color='green')
    plt.scatter(voltage_left, current_left, color='crimson', s=15, label='Fit window')
    plt.scatter(voltage[para_mask], ln_current[para_mask], color='crimson', s=15)
    plt.scatter(VBD, m_baseline * VBD + b_baseline, color = 'purple', zorder =3)
    # Plots the breakdown voltage at the intersection
    if VBD is not None:
        plt.axvline(VBD, color='black', linestyle='--',
                    alpha=0.8, label='Breakdown Voltage')

    plt.ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
    plt.xlabel('Voltage [V]', fontsize = 14)
    plt.ylabel(r'$\ln(I)$ [au]', fontsize = 14)
    plt.tick_params(axis = 'both', which = 'major', labelsize = 14)
    #plt.title('Parabolic Method', weight='bold')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/ParabolicMethod.pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
    plt.show()

"""
"""

voltage, current = detIV(file)
ln_current = np.log(current)

fig = plt.figure(figsize=(16, 10))
gs = gridspec.GridSpec(2, 6, figure=fig, hspace=0.4, wspace=1)

# Define axes using the 6-column spanning logic
ax_rd  = fig.add_subplot(gs[0, 0:2]) # Row 0, cols 0-1
ax_inv = fig.add_subplot(gs[0, 2:4]) # Row 0, cols 2-3
ax_sec = fig.add_subplot(gs[0, 4:6]) # Row 0, cols 4-5
ax_tan = fig.add_subplot(gs[1, 1:3]) # Row 1, cols 1-2 (Centered)
ax_par = fig.add_subplot(gs[1, 3:5]) # Row 1, cols 3-4 (Centered)

def gaussian(x, amplitude, mean, sigma):
    return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

# Relative Derivative Method 
dln_dV = np.gradient(ln_current, voltage)
dln_dV_smoothed = savgol_filter(dln_dV, window_length=11, polyorder=3)

# Use the maximum value of the arrays as a reference point for the Gaussian fit
peak_index = np.argmax(dln_dV)
peak_voltage = voltage[peak_index]

# Cuts the data using a boolean mask to only include the data within the defined range
mask = (voltage >= peak_voltage - 0.10) & (voltage <= peak_voltage + 0.10)
vol_cut = voltage[mask]
dln_dV_cut = dln_dV[mask]

# Fits a Gaussian to the fit window
p0 = [max(dln_dV_cut), peak_voltage, 0.10]
popt, _ = curve_fit(gaussian, vol_cut, dln_dV_cut, p0=p0)

# The mean of the fitted Gaussian is taken as the breakdown voltage
VBD_rd = popt[1]

# Generates more points to plot a continuous Gaussian fit
gaussian_fitx = np.linspace(vol_cut.min(), vol_cut.max(), 100)
gaussian_fity = gaussian(gaussian_fitx, *popt)

# Plotting the graph of the method with the fits and extracted breakdown voltage
ax_rd.plot(voltage, dln_dV, color='blue', label='Raw data')
ax_rd.plot(gaussian_fitx, gaussian_fity, color='green', label="Gaussian fit")
ax_rd.scatter(vol_cut, dln_dV_cut, color='crimson', s=15, label='Fit window')
ax_rd.axvline(VBD_rd, color='black', linestyle='--', alpha=0.8, label=f'Breakdown Voltage: {VBD_rd:.2f}V')
ax_rd.set_xlabel("Voltage (V)", weight = 'bold')
ax_rd.set_ylabel("First Derivative of ln(I)", weight = 'bold')
ax_rd.set_title("First Derivative Method", weight = 'bold')
ax_rd.grid(True, linestyle='--', alpha=0.6)
ax_rd.legend(fontsize=8, loc = 'lower left')

# Inverse Derivative Method
Invdln_dV = 1 / dln_dV
#Invdln_dV_smoothed = savgol_filter(Invdln_dV, window_length=11, polyorder=3)

# Boundaries for the fit using the relative derivative as a reference point
lower_boundary = VBD_rd + 0.05
upper_boundary = voltage.max()

# Cut out only the data in the fit window
mask = (voltage >= lower_boundary) & (voltage <= upper_boundary)
v_fit = voltage[mask]
fit_line = Invdln_dV[mask]

#Fit a straight line to the rising region
slope, intercept = np.polyfit(v_fit, fit_line, 1)

# Breakdown voltage is where the line crosses y = 0
VBD_inv = -intercept / slope

# Generate points to plot the fitted line
fit_line_x = np.linspace(VBD_inv - 0.1, upper_boundary, 100)
fit_line_y = slope * fit_line_x + intercept

# Plotting the graph of the method with the fits and extracted breakdown voltage
ax_inv.plot(voltage, Invdln_dV, color='blue', label='Raw data')
ax_inv.plot(fit_line_x, fit_line_y, color='green', label='Linear fit')
ax_inv.scatter(v_fit, fit_line, color='crimson', s=15, label='Fit window')
ax_inv.axvline(VBD_inv, color='black', linestyle='--', alpha=0.8, label=f'Breakdown Voltage: {VBD_inv:.2f}V')
ax_inv.axhline(0, color='gray', linestyle='-', alpha=0.5)
ax_inv.set_xlabel('Voltage (V)', weight = 'bold')
ax_inv.set_ylabel('1 / Derivative of ln(I)', weight = 'bold')
ax_inv.set_title('Inverse Derivative Method', weight = 'bold')
ax_inv.grid(True, linestyle='--', alpha=0.6)
ax_inv.legend(fontsize=8, loc = 'lower left')

# Second Derivative Method
d2ln_dV = savgol_filter(np.gradient(dln_dV_smoothed, voltage), window_length=11, polyorder=3)

# Uses the maximum value as an initial guess for Gaussian fit
peak_index_sec = np.argmax(d2ln_dV)
peak_voltage_sec = voltage[peak_index_sec]

# Boolean mask to restrict voltage values within the window
mask_sec = (voltage >= peak_voltage_sec - 0.10) & (voltage <= peak_voltage_sec + 0.10)
vol_cut_sec = voltage[mask_sec]
d2ln_dV_cut = d2ln_dV[mask_sec]

# Fits Gaussian to only the data from the window 
p0_sec = [max(d2ln_dV_cut), peak_voltage_sec, 0.10]
popt_sec, _ = curve_fit(gaussian, vol_cut_sec, d2ln_dV_cut, p0=p0_sec)
VBD_sec = popt_sec[1]

# Generates points to plot the fitted Gaussian
gaussian_fitx_sec = np.linspace(vol_cut_sec.min(), vol_cut_sec.max(), 100)
gaussian_fity_sec = gaussian(gaussian_fitx_sec, *popt_sec)

# Plotting the graph of the method with the fits and extracted breakdown voltage
ax_sec.plot(voltage, d2ln_dV, color='blue', label='Raw data')
ax_sec.plot(gaussian_fitx_sec, gaussian_fity_sec, color='green', label='Gaussian fit')
ax_sec.scatter(vol_cut_sec, d2ln_dV_cut, color='crimson', s=15, label='Fit window')
ax_sec.axvline(VBD_sec, color='black', linestyle='--', alpha=0.8, label=f'Breakdown Voltage: {VBD_sec:.2f}V')
ax_sec.set_xlabel('Voltage (V)', weight = 'bold')
ax_sec.set_ylabel('Second Derivative of ln(I)', weight = 'bold')
ax_sec.set_title('Second Derivative Method', weight = 'bold')
ax_sec.grid(True, linestyle='--', alpha=0.6)
ax_sec.legend(fontsize=8)

# Tangent Method
left_window = (voltage >= voltage.min()) & (voltage <= VBD_rd - 0.60)
m_baseline, b_baseline = np.polyfit(voltage[left_window], ln_current[left_window], 1)

# Creates a fit window for the linear line at the inflection point 
inflection_window = (voltage >= VBD_rd - 0.20) & (voltage <= VBD_rd + 0.20)

# Uses the inflection window to perform a linear fit to the inflection point
m_inflection, b_inflection = np.polyfit(voltage[inflection_window], ln_current[inflection_window], 1)

# The breakdown is taken as the intersection of the two lines
VBD_tan = (b_baseline - b_inflection) / (m_inflection - m_baseline)
#inflection_window = (voltage >= VBD_rd - 0.2) & (voltage <= VBD_rd + 0.2)
# # Find the voltage in array cloest to RD)
# RD_idx = np.argmin(np.abs(voltage - VBD_rd))
# x_inflection = voltage[RD_idx]
# y_inflection = ln_current[RD_idx]

# # Uses the slope of the inflection for the line
# m_tangent = dln_dV_smoothed[RD_idx]
# b_tangent = y_inflection - m_tangent * x_inflection
VBD_tan = (b_baseline - b_inflection) / (m_inflection - m_baseline)

# Plotting the graph of the method with the fits and extracted breakdown voltage
ax_tan.plot(voltage, ln_current, color='blue', label='Raw data')
ax_tan.plot(voltage, m_inflection * voltage + b_inflection, color='green')
ax_tan.plot(voltage, m_baseline * voltage + b_baseline, color='green', label='Linear fits')
ax_tan.scatter(voltage[left_window], ln_current[left_window], color='crimson', s=15, label='Fit window')
ax_tan.scatter(voltage[inflection_window], ln_current[inflection_window], color='crimson', s=15)
ax_tan.axvline(VBD_tan, color='black', alpha=0.8, linestyle='--', label = f'Breakdown Voltage: {VBD_tan:.2f}V')
ax_tan.set_ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
ax_tan.set_xlabel('Voltage (V)', weight = 'bold')
ax_tan.set_ylabel('Natural Logarithm of I', weight = 'bold')
ax_tan.set_title('Tangent Method', weight = 'bold')
ax_tan.grid(True, linestyle='--', alpha=0.6)
ax_tan.legend(fontsize=8)

# Parabolic Method
# Fits the parabola directly to the original raw IV points
left_window = (voltage >= voltage.min()) & (voltage <= VBD_rd - 0.55)
m_baseline, b_baseline = np.polyfit(voltage[left_window], ln_current[left_window], 1)
v_shifted_raw = voltage - peak_voltage

# Window for the Parabolic fit
para_window_mask = (v_shifted_raw >= 0.05) & (v_shifted_raw <= v_shifted_raw.max())

# Fit parabola directly to raw IV current
a, b, c = np.polyfit(v_shifted_raw[para_window_mask], current[para_window_mask], 2)

def objective(v):
    vs = v - peak_voltage
    parabolic_val = a * vs**2 + b * vs + c
    baseline_val = np.exp(m_baseline * v + b_baseline)
    return parabolic_val - baseline_val

try:
    f_start = objective(voltage.min())
    f_end = objective(voltage.max())

    if f_start * f_end > 0:
        raise ValueError("The function does not change sign over the interval. No intersection found.")
except ValueError as e:

    print(f"Could not find an intersection for the parabolic method: {e}")
VBD_par = brentq(objective, voltage.min(), voltage.max(), xtol = 1e-6)

# Generate smooth voltage array for plotting
voltage_fine = np.linspace(voltage.min(), voltage.max(), 1000)
v_shifted_fine = voltage_fine - peak_voltage

# Evaluate fitted parabola
para_current_fine = a * v_shifted_fine**2 + b * v_shifted_fine + c
valid_para_mask = para_current_fine > 0
ln_para_fine = np.log(para_current_fine[valid_para_mask])

# Plot raw data
ax_par.plot(voltage, ln_current, color='blue', label='Raw data')

# Plot linear baseline
ax_par.plot(voltage, m_baseline * voltage + b_baseline, color='green', label='Parabolic & linear fit')

# Plot parabolic fit
ax_par.plot(voltage_fine[valid_para_mask], ln_para_fine, color='green')

# Plot baseline fit points
ax_par.scatter(voltage[left_window], ln_current[left_window], color='crimson', s=15, label='Fit windows')

# Plot parabolic fit points
ax_par.scatter(voltage[para_window_mask], ln_current[para_window_mask], color='crimson', s=15)

# Plot breakdown voltage
if VBD_par is not None:
    ax_par.axvline(VBD_par, color='black', linestyle='--', alpha=0.8, label=f'Breakdown Voltage: {VBD_par:.2f}V')

ax_par.set_ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
ax_par.set_xlabel('Voltage (V)', weight='bold')
ax_par.set_ylabel('Natural Logarithm of I', weight='bold')
ax_par.set_title('Parabolic Method', weight='bold')
ax_par.grid(True, linestyle='--', alpha=0.6)
ax_par.legend(fontsize=8)

plt.show()
"""

"""
# This plots all methods in one window for every SiPM and saves it
# Insert the folder path of the tray you want to analyze below
# Ensure that the tray folder contains a folder named 'parsed_txt' with the respective text files for each SiPM in that tray
# #tray_folder = "/Users/mekail/Documents/Wright Lab/Michael's Code/Trays/260212-1317"
folder_with_trays = "/Users/mekail/Documents/Wright Lab/Michael's Code/production/robot_production"

# Look inside the folder and filter out only the directories (tray folders)
trays = [
    f for f in os.listdir(folder_with_trays) 
    if os.path.isdir(os.path.join(folder_with_trays, f))
]
print(trays)

for tray in trays:

    # Tray folder 
    tray_folder = os.path.join(folder_with_trays, tray)

    # Make a folder called summaries if it doesn't already exist
    summary_folder = os.path.join(tray_folder, 'summary')
    os.makedirs(summary_folder, exist_ok = True)

    # Make a folder for plots
    plot_folder = os.path.join(tray_folder, "Plots")
    os.makedirs(plot_folder, exist_ok = True)

    # Make a folder for just the IV plots
    IV_plot_folder = os.path.join(tray_folder, "IV Plots")
    os.makedirs(IV_plot_folder, exist_ok = True)

    # Determines Tray_ID
    tray_folder = os.path.join(folder_with_trays, tray)
    Tray_ID = os.path.basename(tray_folder)
    print(f"Processing tray {Tray_ID}")
 
    # Text_files is the folder directory containing all the parsed text files
    text_files = glob.glob(os.path.join(tray_folder, "parsed_txt", "*txt"))

    # Creates a map to analyze the SiPMs in ascending SiPM order
    SiPM_file_map = {}

    print(f"Found {len(text_files)} files in {Tray_ID} folder \n")

    # Orders the SiPM by numerical order
    for SiPM_file in text_files:
        SiPM_num, row, column = getSiPM(SiPM_file)
        avg_temp = temperature(SiPM_file)
        SiPM_file_map[SiPM_num] = SiPM_file

    # Analyzes the SiPM by ascending order
    for SiPM in sorted(SiPM_file_map):
        voltage, current = detIV(SiPM_file_map[SiPM])
        avg_temp = temperature(SiPM_file_map[SiPM])
        ln_current = np.log(current)

        # Create a figure with a 2-row, 6-column grid layout
        # This allows the bottom two grids to be centered
        fig = plt.figure(figsize=(16, 10))
        gs = gridspec.GridSpec(2, 6, figure=fig, hspace=0.4, wspace=1)

        # Define axes using the 6-column spanning logic
        ax_rd  = fig.add_subplot(gs[0, 0:2]) # Row 0, cols 0-1
        ax_inv = fig.add_subplot(gs[0, 2:4]) # Row 0, cols 2-3
        ax_sec = fig.add_subplot(gs[0, 4:6]) # Row 0, cols 4-5
        ax_tan = fig.add_subplot(gs[1, 1:3]) # Row 1, cols 1-2 (Centered)
        ax_par = fig.add_subplot(gs[1, 3:5]) # Row 1, cols 3-4 (Centered)

        # Shared Gaussian function
        def gaussian(x, amplitude, mean, sigma):
            return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

        # == Relative Derivative Method ==
        dln_dV = np.gradient(ln_current, voltage)
        dln_dV_smoothed = savgol_filter(dln_dV, window_length=11, polyorder=3)

        # Use the maximum value of the arrays as a reference point for the Gaussian fit
        peak_index = np.argmax(dln_dV_smoothed)
        peak_voltage = voltage[peak_index]

        # Cuts the data using a boolean mask to only include the data within the defined range
        mask = (voltage >= peak_voltage - 0.10) & (voltage <= peak_voltage + 0.10)
        vol_cut = voltage[mask]
        dln_dV_cut = dln_dV_smoothed[mask]

        # Fits a Gaussian to the fit window
        p0 = [max(dln_dV_cut), peak_voltage, 0.10]
        popt, _ = curve_fit(gaussian, vol_cut, dln_dV_cut, p0=p0)

        # The mean of the fitted Gaussian is taken as the breakdown voltage
        VBD_rd = popt[1]

        # Generates more points to plot a continuous Gaussian fit
        gaussian_fitx = np.linspace(vol_cut.min(), vol_cut.max(), 100)
        gaussian_fity = gaussian(gaussian_fitx, *popt)

        # Plotting the graph of the method with the fits and extracted breakdown voltage
        ax_rd.plot(voltage, dln_dV_smoothed, color='blue', label='Raw Data')
        ax_rd.plot(gaussian_fitx, gaussian_fity, color='green', label="Gaussian Fit")
        ax_rd.scatter(vol_cut, dln_dV_cut, color='crimson', s=15, label='Fit Window')
        ax_rd.axvline(VBD_rd, color='black', linestyle='--', alpha=0.8, label=f'VBD: {VBD_rd:.2f}V')
        ax_rd.set_xlabel("Voltage (V)", weight = 'bold')
        ax_rd.set_ylabel("First Derivative of ln(I)", weight = 'bold')
        ax_rd.set_title("First Derivative Method", weight = 'bold')
        ax_rd.grid(True, linestyle='--', alpha=0.6)
        ax_rd.legend(fontsize=8)

        # == Inverse Derivative Method ==
        Invdln_dV = 1 / dln_dV
        Invdln_dV_smoothed = savgol_filter(Invdln_dV, window_length=11, polyorder=3)

        # Boundaries for the fit using the relative derivative as a reference point
        lower_boundary = VBD_rd + 0.15
        upper_boundary = VBD_rd + 0.7

        # Cut out only the data in the fit window
        mask = (voltage >= lower_boundary) & (voltage <= upper_boundary)
        v_fit = voltage[mask]
        fit_line = Invdln_dV_smoothed[mask]

        #Fit a straight line to the rising region
        slope, intercept = np.polyfit(v_fit, fit_line, 1)

        # Breakdown voltage is where the line crosses y = 0
        VBD_inv = -intercept / slope

        # Generate points to plot the fitted line
        fit_line_x = np.linspace(VBD_inv - 0.1, upper_boundary, 100)
        fit_line_y = slope * fit_line_x + intercept
        
        # Plotting the graph of the method with the fits and extracted breakdown voltage
        ax_inv.plot(voltage, Invdln_dV_smoothed, color='blue', label='Raw data')
        ax_inv.plot(fit_line_x, fit_line_y, color='green', label='Linear fit')
        ax_inv.scatter(v_fit, fit_line, color='crimson', s=15, label='Fit window')
        ax_inv.axvline(VBD_inv, color='black', linestyle='--', alpha=0.8, label=f'VBD: {VBD_inv:.2f}V')
        ax_inv.axhline(0, color='gray', linestyle='-', alpha=0.5)
        ax_inv.set_xlabel('Voltage (V)', weight = 'bold')
        ax_inv.set_ylabel('1 / Derivative of ln(I)', weight = 'bold')
        ax_inv.set_title('Inverse Derivative Method', weight = 'bold')
        ax_inv.grid(True, linestyle='--', alpha=0.6)
        ax_inv.legend(fontsize=8, loc = 'lower right')

        # == Second Derivative Method ==
        d2ln_dV = savgol_filter(np.gradient(dln_dV_smoothed, voltage), window_length=11, polyorder=3)

        # Uses the maximum value as an initial guess for Gaussian fit
        peak_index_sec = np.argmax(d2ln_dV)
        peak_voltage_sec = voltage[peak_index_sec]

        # Boolean mask to restrict voltage values within the window
        mask_sec = (voltage >= peak_voltage_sec - 0.08) & (voltage <= peak_voltage_sec + 0.08)
        vol_cut_sec = voltage[mask_sec]
        d2ln_dV_cut = d2ln_dV[mask_sec]

        # Fits Gaussian to only the data from the window 
        p0_sec = [max(d2ln_dV_cut), peak_voltage_sec, 0.08]
        popt_sec, _ = curve_fit(gaussian, vol_cut_sec, d2ln_dV_cut, p0=p0_sec)
        VBD_sec = popt_sec[1]

        # Generates points to plot the fitted Gaussian
        gaussian_fitx_sec = np.linspace(vol_cut_sec.min(), vol_cut_sec.max(), 100)
        gaussian_fity_sec = gaussian(gaussian_fitx_sec, *popt_sec)

        # Plotting the graph of the method with the fits and extracted breakdown voltage
        ax_sec.plot(voltage, d2ln_dV, color='blue', label='Raw data')
        ax_sec.plot(gaussian_fitx_sec, gaussian_fity_sec, color='green', label='Gaussian fit')
        ax_sec.scatter(vol_cut_sec, d2ln_dV_cut, color='crimson', s=15, label='Fit window')
        ax_sec.axvline(VBD_sec, color='black', linestyle='--', alpha=0.8, label=f'VBD: {VBD_sec:.2f}V')
        ax_sec.set_xlabel('Voltage (V)', weight = 'bold')
        ax_sec.set_ylabel('Second Derivative of ln(I)', weight = 'bold')
        ax_sec.set_title('Second Derivative Method', weight = 'bold')
        ax_sec.grid(True, linestyle='--', alpha=0.6)
        ax_sec.legend(fontsize=8)

        # == Tangent Method == 
        left_window = (voltage >= VBD_rd - 0.7) & (voltage <= VBD_rd - 0.6)
        m_baseline, b_baseline = np.polyfit(voltage[left_window], ln_current[left_window], 1)

        # Find the voltage in array cloest to RD)
        RD_idx = np.argmin(np.abs(voltage - VBD_rd))
        x_inflection = voltage[RD_idx]
        y_inflection = ln_current[RD_idx]

        # Uses the slope of the inflection for the line
        m_tangent = dln_dV_smoothed[RD_idx]
        b_tangent = y_inflection - m_tangent * x_inflection
        VBD_tan = (b_baseline - b_tangent) / (m_tangent - m_baseline)

        # Plotting the graph of the method with the fits and extracted breakdown voltage
        ax_tan.plot(voltage, ln_current, color='blue', label='Raw data')
        ax_tan.plot(voltage, m_tangent * voltage + b_tangent, color='green', label='Linear Fits')
        ax_tan.plot(voltage, m_baseline * voltage + b_baseline, color='green')
        ax_tan.scatter(voltage[left_window], ln_current[left_window], color='crimson', s=15, label='Fit window')
        ax_tan.axvline(VBD_tan, color='black', alpha=0.8, linestyle='--', label=f'VBD: {VBD_tan:.2f}V')
        ax_tan.set_ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
        ax_tan.set_xlabel('Voltage (V)', weight = 'bold')
        ax_tan.set_ylabel('Natural Logarithm of I', weight = 'bold')
        ax_tan.set_title('Tangent Method', weight = 'bold')
        ax_tan.grid(True, linestyle='--', alpha=0.6)
        ax_tan.legend(fontsize=8)

        # == Parabolic Method
        # Adds more data points to brentq can give random values
        vol_fine = np.linspace(voltage.min(), voltage.max(), 300)
        interp_funct = interp1d(voltage, current, kind='cubic')
        cur_fine = interp_funct(vol_fine)

        # Shifts voltage to make fitting more stable
        v_shifted = vol_fine - peak_voltage
        v_shifted_raw = voltage - peak_voltage

        # Window for the Parabolic fit
        para_mask = (v_shifted >= 0.2) & (v_shifted <= 0.9)
        para_window_mask = (v_shifted_raw >= 0.2) & (v_shifted_raw <= 0.9)

        # Determining the parabolic fit
        a, b, c = np.polyfit(v_shifted[para_mask], cur_fine[para_mask], 2)

        def objective(v):
            vs = v - peak_voltage
            parabolic_val = a * vs ** 2 + b * vs + c
            baseline_val = np.exp(m_baseline * v + b_baseline)
            return parabolic_val - baseline_val

        # brentq finds the intersection between the line and parabola
        VBD_par = brentq(objective, vol_fine.min(), vol_fine.max(), xtol=1e-6)

        # Generates points to plot the fitted parabola
        para_xs = np.linspace(v_shifted.min() - 1, v_shifted.max(), 1000)
        para_x = para_xs + peak_voltage
        para_y = a * para_xs ** 2 + b * para_xs + c
        valid_para_mask = para_y > 1e-6

        # Plotting the graph of the method with the fits and extracted breakdown voltage
        ax_par.plot(voltage, ln_current, color='blue', label='Raw data')
        ax_par.plot(voltage, m_baseline * voltage + b_baseline, color='green', label='Parabolic & Linear Fit')
        ax_par.plot(para_x[valid_para_mask], np.log(para_y[valid_para_mask]), color='green')
        ax_par.scatter(voltage[left_window], ln_current[left_window], color='crimson', s=15, label='Fit windows')
        ax_par.scatter(voltage[para_window_mask], ln_current[para_window_mask], s = 15, color='crimson')
        ax_par.axvline(VBD_par, color='black', linestyle='--', alpha=0.8, label=f'VBD: {VBD_par:.2f}V')
        ax_par.set_ylim(ln_current.min() - 0.5, ln_current.max() + 0.5)
        ax_par.set_xlabel('Voltage (V)', weight = 'bold')
        ax_par.set_ylabel('Natural Logarithm of I', weight = 'bold')
        ax_par.set_title('Parabolic Method', weight = 'bold')
        ax_par.grid(True, linestyle='--', alpha=0.6)
        ax_par.legend(fontsize=8)

        filename = f"SiPM_{SiPM}.png"
        full_save_path = os.path.join(IV_plot_folder, filename)
        plt.suptitle(f"IV Breakdown Voltage Analysis \n Tray {Tray_ID} | SiPM #{SiPM} ({column}, {row}) | Conditions: T = {avg_temp}°C")
        plt.savefig(full_save_path, bbox_inches='tight')
        plt.close(fig)
        print(f"Saved: {filename}")
    print(f"Finished saving plots for Tray {Tray_ID}")
"""



        
