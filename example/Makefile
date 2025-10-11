#
#
# Makefile for Rust dedicated server update checker and protocol checker
# Author: Lucien Murray-Pitts
# Date: 2026-10-12
#
# Requires:
# - git
# - go compiler
# - dotnet sdk 9.0
# - python3 with vdf module (pip install --user vdf)
#
# Usage:
#   make setup               # Setup the example environment (requires git, go and dotnet sdk
#   make check               # Check for updates to Rust dedicated server
#

# Variables to set
RUSTSERVER ?= /path/to/rustserver
STEAMCMD ?= /path/to/steamcmd.sh

SERVERIP ?= 127.0.0.1
RCONPORT ?= 28016
RCONPASSWORD ?= your_rcon_password



# Tool folders after compile
DEPODOWNLOADER = ./DepotDownloader/DepotDownloader/bin/Release/net9.0/DepotDownloader
CHECKPROTOCOL = ../ProtocolChecker/bin/Release/net9.0/CheckProtocol
RCON = ./rcon-cli/gorcon


.PHONE: all help setup compile postcompile dependencies check check_updated_binaries check_updated_protocol reboot_server_urgent reboot_server_at_regular_time

help:
	@echo "Please specify a target. Available targets are:"
	@echo "  help          - Show this help message"
	@echo "  setup         - Setup the example environment (requires git, go and dotnet sdk)"
	@echo "  check         - Check for updates to Rust dedicated server"
	

# NOTE; this requires the go compiler and dotnet compiler with net sdk 9.0 and git to build the tools
dependencies:
	@echo "Checking for required dependencies..."
	@python3 -c "import vdf" 2>/dev/null && echo '+ vdf is installed' || { \
		echo 'ERROR: vdf is NOT installed, pip install --user vdf'; exit 1; \
	}
	@command -v git >/dev/null 2>&1 || { \
		echo "Error: go is not installed or not in PATH."; \
		exit 1; \
	}
	@echo "+ Git is installed."
	@command -v go >/dev/null 2>&1 || { \
		echo "Error: go is not installed or not in PATH."; \
		exit 1; \
	}
	@echo "+ Go is installed."
	@command -v dotnet >/dev/null 2>&1 || { \
		echo "Error: dotnet is not installed or not in PATH."; \
		exit 1; \
	}
	@echo "+ Dotnet is installed."
	@if dotnet --list-sdks | grep -q "^9\.0"; then \
		echo "+ .NET 9.0 SDK is installed!" ; \
	else \
		echo "Error: .NET 9.0 SDK is missing or not in PATH." ; \
		exit 1 ; \
	fi

setup: dependencies compile postcompile
	@echo "Setup complete. You can now run 'make check' to check for updates."

compile:
	@echo "Setting up example environment..."

	git clone https://github.com/gorcon/rcon-cli && \
	git clone https://github.com/SteamRE/DepotDownloader

	# Add empty env file for docker, we dint use docker but
	# the makefile in rcon-cli expects it to exist
	echo >rcon-cli/build/docker/.env

	# Build the tools
	cd rcon-cli && \
		make compile 0.0.2
	cd DepotDownloader && \
		dotnet build -c Release


postcompile:
	@echo "Post compile steps..."
	# Check if tools built ok
	@if [ ! -f "$(DEPODOWNLOADER)" ]; then \
		echo "Error: DepotDownloader build failed." ; \
		exit 1 ; \
	else \
		echo "+ DepotDownloader built successfully." ; \
	fi

	@if [ ! -f "$(RCON)" ]; then \
		echo "Error: gorcon build failed." ; \
		exit 1 ; \
	else \
		echo "+ gorcon built successfully." ; \
	fi

	@if [ ! -f "$(CHECKPROTOCOL)" ]; then \
		echo "Error: ProtocolChecker build failed." ; \
		exit 1 ; \
	else \
		echo "+ ProtocolChecker built successfully." ; \
	fi


