#!/usr/bin/env python3

# This program demonstrates the ability to check for a rust server update
# it assumes the following folder layout, but you can edit it.
#  ./update_check.py
#  ./Steam/steamcmd.sh <-- folder where steamcmd binaries are located
#  ./rustserver <-- folder where you have rust installed
#


# You might need to install VDF; 
#    pip3 install --user vdf
import vdf

# Standard python imports
import json
import subprocess
import io
import os
import sys

#
# Check the install folder of our rust dedicated server
# this acf will contain the buildid of the installed version
#
def get_value_from_vdf_lines(filename, target_key):
    data = vdf.parse( open(filename, 'r') )

    # Find our branch/build id for our public server
    value = data["AppState"][target_key]

    return value

#
# Run steamcmd on our installed app (to get app key) and then
# request rust cmd to tell us what the latest update info is
#
def get_value_from_steamcmd( rust_path="~/rustserver", steamcmd_path="./Steam/steamcmd.sh" ):
    rust_path = os.path.expanduser(rust_path)
    steamcmd_path = os.path.expanduser(steamcmd_path)

    # Start the command that will obtain remote steam app id
#    cmd_to_run =  ['cat', 'test2.vdf', ''] # Debug purposes so we dont hammer steamcmd server
    cmd_to_run =  [steamcmd_path, '+force_install_dir', rust_path, '+login anonymous', '+app_info_update', '+app_info_print', '258550', '+quit']

    process = subprocess.Popen(
        cmd_to_run,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True  # Ensures output is in string format
    )

    # Find just the VDF part, removing all the extra steamcmd garbage
    # VDF starts from the first line "258550" and then continues until closing }
    #
    buffer = io.StringIO()
    found = False
    for line in process.stdout:
        if found:
            if line.startswith((' ', '\t', '{', '}')):
                buffer.write(line)
                #print(line)
        elif line.strip() == '"258550"':
            found = True
            buffer.write(line)
            #print("XX"+line+"yy")

    # Feed that back to the VDF parser
    buffer.seek(0)
    data = vdf.parse( buffer )

    # Find our branch/build id for our public server
    value = data["258550"]["depots"]["branches"]["public"]["buildid"]

    return value

# Main program starts here
def main():
    import argparse

    parser = argparse.ArgumentParser(description="Rust Server Update Checker")
    parser.add_argument('--rustserver', required=True, help='Path to rustserver directory')
    parser.add_argument('--steamcmd', required=True, help='Path to steamcmd.sh')

    args = parser.parse_args()

    # Decode the switches
    rust_path = os.path.expanduser(args.rustserver)
    steamcmd_path = os.path.expanduser(args.steamcmd)

    # Get current installed server version ( should be latest running verison )
    acf_path = os.path.join(rust_path, "steamapps", "appmanifest_258550.acf")

    if not os.path.isfile(acf_path):
        print(f"Error: Could not find ACF file at {acf_path}")
        sys.exit(1)

    if not os.path.isfile(steamcmd_path):
        print(f"Error: Cannot find steamcmd.sh at location:  {steamcmd_path}")
        sys.exit(1)

    if not os.access(steamcmd_path, os.X_OK):
        print(f"Error: steamcmd exists but is not executable: {steamcmd_path}")
        sys.exit(1)        

    current = get_value_from_vdf_lines(acf_path, "buildid")
    print("Current Rust Server Build: " + current)

    # Grab the steam update see whats the latest released version
    print("Fetching steam server data for rust, wait a moment...")
    steamstore = get_value_from_steamcmd(rust_path, steamcmd_path)
    print("Steam store Rust Server Build: " + steamstore)

    if current != steamstore :
        # This is where you would fire off an update to the server
        print("You need an update!")

        # Example commands to do this with other tools
        # depotdownloader .... -app 258550 -depot 258551 -manifest <manifestid> -dir ./rustserver
        # steamcmd .... +force_install_dir ./rustserver +login anonymous +app_update 258550 validate +quit
        # gorcon .... 'restart 600'  (to give players warning of restart)
        return 1
    else:
        print("All good, no update needed!")
        return 0

if __name__ == "__main__":
    main()

# End of file
