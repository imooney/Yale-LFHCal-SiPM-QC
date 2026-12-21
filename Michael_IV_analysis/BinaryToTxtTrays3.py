import struct
import glob
import os
from dataclasses import dataclass, field

# ---------------------------------------------------------
# This code generates readable text files from the binaries
# ---------------------------------------------------------

# This code takes binary files and converts them to readable files
# To use properly, ensure a folder contains the trays you want to convert
# For formatting purposes, each tray folder should be labeled with their tray ID, e.g. '251211-2102'
# Additionally, each tray folder should contain a folder named 'binaries' containing all the binaries for the SiPM within that tray
# The code will create a new folder called 'parsed_txt' containing the respective readable text files
#
# Supports binary file versions 11 and 12.
# Version 12 adds a reverse-scan block (count M + 3 arrays of M doubles)
# between the forward IV block and the dark current block.
# M = 0 when reverse scan was off, in which case no arrays follow.


@dataclass
class IVBinaryFile:
    """Reads and parses an IV measurement binary file."""

    # Header info
    version: int = 0
    tray_id: str = ""
    sipm_id_string: str = ""
    socket: int = 0
    timestamp: int = 0
    dmm_resistance: float = 0.0

    # Temperature arrays
    n_temp: int = 10
    temps_initial: list = field(default_factory=list)
    temps_final: list = field(default_factory=list)

    # Fine measurement arrays
    n_fine_measurements: int = 0
    fine_voltage: list = field(default_factory=list)
    fine_current: list = field(default_factory=list)
    fine_voltage_smu: list = field(default_factory=list)

    # Reverse scan arrays (version 12+, empty when M = 0)
    n_reverse_measurements: int = 0
    reverse_voltage: list = field(default_factory=list)
    reverse_current: list = field(default_factory=list)
    reverse_voltage_smu: list = field(default_factory=list)

    # Dark current measurements
    idark0: float = 0.0
    idark1: float = 0.0
    ileakage0: float = 0.0
    ileakage1: float = 0.0
    idark_start_temp: float = 0.0
    idark_end_temp: float = 0.0

    # Forward resistance measurements
    forward_resistance: float = 0.0
    forward_res_v1: float = 0.0
    forward_res_v2: float = 0.0
    forward_res_i1: float = 0.0
    forward_res_i2: float = 0.0
    forward_res_start_temp: float = 0.0
    forward_res_end_temp: float = 0.0


def read_uint8(f) -> int:
    return struct.unpack('B', f.read(1))[0]

def read_uint32(f) -> int:
    return struct.unpack('I', f.read(4))[0]

def read_uint64(f) -> int:
    return struct.unpack('Q', f.read(8))[0]

def read_double(f) -> float:
    return struct.unpack('d', f.read(8))[0]

def read_string(f, length: int) -> str:
    return f.read(length).decode('utf-8', errors='replace')


