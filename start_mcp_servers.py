"""
Startup script for all MCP servers in the Stock Agent system.
"""
import asyncio
import subprocess
import sys
import json
import signal
import os
from pathlib import Path
from typing import Dict, List


class MCPServerManager:
    """Manager for starting and stopping MCP servers."""
    
    def __init__(self, config_file: str = "mcp_config.json"):
        self.config_file = config_file
        self.servers: Dict[str, subprocess.Popen] = {}
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load MCP server configuration."""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Configuration file {self.config_file} not found")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error parsing configuration file: {e}")
            sys.exit(1)
    
    def start_server(self, server_name: str) -> bool:
        """Start a specific MCP server."""
        if server_name not in self.config["mcpServers"]:
            print(f"Server {server_name} not found in configuration")
            return False
        
        server_config = self.config["mcpServers"][server_name]
        
        try:
            # Build command
            cmd = [server_config["command"]] + server_config["args"]
            
            # Start the server process
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE,
                text=True
            )
            
            self.servers[server_name] = process
            print(f"Started {server_name} server (PID: {process.pid})")
            return True
            
        except Exception as e:
            print(f"Failed to start {server_name} server: {e}")
            return False
    
    def stop_server(self, server_name: str) -> bool:
        """Stop a specific MCP server."""
        if server_name not in self.servers:
            print(f"Server {server_name} is not running")
            return False
        
        try:
            process = self.servers[server_name]
            process.terminate()
            process.wait(timeout=5)
            del self.servers[server_name]
            print(f"Stopped {server_name} server")
            return True
            
        except subprocess.TimeoutExpired:
            process.kill()
            del self.servers[server_name]
            print(f"Force killed {server_name} server")
            return True
        except Exception as e:
            print(f"Error stopping {server_name} server: {e}")
            return False
    
    def start_all_servers(self) -> bool:
        """Start all configured MCP servers."""
        print("Starting all MCP servers...")
        success = True
        
        for server_name in self.config["mcpServers"]:
            if not self.start_server(server_name):
                success = False
        
        return success
    
    def stop_all_servers(self) -> bool:
        """Stop all running MCP servers."""
        print("Stopping all MCP servers...")
        success = True
        
        for server_name in list(self.servers.keys()):
            if not self.stop_server(server_name):
                success = False
        
        return success
    
    def get_server_status(self) -> Dict[str, Dict]:
        """Get status of all servers."""
        status = {}
        
        for server_name in self.config["mcpServers"]:
            if server_name in self.servers:
                process = self.servers[server_name]
                status[server_name] = {
                    "running": True,
                    "pid": process.pid,
                    "returncode": process.returncode
                }
            else:
                status[server_name] = {
                    "running": False,
                    "pid": None,
                    "returncode": None
                }
        
        return status
    
    def list_available_servers(self) -> List[str]:
        """List all available server names."""
        return list(self.config["mcpServers"].keys())
    
    def get_server_info(self, server_name: str) -> Dict:
        """Get information about a specific server."""
        if server_name in self.config["mcpServers"]:
            return self.config["mcpServers"][server_name]
        return {}


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    print("\nReceived shutdown signal, stopping all servers...")
    manager.stop_all_servers()
    sys.exit(0)


def main():
    """Main entry point for the MCP server manager."""
    global manager
    manager = MCPServerManager()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if len(sys.argv) < 2:
        print("Usage: python start_mcp_servers.py <command> [server_name]")
        print("Commands:")
        print("  start <server_name>  - Start a specific server")
        print("  stop <server_name>   - Stop a specific server")
        print("  start-all            - Start all servers")
        print("  stop-all             - Stop all servers")
        print("  status               - Show server status")
        print("  list                 - List available servers")
        print("  info <server_name>   - Show server information")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "start":
        if len(sys.argv) < 3:
            print("Please specify a server name")
            sys.exit(1)
        server_name = sys.argv[2]
        success = manager.start_server(server_name)
        sys.exit(0 if success else 1)
    
    elif command == "stop":
        if len(sys.argv) < 3:
            print("Please specify a server name")
            sys.exit(1)
        server_name = sys.argv[2]
        success = manager.stop_server(server_name)
        sys.exit(0 if success else 1)
    
    elif command == "start-all":
        success = manager.start_all_servers()
        if success:
            print("All servers started successfully")
            print("Press Ctrl+C to stop all servers")
            try:
                # Keep the manager running
                while True:
                    asyncio.sleep(1)
            except KeyboardInterrupt:
                pass
        sys.exit(0 if success else 1)
    
    elif command == "stop-all":
        success = manager.stop_all_servers()
        sys.exit(0 if success else 1)
    
    elif command == "status":
        status = manager.get_server_status()
        print("Server Status:")
        for server_name, info in status.items():
            status_text = "Running" if info["running"] else "Stopped"
            pid_text = f" (PID: {info['pid']})" if info["pid"] else ""
            print(f"  {server_name}: {status_text}{pid_text}")
        sys.exit(0)
    
    elif command == "list":
        servers = manager.list_available_servers()
        print("Available servers:")
        for server_name in servers:
            info = manager.get_server_info(server_name)
            print(f"  {server_name}: {info.get('description', 'No description')}")
        sys.exit(0)
    
    elif command == "info":
        if len(sys.argv) < 3:
            print("Please specify a server name")
            sys.exit(1)
        server_name = sys.argv[2]
        info = manager.get_server_info(server_name)
        if info:
            print(f"Server: {server_name}")
            print(f"Description: {info.get('description', 'No description')}")
            print(f"Command: {' '.join([info['command']] + info['args'])}")
            print("Capabilities:")
            for capability in info.get('capabilities', []):
                print(f"  - {capability}")
        else:
            print(f"Server {server_name} not found")
            sys.exit(1)
        sys.exit(0)
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
