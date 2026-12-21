from matplotlib.lines import Line2D
import matplotlib.pyplot as plt
import numpy as np
import os
import matplotlib.gridspec as gridspec
from scipy.stats import skew, kurtosis
from scipy.stats import linregress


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

# ------------------------------------------------------------------------------------------
# This code generates the IV - SPS for all methods
# It takes the values written from VBDwritetextTC.py and VBDwritetextTUnCorr.py
# There are 3 figures
# Figure 1 plots the differences between IV and SPS across the entire dataset in a histogram
# Figure 2 plots the standard deviation of each method at the tray level
# FIgure 3 plots the mean offset of each method at the tray level
# ------------------------------------------------------------------------------------------

# Insert the folder with all the trays
folder_with_trays = '/Users/mekail/Documents/Wright Lab/Main Code/production2/robot_production'

# Look inside the folder and filter out only the directories (tray folders)
trays = [
    f for f in os.listdir(folder_with_trays) 
    if os.path.isdir(os.path.join(folder_with_trays, f))
]
#print(trays)

# Dictionary for the tray standard deviations between methods and SPS
tray_mean = {} # key = tray_ID: mean1, mean2...
tray_std = {} # key = tray_ID: std1, std2...
IVSPS_diff = {} 
IV_map = {} # key: sipm index: IV value
SPS_data_map = {} # key: tray_ID: SPS values
sipm_map = {} # key: sipm Index

for tray in trays:

    # Tray folder 
    tray_folder = os.path.join(folder_with_trays, tray)
    Tray_ID = os.path.basename(tray_folder)
    #print(f"Processing tray {Tray_ID}")

    # IV summary
    summary_folder = os.path.join(tray_folder, "summary")
    TempCorr_folder = os.path.join(summary_folder, "temperature corrected")
    IVsummary_file = os.path.join(TempCorr_folder, "All Methods")

    # SPS file
    SPSfile = os.path.join(summary_folder, 'SPS summary')

    # Dictionary for SPS
    SPS_map = {} # key: sipm index: SPS value
    SPSindex_list = []
    SPSvbd_list = []

    #print(f"Reading SPS summary for tray {Tray_ID}")
    with open(SPSfile, 'r') as f:
        lines = f.readlines()
    
    for line in lines:
        parts = line.split()

        if len(parts) == 6:
            try:
                sipmSPS = int(parts[0])
                SPSraw = float(parts[1])
                #SPScor = float(parts[2])
                avg_temp = float(parts[3])

                temp_diff = 25 - avg_temp
                SPScor = 0.034 * temp_diff + SPSraw
                SPS_map[sipmSPS] = SPScor
            except ValueError:
                continue
            
    # Lists for information
    SiPMnumlist = []
    SPSVBDlist = []
    RelDerVBDlist = []
    InvDerVBDlist = []
    SecDerVBDlist = []
    TangentVBDlist = []
    ParabolicVBDlist = []
    Temperaturelist = []


    #print(f"Reading IV breakdown voltage summary for tray {Tray_ID}\n")
    # My method
    with open(IVsummary_file, 'r') as f:
        lines = f.readlines()

    for line in lines:
        parts = line.split()
        if len(parts) == 7:
            try:
                sipmIV = int(float((parts[0])))
                VBD_RD  = float(parts[1])
                VBD_Inv = float(parts[2])
                VBD_Sec = float(parts[3])
                VBD_Tan = float(parts[4])
                VBD_Para = float(parts[5])
                avg_temp = float(parts[6])

            except ValueError:
                continue

            # Skip if no matching SPS record
            if sipmIV not in SPS_map:
                #print(f"    SiPM {sipmIV}: no SPS record — skipping")
                continue

            SiPMnumlist.append(sipmIV)
            SPSVBDlist.append(SPS_map[sipmIV])
            RelDerVBDlist.append(VBD_RD)
            InvDerVBDlist.append(VBD_Inv)
            SecDerVBDlist.append(VBD_Sec)
            TangentVBDlist.append(VBD_Tan)
            ParabolicVBDlist.append(VBD_Para)

    SPSvbd_array = np.array(SPSVBDlist)
    SiPMnum_array = np.array(SiPMnumlist)
    RDvbd_array = np.array(RelDerVBDlist)
    INVvbd_array = np.array(InvDerVBDlist)
    SECvbd_array = np.array(SecDerVBDlist)
    TANvbd_array = np.array(TangentVBDlist)
    PARAvbd_array = np.array(ParabolicVBDlist)

    sipm_map[Tray_ID] = SiPMnum_array
    
    IV_map[Tray_ID] = {
        "Relative Derivative" : RDvbd_array,
        "Inverse Derivative" : INVvbd_array,
        "Second Derivative" : SECvbd_array,
        "Tangent" : TANvbd_array,
        "Parabolic" : PARAvbd_array
    }

    SPS_data_map[Tray_ID] = SPSvbd_array

    IVSPS_diff[Tray_ID] = {
        "Relative Derivative" : (RDvbd_array - SPSvbd_array),
        "Inverse Derivative" : (INVvbd_array - SPSvbd_array),
        "Second Derivative" : (SECvbd_array - SPSvbd_array),
        "Tangent" : (TANvbd_array - SPSvbd_array), 
        "Parabolic" : (PARAvbd_array - SPSvbd_array)
    }

    tray_std[Tray_ID] = {
        "Relative Derivative" : np.std(RDvbd_array - SPSvbd_array),
        "Inverse Derivative" : np.std(INVvbd_array - SPSvbd_array),
        "Second Derivative" : np.std(SECvbd_array - SPSvbd_array),
        "Tangent" : np.std(TANvbd_array - SPSvbd_array), 
        "Parabolic" : np.std(PARAvbd_array - SPSvbd_array)
    }

    tray_mean[Tray_ID] = {
        "Relative Derivative" : np.mean(RDvbd_array - SPSvbd_array),
        "Inverse Derivative" : np.mean(INVvbd_array - SPSvbd_array),
        "Second Derivative" : np.mean(SECvbd_array - SPSvbd_array),
        "Tangent" : np.mean(TANvbd_array - SPSvbd_array), 
        "Parabolic" : np.mean(PARAvbd_array - SPSvbd_array)
    }

    #print(f"Finished reading SPS and IV summaries for tray {Tray_ID}")

