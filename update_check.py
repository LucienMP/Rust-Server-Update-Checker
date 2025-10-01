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
def get_value_from_steamcmd( ):
    # Start the command that will obtain remote steam app id
#    cmd_to_run =  ['cat', 'test2.vdf', ''] # Debug purposes so we dont hammer steamcmd server
    cmd_to_run =  ['./Steam/steamcmd.sh', '+force_install_dir', '~/rustserver', '+login anonymous', '+app_info_update', '+app_info_print', '258550', '+quit']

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

# Get current installed server version ( should be latest running verison )
current = get_value_from_vdf_lines("./rustserver/steamapps/appmanifest_258550.acf", "buildid")
print("Current Rust Server Build: " + current)

# Grab the steam update see whats the latest released version
print("Fetching steam server data for rust, wait a moment...")
steamstore = get_value_from_steamcmd()
print("Steam store Rust Server Build: " + steamstore)


if current != steamstore :
    # This is where you would fire off an update to the server
    print("You need an update!")
    # gorcon .... 'say /timer restart'
    # gorcon .... quit
else:
    print("All good, no update needed!")



[rust@genericserver ~]$
[rust@genericserver ~]$ ./rupdate.py
Current Rust Server Build: 19968088
Fetching steam server data for rust, wait a moment...
Steam store Rust Server Build: 19968088
All good, no update needed!
[rust@genericserver ~]$ cat rupdate.py
#!/usr/bin/env python3

import vdf
import json
import subprocess
import io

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
def get_value_from_steamcmd( ):
    # Start the command that will obtain remote steam app id
#    cmd_to_run =  ['cat', 'test2.vdf', ''] # Debug purposes so we dont hammer steamcmd server
    cmd_to_run =  ['./Steam/steamcmd.sh', '+force_install_dir', '~/rustserver', '+login anonymous', '+app_info_update', '+app_info_print', '258550', '+quit']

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

# Get current installed server version ( should be latest running verison )
current = get_value_from_vdf_lines("./rustserver/steamapps/appmanifest_258550.acf", "buildid")
print("Current Rust Server Build: " + current)

# Grab the steam update see whats the latest released version
print("Fetching steam server data for rust, wait a moment...")
steamstore = get_value_from_steamcmd()
print("Steam store Rust Server Build: " + steamstore)


if current != steamstore :
    # This is where you would fire off an update to the server
    print("You need an update!")
    # gorcon .... 'say /timer restart'
    # gorcon .... quit
else:
    print("All good, no update needed!")

