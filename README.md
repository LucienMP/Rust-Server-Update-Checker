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

```
./update_check.py --rusetserver /path/to/rustserver --steamcmd /path/to/steamcmd.sh
```

Example output:
```
Fetching steam server data for rust, wait a moment...
Steam store Rust Server Build: 20289101
All good, no update needed!
```

## Rust Protocol Checker
Loads Rust.Global.dll and prints out Rust.Protocol.printable which is the value for the Rust protocol which would force a client / server update to have to happen.
This is the case when your client gets an update and wont connect to out of date servers.

1. Compile using;
   dotnet build -c Release

2. Run it;
   ./bin/Release/net9.0/CheckProtocol /path/to/rustserver/RustDedicated_Data/Managed/Rust.Global.dll

Example output:
```
   [Property] printable: 2602.272.1
```

You can use this to check between your existing binaries, and an updated folder.
If your updated folder has a newer printable version, then you need to update.


## Example Script that uses all these with other tools

This example/ folder has a Makefile that uses the two above tools and a couple of other tools to automate
checking if there is a server update available and if that update is blocking updated rust game clients from connecting.
It then calls rcon to connect and force an update if its urgent, otherwise it will set a restart at the usual server daily reboot time.

This relies on two other great repos;
 1. gorcon rcon cli  (https://github.com/gorcon/rcon-cli)
 2. Depo Downloader (https://github.com/SteamRE/DepotDownloader)

### Building
```
 cd example
 make setup
 make check RUSTSERVER=/path/to/rustserver STEAMCMD=/path/to/Steam/steamcmd.sh SERVERIP=127.0.0.1 RCONPORT=28016 RCONPASSWORD=myrconpassword
```

### Running
Example output in a couple of cases

## CASE #1: Your server binaries are uptodate with Steam update system

```
[user@fedoradev example]$ make check RUSTSERVER=/path/to/rustserver STEAMCMD=/path/to/Steam/steamcmd.sh SERVERIP=127.0.0.1 RCONPORT=28016 RCONPASSWORD=mypassword
Checking if Rust dedicated server folder exists...
Folder exists!
Checking if steamcmd exists...
Found steamcmd at /path/to/Steam/steamcmd.sh
Checking if Rust dedicated server needs update...
Current Rust Server Build: 20289101
Fetching steam server data for rust, wait a moment...
Steam store Rust Server Build: 20289101
All good, no update needed!
No server update needed, you are on the latest release.
```


## CASE #2: Your server binaries are NOT uptodate with Steam update system, but not a protocol change
```
[user@fedoradev example]$ make check RUSTSERVER=/path/to/rustserver STEAMCMD=/path/to/Steam/steamcmd.sh SERVERIP=127.0.0.1 RCONPORT=28016 RCONPASSWORD=mypassword
Checking if Rust dedicated server folder exists...
Folder exists!
...
...
Current Rust Server Build: 20289101
Fetching steam server data for rust, wait a moment...
Steam store Rust Server Build: 20289101
You need an update!
...
# Ok, now check if the protocol has changed and warn if we need critical update
Checking for critical protocol updates
# Download the latest Rust.Global.dll from steam to compare protocol versions
Using filelist: 'rust_global_filelist.txt'.
No username given. Using anonymous account with dedicated server subscription.
Connecting to Steam3... Done!
Logging anonymously into Steam3... Done!
Using Steam3 suggested CellID: 32
Got AppInfo for 258550
Using app branch: 'public'.
Got depot key for 258552 result: OK

Processing depot 258552
Downloading depot 258552 manifest
Got manifest request code for depot 258552 from app 258550, manifest 1783915329684153954, result: 8899601023390482141
Manifest 1783915329684153954 (10/07/2025 15:29:51)
Downloading depot 258552
Pre-allocating depots/258552/20289101/RustDedicated_Data/Managed/Rust.Global.dll
100.00% depots/258552/20289101/RustDedicated_Data/Managed/Rust.Global.dll
Depot 258552 - Downloaded 48048 bytes (104448 bytes uncompressed)
Total downloaded: 48048 bytes (104448 bytes uncompressed) from 1 depots
Disconnected from Steam
# Check if protocol has changed
Server Protocol: [Property] printable: 2602.272.1
Steam Protocol:  [Property] printable: 2602.272.1
Protocol is the same, no need to update urgently
./rcon-cli/gorcon -a 127.0.0.1:28016 -p mypassword "say Server will restart at 3:00 for regular update"
./rcon-cli/gorcon -a 127.0.0.1:28016 -p mypassword "restart 6000"
```

## CASE #3: Your server binaries are NOT uptodate with Steam update system, and protocol has changed

```
[user@fedoradev example]$ make check RUSTSERVER=/path/to/rustserver STEAMCMD=/path/to/Steam/steamcmd.sh SERVERIP=127.0.0.1 RCONPORT=28016 RCONPASSWORD=mypassword
Checking if Rust dedicated server folder exists...
Folder exists!
...
...
...
...
...
...
# Check if protocol has changed
Server Protocol: [Property] printable: 2601.111.1
Steam Protocol:  [Property] printable: 2602.272.1
Protocol has changed, clients cant connect, you need update the server urgently
./rcon-cli/gorcon -a 127.0.0.1:28016 -p mypassword "say Server will restart in 10 minutes for urgent update"
./rcon-cli/gorcon -a 127.0.0.1:28016 -p mypassword "restart 600"
```