third_der_file = '/Users/mekail/Documents/Wright Lab/Main Code/production2/3rd Derivative.txt'

third_differences = []
with open(third_der_file, 'r') as f:
    lines = f.readlines()

    for line in lines[5:]:
        parts = line.split()

        if len(parts) == 3:
            VBDsps = float(parts[0])
            VBDthird = float(parts[1])

            difference = np.abs(VBDsps - VBDthird)
            third_differences.append(difference)

tray_names = list(tray_std.keys())

methods = list(list(tray_std.values())[0].keys())
tray_names = list(tray_std.keys())
colors = ['blue', 'orange', 'green', 'red', 'purple']
line_colors = [
    "#6481D9",  # Royal blue
    "#F1C680",  # Lighter orange
    "#7ADD7F",  # Lighter green
    "#EF7D7D",  # Lighter red
    '#9370DB'   # Medium purple
]

"""
fig, axes = plt.subplots(2, 3, figsize = (16,8))
axes = axes.flatten()
axes[5].set_visible(False)

tray_ID = trays[5]
print(tray_ID)

for i, method in enumerate(methods):

    ax = axes[i]

    IV_data = IV_map[tray_ID]
    SPS_data = SPS_data_map[tray_ID]

    diff_data = IV_data[method] - SPS_data
    mean_diff = np.mean(diff_data)
    std_diff = np.std(diff_data)

    # Linear regression of IV vs. SPS
    regression = linregress(IV_data[method], SPS_data)
    slope = regression.slope
    intercept = regression.intercept
    r_squared = regression.rvalue**2

    # Plotting for the linear regression
    x_fit = np.linspace(min(IV_data[method]), max(IV_data[method]), 50)
    y_fit = slope * x_fit + intercept

    # Offset-adjusted agreement line
    x_agreement = np.linspace(min(IV_data[method]), max(IV_data[method]), 50)
    y_agreement = x_agreement - mean_diff

    ax.set_title(f"{method}")
 
    ax.scatter(IV_map[tray_ID][method], SPS_data_map[tray_ID], color = colors[i], s = 20, edgecolor = 'black')
    
    ax.plot(x_fit, y_fit, color = line_colors[i], linestyle = '--', linewidth = 2, zorder = 4)
    #ax.plot(x_agreement, y_agreement, color = 'darkgray', linestyle = '--', linewidth = 3, zorder = 4)

    ax.set_xlabel("IV Breakdown Voltage [V]")
    ax.set_ylabel("SPS Breakdown Voltage [V]")
    ax.grid(True, linestyle='--', linewidth = 0.7, alpha=0.3)

    # Custom legend entries
    handles = [
        Line2D([0], [0], color= line_colors[i], linestyle='--',
            linewidth=1.5, label=f'y = {slope:.3f}x + {intercept:.3f}'),
        Line2D([0], [0], color='none',
            label=fr'$R^2$ = {r_squared:.4f}')
    ]
    ax.legend(handles=handles, frameon = False, fontsize = 9, loc = 'upper left')

plt.tight_layout()
plt.show()
"""


"""
fig = plt.figure(figsize = (16,8))

tray_ID = trays[5]
method = methods[4]


plt.scatter(IV_map[tray_ID][method], SPS_data_map[tray_ID], color = colors[4], s = 20, edgecolor = 'black')
plt.xlabel("IV Breakdown Voltage [V]")
plt.ylabel("SPS Breakdown Voltage [V]")
plt.grid(True, linestyle='--', linewidth = 0.7, alpha=0.3)
plt.show()
"""


set_plot_style()

fig, ax = plt.subplots(figsize = (16, 8))

#colors = ['blue', 'orange', 'green', 'red', 'purple']
colors = ["#E76300", "#3F90DA", "#656364" ,"#C91F16", "#B9AC70","#832DD6" ]
alphas = [0.3, 0.5, 0.3, 0.3, 0.3, 0.3]


 # Plot 4: IV vs. SPS
    
for i, method in enumerate(methods):
    
    # Differences between IV method and SPS for all sipms across trays
    all_diffs_for_method = np.concatenate([IVSPS_diff[tray][method] for tray in tray_names])

    global_mean = np.mean(all_diffs_for_method)
    global_std = np.std(all_diffs_for_method)
    skewness = skew(all_diffs_for_method)
    kurt = kurtosis(all_diffs_for_method)

    combined = np.concatenate((all_diffs_for_method, third_differences))
    bin_width = 0.004  # choose the width you want

    bin_edges = np.arange(
        np.floor(combined.min() / bin_width) * bin_width,
        np.ceil(combined.max() / bin_width) * bin_width + bin_width,
        bin_width
    )
    ax.hist(all_diffs_for_method, bins=bin_edges, histtype = 'step' , color = colors[i], linewidth = 2, edgecolor = colors[i])
    ax.hist(all_diffs_for_method, bins=bin_edges, histtype="stepfilled", edgecolor = colors[i], color = colors[i], alpha = alphas[i], label = f"{method}")
    #ax.hist(all_diffs_for_method, bins=bin_edges, histtype="step", color = colors[i], alpha = 0.7, label = f"{method}", linewidth = 2)
    #ax.hist(all_diffs_for_method, bins=bin_edges, histtype="step", color = colors[i], alpha = 0.7, label = f"{method}", linewidth = 2)