check_updated_binaries:
	@echo "Checking if Rust dedicated server folder exists..."
	@if [ -d "$(RUSTSERVER)" ]; then \
  		echo "Folder exists!"; \
	else \
  		echo "Folder is missing!" ; \
		exit 1 ; \
	fi
	
	@echo "Checking if steamcmd exists..."
	@if command -v $(STEAMCMD) >/dev/null 2>&1 ; then \
		echo "Found steamcmd at $(STEAMCMD)" ; \
	else \
		echo "Error: steamcmd not found at $(STEAMCMD), please install it and set STEAMCMD variable" ; \
		exit 1 ; \
	fi

	@echo "Checking if Rust dedicated server needs update..."
	@if ../update_check.py --rustserver $(RUSTSERVER) --steamcmd $(STEAMCMD) ; then \
		echo "No server update needed, you are on the latest release." ; \
		exit 1 ; \
	else \
		echo "Update needed, your server binaries are out of date." ; \
		exit 0 ; \
	fi

download_rust_global:
	# Ok, now check if the protocol has changed and warn if we need critical update
	@echo "Checking for critical protocol updates"

	@if [ ! -f "$(RUSTSERVER)/RustDedicated_Data/Managed/Rust.Global.dll" ]; then \
		echo "Error: Could not find Rust.Global.dll in the Rust server folder." ; \
		exit 1 ; \
	fi

	# Download the latest Rust.Global.dll from steam to compare protocol versions
	@-rm -rf depots
	@echo "RustDedicated_Data/Managed/Rust.Global.dll" > rust_global_filelist.txt && \
		$(DEPODOWNLOADER) -app 258550 -depot 258552 -filelist rust_global_filelist.txt

check_updated_protocol: download_rust_global
	@if [ ! -f $(wildcard ./depots/258552/*/RustDedicated_Data/Managed/Rust.Global.dll) ]; then \
		echo "Error: Could not find Rust.Global.dll downloaded from steam." ; \
		exit 1 ; \
	fi

	# Check if protocol has changed
	@SERVER_VER=$$( $(CHECKPROTOCOL) $(RUSTSERVER)/RustDedicated_Data/Managed/Rust.Global.dll ) && \
	STEAM_VER=$$( $(CHECKPROTOCOL) $(wildcard ./depots/258552/*/RustDedicated_Data/Managed/Rust.Global.dll) ) && \
	echo "Server Protocol: $$SERVER_VER" && \
	echo "Steam Protocol:  $$STEAM_VER" && \
	if [ "x$$SERVER_VER" != "x$$STEAM_VER" ] ; then \
		echo "Protocol has changed, clients cant connect, you need update the server urgently" ; \
		$(MAKE) reboot_server_urgent ; \
	else \
		echo "Protocol is the same, no need to update urgently" ; \
		$(MAKE) reboot_server_at_regular_time ; \
	fi

check: check_updated_binaries check_updated_protocol
	echo "Check complete."

# Reboots server in 10 minutes, you can change the time in the command parameter
reboot_server_urgent:
	$(RCON) -a $(SERVERIP):$(RCONPORT) -p $(RCONPASSWORD) "say Server will restart in 10 minutes for urgent update" 
	$(RCON) -a $(SERVERIP):$(RCONPORT) -p $(RCONPASSWORD) "restart 600"

# This reboots server at 3am, you can change the time in the time_until.sh script parameter
reboot_server_at_regular_time:
	$(RCON) -a $(SERVERIP):$(RCONPORT) -p $(RCONPASSWORD) "say Server will restart at 3:00 for regular update"
	$(RCON) -a $(SERVERIP):$(RCONPORT) -p $(RCONPASSWORD) "restart $$(./time_until.sh 3:00)"

clean:
	@echo "Cleaning up..."
	rm -rf DepotDownloader rcon-cli depots rust_global_filelist.txt build/docker/.env

all: help
