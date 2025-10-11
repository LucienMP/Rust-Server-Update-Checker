# Rust-Server-Update-Checker

Rust Server Update Checker

## Project Description

This project provides a python script that checks for binary updates to a Rust dedicated server. It works by comparing the currently installed version of the server with the latest version available on Steam, allowing server administrators to easily determine if an update is required.   

There is another .net tool which requires dotnet tool to build it, this can be used to compare two Rust.Global.dll from the Rust dedicated server folder to check if the current server version will no longer allow clients to connect. ie. the update is critical and should be applied now.

## Assumed Folder Layout

The python script takes two arguments to point to the rust dedicated server, and the steamcmd.sh
Whilst the protocol checker takes a path to the Rust.Global.dll, rust dedicated server, steamcmd.sh and your server ip, rcon port and password


## Rust Binaries Update checker
This will check against steams archive if there is an update for rust server by checking your installed rust dedicated server binary and the steam distribution servers.

./update_check.py --rusetserver /path/to/rustserver --steamcmd /path/to/steamcmd.sh

Example output:
'''
Fetching steam server data for rust, wait a moment...
Steam store Rust Server Build: 20289101
All good, no update needed!
'''

## Rust Protocol Checker
Loads Rust.Global.dll and prints out Rust.Protocol.printable which is the value for the Rust protocol which would force a client / server update to have to happen.
This is the case when your client gets an update and wont connect to out of date servers.

1. Compile using;
   dotnet build -c Release

2. Run it;
   ./bin/Release/net9.0/CheckProtocol /path/to/rustserver/RustDedicated_Data/Managed/Rust.Global.dll

Example output:
'''
   [Property] printable: 2602.272.1
'''

You can use this to check between your existing binaries, and an updated folder.
If your updated folder has a newer printable version, then you need to update.


## Example Script that uses all these with other tools

This relies on two other great repos;
 1. gorcon rcon cli  (https://github.com/gorcon/rcon-cli)
 2. Depo Downloader (https://github.com/SteamRE/DepotDownloader)

 cd example
 make setup
 make check RUSTSERVER=/path/to/rustserver STEAMCMD=/path/to/Steam/steamcmd.sh SERVERIP=127.0.0.1 RCONPORT=28016 RCONPASSWORD=myrconpassword