ax.hist(third_differences, bins=bin_edges, histtype="stepfilled", edgecolor = colors[i], label = "Third Derivative", color = colors[5], alpha = alphas[5])
#ax.hist(third_differences, bins = bin_edges, color = 'pink', alpha = 0.7, label = "Third Derivative", linewidth = 1.5, edgecolor = colors[i] )

#ax.hist(all_diffs_for_method, bins=bin_edges, histtype="step", color = colors[i], alpha = 0.7, label = f"{method}", linewidth = 2)
ax.hist(third_differences, bins = bin_edges, histtype="step", color = colors[5], linewidth = 2)



ax.set_ylim(0, 1700)
ax.set_xlim(0.19, 0.80)
ax.set_xlabel(r"Residuals ($V_{\mathrm{bd}}^{\mathrm{IV}} - V_{\mathrm{bd}}^{\mathrm{SPS}}$) [V]", fontsize = 16)
ax.tick_params(axis='both', which='major', labelsize=16)
ax.set_ylabel("Counts", fontsize = 18)
# ax.grid(axis='y', linestyle='--', alpha=0.4)
# ax.tick_params(axis='both', which='major', labelsize=16)
ax.legend(loc = 'upper left', fontsize = 16, prop={"family": "Helvetica", "size": 16})

print(
    f"\n{'Method':<25} {'Count':>10} "
    f"{'Mean across all SiPMs':>22} {'Std across all SiPMs':>22} "
    f"{'Skewness':>20} {'Kurtosis':>20}"
)
print("-" * 115)

for method in methods:
    all_diffs = np.concatenate([IVSPS_diff[tray][method] for tray in tray_names])
    all_diffs = all_diffs[np.isfinite(all_diffs)]
    overall_mean = np.mean(all_diffs)
    overall_std = np.std(all_diffs)

    print(
        f"{method:<25} {len(all_diffs):>10} "
        f"{overall_mean:>18.6f} V {overall_std:>20.6f} V "
        f"{skew(all_diffs):>22.6f} {kurtosis(all_diffs):>22.6f}"
    )
    

mean_third = np.mean(third_differences)
std_third = np.std(third_differences)
skew_third = skew(third_differences)
kurt_third = kurtosis(third_differences)

print(
    f"{'Third Derivative':<25} {len(third_differences):>10} "
    f"{mean_third:>18.6f} V {std_third:>20.6f} V "
    f"{skew_third:>22.6f} {kurt_third:>22.6f}"
)

#plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/5SPS_IV(2).pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()