# Parses an IV binary file and returns an IVBinaryFile dataclass
def parse_iv_binary_file(filename: str) -> IVBinaryFile:
    data = IVBinaryFile()
    file_size = os.path.getsize(filename)

    with open(filename, 'rb') as f:

        # --- Header ---
        data.version = read_uint8(f)

        # TrayID (duplicate read intentional, mirrors C++ TODO comment)
        tray_len = read_uint8(f)
        tray_len = read_uint8(f)  # second read overwrites first (matches C++)
        data.tray_id = read_string(f, tray_len)

        # SiPM ID string (same duplicate read pattern)
        sipm_len = read_uint8(f)
        sipm_len = read_uint8(f)
        data.sipm_id_string = read_string(f, sipm_len)

        # Socket
        data.socket = read_uint8(f)

        # Timestamp and DMM resistance
        data.timestamp      = read_uint64(f)
        data.dmm_resistance = read_double(f)

        # --- Temperatures ---
        data.n_temp = 10
        data.temps_initial = [read_double(f) for _ in range(data.n_temp)]
        data.temps_final   = [read_double(f) for _ in range(data.n_temp)]

        # --- Fine measurements ---
        data.n_fine_measurements = read_uint32(f)
        data.fine_voltage     = [read_double(f) for _ in range(data.n_fine_measurements)]
        data.fine_current     = [read_double(f) for _ in range(data.n_fine_measurements)]
        data.fine_voltage_smu = [read_double(f) for _ in range(data.n_fine_measurements)]

        # --- Version 12+: reverse scan block (count is always written, arrays only if M > 0) ---
        if data.version >= 12:
            data.n_reverse_measurements = read_uint32(f)
            m = data.n_reverse_measurements
            if m > 0:
                data.reverse_voltage     = [read_double(f) for _ in range(m)]
                data.reverse_current     = [read_double(f) for _ in range(m)]
                data.reverse_voltage_smu = [read_double(f) for _ in range(m)]

        # --- Dark current measurements ---
        data.idark0           = read_double(f)  # Vbr - 5V
        data.idark1           = read_double(f)  # Vbr + 3V
        data.ileakage0        = read_double(f)
        data.ileakage1        = read_double(f)
        data.idark_start_temp = read_double(f)
        data.idark_end_temp   = read_double(f)

        # --- Forward resistance measurements ---
        data.forward_resistance     = read_double(f)
        data.forward_res_v1         = read_double(f)
        data.forward_res_v2         = read_double(f)
        data.forward_res_i1         = read_double(f)
        data.forward_res_i2         = read_double(f)
        data.forward_res_start_temp = read_double(f)
        data.forward_res_end_temp   = read_double(f)

        # --- Safety check: we should have consumed exactly the whole file ---
        leftover = file_size - f.tell()
        if leftover != 0:
            print(f"WARNING: {os.path.basename(filename)} (version {data.version}) "
                  f"has {leftover} unparsed bytes - the file format may have changed!")

    # --- DMM resistance compensation ---
    # (DMM resistance is -1.0 if it was missing, so skip compensation in that case)
    if data.dmm_resistance > 0:
        for i in range(data.n_fine_measurements):
            data.fine_current[i] -= data.fine_voltage[i] / data.dmm_resistance
            if data.fine_current[i] < 0.0:
                data.fine_current[i] = 0.0
        for i in range(data.n_reverse_measurements):
            data.reverse_current[i] -= data.reverse_voltage[i] / data.dmm_resistance
            if data.reverse_current[i] < 0.0:
                data.reverse_current[i] = 0.0
    else:
        print(f"WARNING: {os.path.basename(filename)} has no valid DMM resistance "
              f"({data.dmm_resistance}); skipping DMM compensation")
    return data


# This is the code actually writing the data contained within the binary files
def write_text_file(data: IVBinaryFile, out_filename: str):
    """Write all parsed data to a human-readable text file."""
    with open(out_filename, 'w') as f:

        # Determine the SiPM number to add to the header based on the SiPM ID string
        chunks = data.sipm_id_string.split('_')

        # There are 23 rows 20 columns
        row = int(chunks[1])
        column = int(chunks[2])
        SiPM_num = (row * 20) + column # (column * 23) + row

        f.write("=== IV Binary File ===\n\n")

        # Header
        f.write("[Header]\n")
        f.write(f"Version          : {data.version}\n")
        f.write(f"Tray ID          : {data.tray_id}\n")
        f.write(f"SiPM position    : {data.sipm_id_string}\n")
        f.write(f"SiPM number      : {SiPM_num}\n")
        f.write(f"Socket           : {data.socket}\n")
        f.write(f"Timestamp        : {data.timestamp}\n")
        f.write(f"DMM Resistance   : {data.dmm_resistance:.6f} Ohm\n\n")

        # Temperatures
        f.write("[Temperatures]\n")
        f.write(f"{'Sensor':<8} {'Initial (C)':>12} {'Final (C)':>12}\n")
        f.write("-" * 35 + "\n")
        for i, (ti, tf) in enumerate(zip(data.temps_initial, data.temps_final)):
            f.write(f"{i:<8} {ti:>12.4f} {tf:>12.4f}\n")
        f.write("\n")

        # Fine measurements
        f.write("[Fine Measurements]\n")
        f.write(f"Count: {data.n_fine_measurements}\n")

        f.write(f"{'#':<6}  {'SMU Voltage (V)':>19}  {'Voltage (V)':>19}  {'Current (mA)':>19}\n")
        f.write("-" * 72 + "\n")

        for i, (sv, v, c) in enumerate(
                zip(data.fine_voltage_smu, data.fine_voltage, data.fine_current)):
            f.write(f"{i:<6}  {sv:>19.10f}  {v:>19.10f}  {c:>19.10f}\n")

        f.write("\n")

        # Reverse measurements (version 12+, only if reverse scan was on)
        if data.version >= 12:
            f.write("[Reverse Measurements]\n")
            f.write(f"Count: {data.n_reverse_measurements}\n")
            if data.n_reverse_measurements > 0:
                f.write(f"{'#':<6} {'SMU Voltage (V)':>17} {'Voltage (V)':>13} {'Current (A)':>15}\n")
                f.write("-" * 55 + "\n")
                for i, (sv, v, c) in enumerate(
                        zip(data.reverse_voltage_smu, data.reverse_voltage, data.reverse_current)):
                    f.write(f"{i:^6} {sv:^17.8f} {v:^13.8f} {c:^15.8f}\n")
            f.write("\n")

        # Dark current
        f.write("[Dark Current Measurements]\n")
        f.write(f"Idark0 (Vbr-5V)  : {data.idark0:.6e} A\n")
        f.write(f"Idark1 (Vbr+3V)  : {data.idark1:.6e} A\n")
        f.write(f"Ileakage0        : {data.ileakage0:.6e} A\n")
        f.write(f"Ileakage1        : {data.ileakage1:.6e} A\n")
        f.write(f"Start Temp       : {data.idark_start_temp:.4f} C\n")
        f.write(f"End Temp         : {data.idark_end_temp:.4f} C\n\n")

        # Forward resistance
        f.write("[Forward Resistance Measurements]\n")
        f.write(f"Resistance       : {data.forward_resistance:.6f} Ohm\n")
        f.write(f"V1               : {data.forward_res_v1:.6f} V\n")
        f.write(f"V2               : {data.forward_res_v2:.6f} V\n")
        f.write(f"I1               : {data.forward_res_i1:.6e} A\n")
        f.write(f"I2               : {data.forward_res_i2:.6e} A\n")
        f.write(f"Start Temp       : {data.forward_res_start_temp:.4f} C\n")
        f.write(f"End Temp         : {data.forward_res_end_temp:.4f} C\n")
    

def main():
    # Put the path to the folder with all your tray information
    # Refer to the beginning of the code for formatting
    #folder_with_trays = '/Users/mekail/Documents/Wright Lab/Main Code/Temp study/250911-1506'
    #folder_with_trays = '/Users/mekail/Documents/Wright Lab/Main Code/RepeatedTrays2'
    folder_with_trays = "/Users/mekail/Documents/Wright Lab/Main Code/production2/robot_production"

    # Look inside the folder and filter out only the directories (tray folders)
    tray_folders = [
        f for f in os.listdir(folder_with_trays)
        if os.path.isdir(os.path.join(folder_with_trays, f))
    ]

    # Lists the tray folders found in the folder you inputted
    print(f"Found {len(tray_folders)} tray folders:")
    for tray in tray_folders:
        print(f"-{tray}")
    print()

    # Loop to read, parse, and write textfiles for all SiPMs for every tray in your folder
    for tray in tray_folders:
        current_tray_folder = os.path.join(folder_with_trays, tray)
        binaries_folder = os.path.join(current_tray_folder, "binaries")
        parsed_txt_folder = os.path.join(current_tray_folder, "parsed_txt")
        print(f"now converting {tray} to a text file")

        # If a folder does not contain a binaries folder it will skip the tray folder
        if not os.path.exists(binaries_folder):
            print(f"skipping tray {tray}, binaries not found")
            continue

        # For every tray folder a parsed_txt folder will be created containing the readable text files for each SiPM
        os.makedirs(parsed_txt_folder, exist_ok=True)

        binary_files = glob.glob(os.path.join(binaries_folder, "*.bin"))

        for bin_file in binary_files:
            file_name_only = os.path.basename(bin_file)
            base_name, ext = os.path.splitext(file_name_only)
            text_output_name = os.path.join(parsed_txt_folder, base_name + "_parsed.txt")

            # Feed the current binary file into your parser tool
            print(file_name_only)
            sipm_data = parse_iv_binary_file(bin_file)

            # Feed that parsed data into a text writer tool and writes a readable text file
            write_text_file(sipm_data, text_output_name)

        print(f"all binary files in {tray} have been converted to text files\n")

    print()
    print("All binaries have been converted to readable text files")


if __name__ == "__main__":
    main()