"""
# ============================================================
# This plots a summary window of the IV vs. SPS for each tray
# Plot 1 is a scatter of the IV and SPS vs. sipm index
# Plot 2 is a scatter of their difference
# Plot 3 is a histogram of their difference
# Plot 4 is a scatter of the IV vs. SPS
# ============================================================

for tray in tray_names:
    print(f'\nPlotting summaries for Tray {tray}')
    for method in methods:
        print(f'Plotting summaries for {method}')
        # IV and SPS data for the selected tray and method
        IV_data = IV_map[tray]
        SPS_data = SPS_data_map[tray]

        # Determine the outliers using +- 50 mV from mean of tray
        IV_outliers = np.abs(IV_data[method] - np.mean(IV_data[method])) > 0.05
        SPS_outliers = np.abs(SPS_data - np.mean(SPS_data)) > 0.05

        # Means and standard deviations
        diff_data = IV_data[method] - SPS_data
        mean_diff = np.mean(diff_data)
        std_diff = np.std(diff_data)

        # Skew and kurtosis of the differences histogram
        skewness = skew(diff_data)
        kurt = kurtosis(diff_data)

        fig = plt.figure(figsize = (16,9))
        gs = fig.add_gridspec(2, 2, width_ratios=[2, 1], height_ratios=[2, 1], wspace = 0.20, hspace = 0.2)

        # fig, (ax1, ax2) = plt.subplots(
        #     2, 1,
        #     figsize=(18, 10),
        #     sharex=True,
        #     gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.02}
        # )

        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[1, 0], sharex=ax1)

        ax3 = fig.add_subplot(gs[0, 1])
        ax4 = fig.add_subplot(gs[1, 1])

        # Plot # 1: Scatter plot of IV method vs SPS
        # Normal IV measurements
        ax1.scatter(
            sipm_map[tray][~IV_outliers], IV_data[method][~IV_outliers],
            color='royalblue',
            label=method,
            s=22, edgecolor='black',
            linewidth=0.35, alpha=0.75,
            zorder=3
        )

        # Normal SPS measurements
        ax1.scatter(
            sipm_map[tray][~SPS_outliers], SPS_data[~SPS_outliers],
            color='tomato',
            label='SPS Method',
            s=22, edgecolor='black',
            linewidth=0.35, alpha=0.75,
            zorder=3
        )


        # Highlight IV and SPS outliers +_ 50 mV from mean of tray
        ax1.scatter(sipm_map[tray][IV_outliers], IV_data[method][IV_outliers], 
                    color='navy', 
                    label=f'{np.sum(IV_outliers)} Outliers', 
                    s=22, edgecolor='black', linewidth=0.35, 
                    alpha=0.75, zorder =4)

        ax1.scatter(sipm_map[tray][SPS_outliers], SPS_data[SPS_outliers], 
                    color='darkred', label=f'{np.sum(SPS_outliers)} Outliers', 
                    s=22, edgecolor='black', linewidth=0.35, 
                    alpha=0.75, zorder =4)

        # Mean reference lines for IV and SPS
        ax1.axhline(np.mean(IV_data[method]), color='blue', linestyle='--', linewidth=1.3, label = f'$\\mu_{{IV}}$ = {np.mean(IV_data[method]):.4f} V', alpha=0.8, zorder=4)
        ax1.axhline(np.mean(SPS_data), color='red', linestyle='--', linewidth=1.3, label = f'$\\mu_{{SPS}}$ = {np.mean(SPS_data):.4f} V', alpha=0.8, zorder=4)

        # One standard deviation reference lines for IV and SPS
        ax1.axhline(np.mean(IV_data[method]) + np.std(IV_data[method]), color = 'steelblue', linestyle = ':', linewidth = 1.2, alpha = 0.65, label = 'IV ±1σ')
        ax1.axhline(np.mean(IV_data[method]) - np.std(IV_data[method]), color = 'steelblue', linestyle = ':', linewidth = 1.2, alpha = 0.65)

        ax1.axhline(np.mean(SPS_data) + np.std(SPS_data), color = 'indianred', linestyle = ':', linewidth = 1.2, alpha = 0.65, label = 'SPS ±1σ')
        ax1.axhline(np.mean(SPS_data) - np.std(SPS_data), color = 'indianred', linestyle = ':', linewidth = 1.2, alpha = 0.65)

        ax1.set_ylabel('Breakdown Voltage (V)', fontsize=10, labelpad=8)

        # Legend centered in the whitespace between datasets
        ax1.legend(
            loc= 'center',
            fontsize=10,
            frameon = False,
            ncols = 4
        )

        # Add a little vertical breathing room
        ymin, ymax = ax1.get_ylim()
        ax1.set_ylim(ymin - 0.05, ymax)

        # Plot # 2: Scatter plot of the difference between IV method and SPS
        ax2.scatter(
            sipm_map[tray], diff_data,
            color='seagreen',
            s=22, edgecolor='black',
            linewidth=0.35, alpha=0.75,
            zorder=3
        )

        # Mean difference reference line
        ax2.axhline(
            mean_diff,
            color='darkgreen',
            linestyle='--',
            linewidth=1.3,
            alpha=0.8,
            label='Mean difference',
            zorder=2
        )


        ax2.set_xlabel('SiPM Index', fontsize=11, labelpad=8)
        ax2.set_ylabel('IV - SPS (V)', fontsize=10, labelpad=8)

        y2min, y2max = ax2.get_ylim()
        ax2.set_ylim(y2min - 0.02, y2max + 0.02)
        for ax in (ax1, ax2):
            ax.grid(
                True,
                linestyle='--',
                linewidth=0.7,
                alpha=0.3
            )
            ax.set_axisbelow(True)
            ax.tick_params(axis='both', labelsize=11)

            # Clean up borders
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

        ax2.margins(x=0.025)

        ax3.hist(diff_data, bins=20, color='#F5E6D3', alpha=0.7, edgecolor='black')
        ax3.set_xlabel('IV - SPS (V)', fontsize=10, labelpad=8)
        ax3.set_ylabel('Counts', fontsize=10, labelpad=8)
        ax3.grid(axis='y', linestyle='--', linewidth=0.7, alpha=0.3)
        ax3.set_ylim(0, 100)

        ax3.text(0.05, 0.95, f"$\\mu$ = {mean_diff:.4f} V\n$\\sigma$ = {std_diff:.4f} V\nskewness = {skewness:.4}\nkurtosis = {kurt:.4}", 
                transform=ax3.transAxes, fontsize=10, 
                verticalalignment='top', horizontalalignment='left', 
                alpha=0.9)

        # Plot 4: IV vs. SPS
        # Linear regression of IV vs. SPS
        regression = linregress(IV_data[method], SPS_data)
        slope = regression.slope
        intercept = regression.intercept
        r_squared = regression.rvalue**2

        # Plotting for the linear regression
        x_fit = np.linspace(min(IV_data[method]), max(IV_data[method]), 50)
        y_fit = slope * x_fit + intercept

        # Offset-adjusted agreement line
        x_agreement = np.linspace(min(IV_data[method]), max(IV_data[method]), 50)
        y_agreement = x_agreement - mean_diff

        ax4.plot(x_fit, y_fit, color='#76558F', linestyle = '--', linewidth = 1.5, zorder = 4)
        ax4.plot(x_agreement, y_agreement, color = 'darkgray', linestyle = '--', linewidth = 1.3, zorder = 4)
        ax4.scatter(IV_data[method], SPS_data, color= '#EADFF2', s=22, edgecolor='black', linewidth=0.35, alpha=0.75)
        ax4.set_xlabel(f"{method} (V)", fontsize=10, labelpad=8)
        ax4.set_ylabel('SPS (V)', fontsize=10, labelpad=8)
        ax4.grid(True, linestyle='--', linewidth = 0.7, alpha=0.3)

        # Custom legend entries
        handles = [
            Line2D([0], [0], color='#76558F', linestyle='--',
                linewidth=1.5, label=f'y = {slope:.3f}x + {intercept:.3f}'),
            Line2D([0], [0], color = 'darkgray', linestyle = '--', 
                linewidth = 1.5, label= "1:1 Agreement (offset-adjusted)"),
            Line2D([0], [0], color='none',
                label=fr'$R^2$ = {r_squared:.4f}')
        ]
        ax4.legend(handles=handles, frameon = False, fontsize = 9, loc = 'upper left')

        fig.suptitle(f'{method} vs SPS Summary', fontsize=14)
        fig.text(0.5, 0.93, f"Tray {tray}", fontsize = 12, ha = 'center')
        plt.tight_layout()

        # Plot pathing
        plots_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Plots/IV_SPS summaries'
        plots_tray_folder = os.path.join(plots_folder, tray)
        os.makedirs(plots_tray_folder, exist_ok = True)

        # Save figure
        save_path = os.path.join(plots_tray_folder, f"{method} vs. SPS.pdf")

        plt.savefig(save_path, dpi = 200, bbox_inches='tight', pad_inches=0.15)
        plt.close(fig)
"""

"""
# ===========================================================
# Plots the difference histograms for a tray of your choosing
# ===========================================================
tray = tray_names[3]  # Change this to the tray you want to analyze

for method in methods:
    mean_diff = np.mean(IVSPS_diff[tray][method])
    std_diff = np.std(IVSPS_diff[tray][method])
    skewness = skew(IVSPS_diff[tray][method])
    kurt = kurtosis(IVSPS_diff[tray][method])

    ax = fig.add_subplot(positions[methods.index(method)])
    ax.hist(IVSPS_diff[tray][method], bins=20, color = colors[methods.index(method)], alpha=0.7, edgecolor='black')

    # Create a textbox with std and mean of all the differences between sipms
    box_text = f"Mean: {mean_diff:.3f} V\\n$\sigma$: {std_diff:.3f} V\\nSkewness: {skewness:.3f}\\nKurtosis: {kurt:.3f}"
    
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
    
    # Formatting
    ax.set_title(method, fontsize=12, weight = 'bold')
    #ax.set_ylim(0, 1100)
    ax.set_xlim(mean_diff - 0.05, mean_diff + 0.05)
    # ax.set_xlabel("Difference (IV - SPS) [V]")
    # ax.set_ylabel("Frequency")
    ax.grid(axis='y', linestyle='--', alpha=0.4)
    ax.tick_params(axis='both', which='major', labelsize=14)

    print(f"  {method:<25} Mean: {mean_diff:>10.6f} V, Std: {std_diff:>10.6f} V")

plt.show()
"""


"""
for i, method in enumerate(methods):
    all_diffs_for_method = np.concatenate([IVSPS_diff[tray][method] for tray in tray_names])
    global_mean = np.mean(all_diffs_for_method)
    global_std = np.std(all_diffs_for_method)
    skewness = skew(all_diffs_for_method)
    kurt = kurtosis(all_diffs_for_method)

    # Create a textbox with std and mean of all the differences between sipms
    box_text = f"Mean: {global_mean:.3f} V\n$\sigma$: {global_std:.3f} V\nSkewness: {skewness:.3f}\nKurtosis: {kurt:.3f}"

    plt.legend(
        handles=[Line2D([], [], linestyle='none', label=box_text)],
        loc='best',
        frameon=True,
        facecolor='white',
        edgecolor='black',
        framealpha=0.85,
        fontsize=14,
        handlelength=0,
        handletextpad=0
    )



    # box_style = dict(
    #     boxstyle='round,pad=0.5',
    #     facecolor='white',
    #     edgecolor='black',
    #     alpha=0.85
    # )

    # plt.text(
    #     0.05, 0.95,               
    #     box_text, 
    #     transform=plt.gca().transAxes,  
    #     fontsize=10,
    #     loc = 'best'
    #     bbox=box_style)

    plot_folder = '/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/IV_SPS_histogram'
    save_name = os.path.join(plot_folder, f" {method}_SPS.pdf")

    # Formatting
    plt.title(method, fontsize=12, weight = 'bold')
    plt.hist(all_diffs_for_method, bins=40, color = colors[i], alpha=0.7, edgecolor='black')
    plt.xlabel("(IV - SPS) [V]")
    plt.ylabel("Counts")
    plt.xlim(0.2, 0.8)
    #plt.xlim(global_mean - 0.15, global_mean + 0.15)
    plt.ylim(0, 1100)
    # ax.set_xlabel("Difference (IV - SPS) [V]")
    # ax.set_ylabel("Frequency")
    plt.grid(axis='y', linestyle='--', alpha=0.4)
    plt.tick_params(axis='both', which='major', labelsize=14)
    plt.savefig(save_name, bbox_inches = 'tight', pad_inches = 0.05, dpi = 200)
    plt.close()
"""


"""

# =========================================================================================================
# This block generates histograms for the differences between each method and SPS across the entire dataset
# =========================================================================================================

fig = plt.figure(figsize=(18, 10))
gs = gridspec.GridSpec(2, 6)

positions = [
    gs[0, 0:2], gs[0, 2:4], gs[0, 4:6], 
    gs[1, 1:3], gs[1, 3:5] # Centered: columns 1-3 and 3-5
]

for tray in tray_names:
    print(f"\nTray {tray}:")

    tray_folder = os.path.join(folder_with_trays, tray)
    plot_folder = os.path.join(tray_folder, 'plots')
    os.makedirs(plot_folder, exist_ok=True)

    for method in methods:
        mean_diff = IVSPS_diff[tray][method]
        std_diff = IVSPS_diff[tray][method]
        skewness = skew(IVSPS_diff[tray][method])
        kurt = kurtosis(IVSPS_diff[tray][method])

        ax = fig.add_subplot(positions[methods.index(method)])
        ax.hist(IVSPS_diff[tray][method], bins=40, color = colors[methods.index(method)], alpha=0.7, edgecolor='black')

        # Create a textbox with std and mean of all the differences between sipms
        box_text = f"Mean: {mean_diff:.3f} V\\n$\sigma$: {std_diff:.3f} V\\nSkewness: {skewness:.3f}\\nKurtosis: {kurt:.3f}"
        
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
        
        # Formatting
        ax.set_title(method, fontsize=12, weight = 'bold')
        ax.set_ylim(0, 1100)
        ax.set_xlim(mean_diff - 0.1, mean_diff + 0.1)
        # ax.set_xlabel("Difference (IV - SPS) [V]")
        # ax.set_ylabel("Frequency")
        ax.grid(axis='y', linestyle='--', alpha=0.4)
        ax.tick_params(axis='both', which='major', labelsize=14)

        print(f"  {method:<25} Mean: {mean_diff:>10.6f} V, Std: {std_diff:>10.6f} V")

        
"""




"""
for i, method in enumerate(methods):
    ax = fig.add_subplot(positions[i])
    
    # Differences between IV method and SPS for all sipms across trays
    all_diffs_for_method = np.concatenate([IVSPS_diff[tray][method] for tray in tray_names])

    global_mean = np.mean(all_diffs_for_method)
    global_std = np.std(all_diffs_for_method)
    skewness = skew(all_diffs_for_method)
    kurt = kurtosis(all_diffs_for_method)

    ax.hist(all_diffs_for_method, bins=40, color = colors[i], alpha=0.7, edgecolor='black')
    
    # Create a textbox with std and mean of all the differences between sipms
    box_text = f"Mean: {global_mean:.3f} V\\n$\sigma$: {global_std:.3f} V\\nSkewness: {skewness:.3f}\\nKurtosis: {kurt:.3f}"
    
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
    
    # Formatting
    ax.set_title(method, fontsize=12, weight = 'bold')
    ax.set_ylim(0, 1100)
    ax.set_xlim(global_mean - 0.1, global_mean + 0.1)
    # ax.set_xlabel("Difference (IV - SPS) [V]")
    # ax.set_ylabel("Frequency")
    ax.grid(axis='y', linestyle='--', alpha=0.4)
    ax.tick_params(axis='both', which='major', labelsize=14)

# Summary table: statistics across all individual SiPMs
print(f"\n{'Method':<25} {'Mean across all SiPMs':>22} {'Std across all SiPMs':>22} {'Skewness':>20} {'Kurtosis':>20}")
print("-" * 110)
for method in methods:

    all_diffs = np.concatenate([IVSPS_diff[tray][method] for tray in tray_names])

    overall_mean = np.mean(all_diffs)

    overall_std = np.std(all_diffs)

    print(f"{method:<25} {overall_mean:>18.6f} V {overall_std:>20.6f} V {skew(all_diffs):>22.6f} {kurtosis(all_diffs):>22.6f}")
#plt.savefig("/Users/mekail/Documents/Wright Lab/Main Code/Plots/paper plots/5SPS_IV(2).pdf", bbox_inches = 'tight', pad_inches = 0.05, dpi = 300)
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()
"""





"""
# Figure 1 plots the standard deviation of each method at the tray level
# FIgure 2 plots the mean offset of each method at the tray level

# Define a distinct marker style for each method to keep them distinct
markers = ['o', 's', '^', 'D', 'v']
colors = ['blue', 'orange', 'green', 'red', 'purple']
fig1, ax1 = plt.subplots(figsize=(14, 8))

for idx, method in enumerate(methods):
    y_values = [tray_std[tray_name][method] for tray_name in tray_names]
    ax1.scatter(tray_names, y_values, label=method,
                marker=markers[idx], s=80, alpha=0.85)

ax1.set_xlabel('Tray ID', fontsize=12)
ax1.set_ylabel('Std Dev of (IV - SPS) [V]', fontsize=12)
#ax1.set_ylim(0, 0.03)
ax1.set_xticklabels(tray_names, rotation=30, ha='right')
# ax1.tick_params(axis='x', which='major', labelsize=14)
# ax1.tick_params(axis = 'y', which = 'major', labelsize = '18')
ax1.grid(True, linestyle='--', alpha=0.4)
ax1.legend(
    title="Analysis Methods", 
    loc='best', 
    fontsize=14,          # Sets the size of the legend item labels
    title_fontsize=14    # Sets the size of the legend title ("Analysis Methods")
    #markerscale=1.5       # Scales up the lines/dots in the legend box (1.5x bigger)
)
plt.tight_layout()
plt.show()

# Plot 2: Mean difference (accuracy) 
fig2, ax2 = plt.subplots(figsize=(14, 8))

for idx, method in enumerate(methods):
    y_values = [tray_mean[tray_name][method] for tray_name in tray_names]
    ax2.scatter(tray_names, y_values, label=method,
                marker=markers[idx], s=80, alpha=0.85)

ax2.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.5)
ax2.set_xlabel('Tray ID', fontsize=12)
ax2.set_ylabel('Mean of (IV - SPS) [V]', fontsize=12)
#ax2.set_title('Method Accuracy Across Production Trays', fontsize=14)
# ax2.set_xticks(range(len(tray_names)))
ax2.set_xticklabels(tray_names, rotation=30, ha='right')
# ax2.tick_params(axis='x', which='major', labelsize=14)
# ax2.tick_params(axis = 'y', which = 'major', labelsize = 18)
ax2.grid(True, linestyle='--', alpha=0.4)
ax2.legend(
    title="Analysis Methods", 
    loc='best', 
    fontsize=14,         
)



plt.tight_layout()
plt.show()
"""

"""

# # Summary table printed to terminal 
# print(f"\n{'Method':<25} {'Mean across trays':>18} {'Std across trays':>18}")
# print("-" * 65)
# for method in methods:
#     all_means = [tray_mean[t][method] for t in tray_names]
#     all_stds  = [tray_std[t][method]  for t in tray_names]
#     print(f"{method:<25} {np.mean(all_means):>18.4f} V {np.mean(all_stds):>16.4f} V")

"""

"""
# This is old code which calculated the breakdown voltage of the SiPMs.
# 
# Determines the SiPM and tray ID
def getSiPMnum(filepath):
    with open(filepath, "r") as f:
        lines = f.readlines()

    SiPM_num = lines[6].split(':')[1].strip() # Example SiPM number line: "SiPM number      : 419"
    return SiPM_num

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
    
    sipm_index = lines[6].split(':')
    sipm_index = int(sipm_index[1].strip())
                
    # Current and voltage are appended to arrays 
    voltage_array = np.array(voltage_list[5:])
    current_array = np.array(current_list[5:])

    current_array = current_array * 1E6
    return voltage_array, current_array# sipm_index

# Determines the breakdown voltage using the relative derivative method
def RelDer(vol, cur):

    # Calculate the first derivative of the natural log
    # Use Savgol filter to smooth the data
    dln_dV = np.gradient(np.log(cur), vol)
    #dln_dV = savgol_filter(dln_dV, window_length = 11, polyorder = 3)

    # A gaussian is fit to the peak of the derivative
    def gaussian(x, amplitude, mean, sigma):
        return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)
    
    # Use the maximum value of the arrays as a reference point for the Gaussian fit
    peak_index = np.argmax(dln_dV)
    peak_voltage = vol[peak_index]

    # Define a range around the peak for the Gaussian fit
    range = 0.08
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

# Determines the breakdown voltage using the inverse derivative method
def InvDer(vol, cur, RD):

    # Compute the reciporical of the first derivative
    dln_dV = np.gradient(np.log(cur), vol)
    Invdln_dV = 1 / np.gradient(np.log(cur), vol)
    Invdln_dV = savgol_filter(Invdln_dV, window_length = 11, polyorder = 3)

    # Boundaries for the fit
    lower_boundary = RD + 0.3
    upper_boundary = RD + 0.8

    # Cut out only the data in the fit window
    mask         = (vol >= lower_boundary) & (vol <= upper_boundary)
    v_fit        = vol[mask]
    InvDerv_fit  = Invdln_dV[mask]

    # Fit a straight line to the rising region
    slope, intercept = np.polyfit(v_fit, InvDerv_fit, 1)

    # Breakdown voltage is where the line crosses y = 0
    VBD = -intercept / slope

    return VBD

# Determines the breakdown voltage using the second derivative method
def SecDer(vol, cur): 
    ln_current = np.log(cur)

    dln_dV = savgol_filter(np.gradient(ln_current, vol), window_length = 11, polyorder = 3)
    d2ln_dV = savgol_filter(np.gradient(dln_dV, vol), window_length = 11, polyorder = 3)

    # Fits a gaussian to the peak 
    def gaussian(x, amplitude, mean, sigma):
        return amplitude * np.exp(-0.5 * ((x - mean) / sigma) ** 2)

    # Uses the maximum value as a initial guess for the 'mean' of the Gaussian
    peak_index = np.argmax(d2ln_dV)
    peak_voltage = voltage[peak_index]

    # Range of the window 
    range = 0.1
    lower = peak_voltage - range
    upper = peak_voltage + range

    # Boolean mask to restrict voltage values within the window
    mask = (vol >= lower) & (vol <= upper)
    vol_cut    = voltage[mask]
    d2ln_dV_cut = d2ln_dV[mask]

    # Fit Gaussian to ONLY the data from the window
    p0 = [max(d2ln_dV_cut), peak_voltage, range]
    popt, _ = curve_fit(gaussian, vol_cut, d2ln_dV_cut, p0=p0)
    
    VBD = popt[1] # The center of the gaussian is the brekadown voltage
    return VBD

# Determines the breakdown voltage using the tangent method
def Tangent(vol, cur, RD): 
    ln_current = np.log(cur)
    # Creates a fit window for the linear line fit to the left of the breakdown voltage
    left_window = (vol >= RD - 0.7) & (vol <= RD - 0.55)

    # Performs a linear fit for the baseline using the left_window
    m_baseline, b_baseline = np.polyfit(vol[left_window], ln_current[left_window], 1)

    # Takes the derivative of the natural log of the current to find the inflection point for the tangent line fit
    dln_dV = np.gradient(ln_current, vol)

    # Find the voltage in array closest to RD
    RD_idx = np.argmin(np.abs(vol - RD))

    # Recall the inflection point is just the breakdown voltage from RD
    x_inflection = vol[RD_idx]
    y_inflection = ln_current[RD_idx]

    # Perform a linear fit on just the right window region
    m_tangent = dln_dV[RD_idx] # The slope at the inflection is just dln_dV evaluated at RD
    b_tangent = y_inflection - m_tangent * x_inflection 

    # Breakdown voltage is the x-value where the tangent line intersects the baseline
    # Set the two lines equal to each other and solve for x
    VBD = (b_baseline - b_tangent) / (m_tangent - m_baseline)
    return VBD

# Determines the breakdown voltage using the Parabolic method
def Parabolic(vol, cur, RD):
    ln_current = np.log(cur)
    
    # Uses a boolean loop to create a window for the baseline fit
    left_mask = (vol >= RD - 0.7) & (vol <= RD - 0.55)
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
    para_mask = (v_shifted >= 0.1) & (v_shifted <= voltage.max())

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
        
        # brentq uses the objective function to find the intersection point
        # This is the breakdown voltage extrapolated by the parabolic method 
        VBD = brentq(objective, vol_fine.min(), vol_fine.max(), xtol = 1e-6)
        return VBD
    
    except Exception as e:
        return (None)

folder_with_trays = "/Users/mekail/Documents/Wright Lab/Michael's Code/production/robot_production"

# Look inside the folder and filter out only the directories (tray folders)
trays = [
    f for f in os.listdir(folder_with_trays) 
    if os.path.isdir(os.path.join(folder_with_trays, f))
]
print(trays)

# Dictionary for the tray standard deviations between methods and SPS
tray_results = {} # key = tray_ID: std1, std2...
for tray in trays:

    # Tray folder 
    tray_folder = os.path.join(folder_with_trays, tray)
    Tray_ID = os.path.basename(tray_folder)
    print(f"Processing tray {Tray_ID}")

    # Summary folder
    summary_folder = os.path.join(tray_folder, 'summary')

    # Text_files is the folder directory containing all the parsed text files
    text_files = glob.glob(os.path.join(tray_folder, "parsed_txt", "*txt"))

    print(f"Found {len(text_files)} files in {Tray_ID} folder \n")

    # SPS file
    SPSfile = os.path.join(summary_folder, 'SPS summary')

    # Dictionary for SPS
    SPS_map = {} # key: SiPM index: SPS value
    SPSindex_list = []
    SPSvbd_list = []
    with open(SPSfile, 'r') as f:
        lines = f.readlines()

    for line in lines:
        parts = line.split()

        if len(parts) == 4:
            try:
                SIPMindex = int(parts[0])
                SPSraw = float(parts[1])
                SPScor = float(parts[2])
                avg_temp = float(parts[3])
                SPS_map[SIPMindex] = SPSraw
                # SPSindex_list.append(SIPMindex)
                # SPSvbd_list.append(SPScor)
            except ValueError:
                continue
    # SPSindex_array = np.array(SPSindex_list)
    # SPSvbd_array = np.array(SPSvbd_list)

    # Creates a map to analyze the SiPMs in ascending SiPM order
    SiPM_file_map = {}
    # Orders the SiPM by numerical order
    for SiPM_file in text_files:
        filename = os.path.basename(SiPM_file)
        
        # Split the txt file name into chunks to get the SiPM number
        
        chunks = filename.split('_')
        row = int(chunks[2])
        column = int(chunks[3]) # If the filename ends in .txt, split off the extension
        SiPM_num = (row * 20) + column

        SiPM_file_map[SiPM_num] = SiPM_file
    

    SiPMnumlist = []
    SPSVBDlist = []
    RelDerVBDlist = []
    InvDerVBDlist = []
    SecDerVBDlist = []
    TangentVBDlist = []
    ParabolicVBDlist = []
    Temperaturelist = []


    all_channels = sorted(list(set(SiPM_file_map.keys()).union(SPS_map.keys())))

    # Computes the breakdown voltage in numerical order of SiPM
    for SiPM in all_channels:
        if (SiPM not in SiPM_file_map) or (SiPM not in SPS_map):
            print(f"  -> Skipping channel {SiPM}: Missing data or SPS record.")
            continue

        voltage, current = detIV(SiPM_file_map[SiPM])

        VBD_RD = RelDer(voltage, current)
        VBD_Inv = InvDer(voltage, current)
        VBD_Sec = SecDer(voltage, current)
        VBD_Tangent = Tangent(voltage, current, VBD_RD)
        VBD_Parabolic = Parabolic(voltage, current, VBD_RD)
    
        SiPMnumlist.append(SiPM)
        SPSVBDlist.append(SPS_map[SiPM])
        RelDerVBDlist.append(VBD_RD)
        InvDerVBDlist.append(VBD_Inv)
        SecDerVBDlist.append(VBD_Sec)
        TangentVBDlist.append(VBD_Tangent)
        ParabolicVBDlist.append(VBD_Parabolic)

    SiPMnum_array = np.array(SiPMnumlist)
    SPSvbd_array = np.array(SPSVBDlist)
    RDvbd_array = np.array(RelDerVBDlist)
    INVvbd_array = np.array(InvDerVBDlist)
    SECvbd_array = np.array(SecDerVBDlist)
    TANvbd_array = np.array(TangentVBDlist)
    PARAvbd_array = np.array(ParabolicVBDlist)

    tray_results[Tray_ID] = {
        "Relative Derivative" : np.std(RDvbd_array - SPSvbd_array),
        "Inverse Derivative" : np.std(INVvbd_array - SPSvbd_array),
        "Second Derivative" : np.std(SECvbd_array - SPSvbd_array),
        "Tangent" : np.std(TANvbd_array - SPSvbd_array), 
        "Parabolic" : np.std(PARAvbd_array - SPSvbd_array)
    }

methods = list(list(tray_results.values())[0].keys())
tray_names = list(tray_results.keys())

fig, ax = plt.subplots(figsize=(10, 6))

# Define a distinct marker style for each method to keep them distinct
markers = ['o', 's', '^', 'D', 'v']

for idx, method in enumerate(methods):
    # Pull the standard deviations for this specific method across all trays
    y_values = [tray_results[tray_name][method] for tray_name in tray_names]
    
    # Plot as a scatter plot series
    ax.scatter(tray_names, y_values, label=method, marker=markers[idx % len(markers)], s=80, alpha=0.85)

ax.set_xlabel('Tray ID', fontsize=12)
ax.set_ylabel('Std Dev of (IV - SPS) VBD [V]', fontsize=12)
ax.set_title('Method Precision Performance Across Production Trays', fontsize=14)
ax.set_xticklabels(tray_names, rotation=30, ha='right')

ax.grid(True, linestyle='--', alpha=0.4)
ax.legend(title="Analysis Methods", loc='best')

plt.tight_layout()
plt.show()
"""